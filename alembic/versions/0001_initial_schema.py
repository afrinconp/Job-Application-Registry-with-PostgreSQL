"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-19
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '0001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None

# IMPORTANT:
# PostgreSQL enum types are database-level objects. If a previous migration run
# failed after creating the enum but before creating the tables, a second run can
# fail with: type "userrole" already exists.
# We create the enum types with explicit IF NOT EXISTS blocks and then use
# create_type=False in table columns so SQLAlchemy/Alembic does not try to create
# them again during op.create_table().
userrole = postgresql.ENUM('admin', 'recruiter', 'analyst', name='userrole', create_type=False)
applicationstatus = postgresql.ENUM('draft', 'submitted', 'interviewing', 'offered', 'rejected', 'withdrawn', name='applicationstatus', create_type=False)
interviewtype = postgresql.ENUM('screening', 'technical', 'behavioral', 'final', name='interviewtype', create_type=False)
auditaction = postgresql.ENUM('create', 'update', 'delete', name='auditaction', create_type=False)


def _create_enum_if_not_exists(enum_name: str, values: list[str]) -> None:
    values_sql = ", ".join(f"'{value}'" for value in values)
    op.execute(
        sa.text(
            f"""
            DO $$
            BEGIN
                IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = '{enum_name}') THEN
                    CREATE TYPE {enum_name} AS ENUM ({values_sql});
                END IF;
            END
            $$;
            """
        )
    )


def upgrade():
    _create_enum_if_not_exists('userrole', ['admin', 'recruiter', 'analyst'])
    _create_enum_if_not_exists('applicationstatus', ['draft', 'submitted', 'interviewing', 'offered', 'rejected', 'withdrawn'])
    _create_enum_if_not_exists('interviewtype', ['screening', 'technical', 'behavioral', 'final'])
    _create_enum_if_not_exists('auditaction', ['create', 'update', 'delete'])

    op.create_table('users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(120), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('role', userrole, nullable=False, server_default='analyst'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('created_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('updated_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.UniqueConstraint('email'))
    op.create_index('ix_users_email', 'users', ['email'])

    op.create_table('companies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(160), nullable=False),
        sa.Column('industry', sa.String(120), nullable=False),
        sa.Column('country', sa.String(100), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('created_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('updated_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.UniqueConstraint('name'))
    op.create_index('ix_companies_industry', 'companies', ['industry'])
    op.create_index('ix_companies_country', 'companies', ['country'])

    op.create_table('job_positions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('company_id', sa.Integer(), sa.ForeignKey('companies.id', ondelete='CASCADE'), nullable=False),
        sa.Column('title', sa.String(160), nullable=False),
        sa.Column('location', sa.String(120), nullable=False),
        sa.Column('salary_min', sa.Numeric(12, 2), nullable=True),
        sa.Column('salary_max', sa.Numeric(12, 2), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('created_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('updated_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.UniqueConstraint('company_id', 'title', 'location', name='uq_job_company_title_location'))
    op.create_index('ix_job_positions_company_id', 'job_positions', ['company_id'])
    op.create_index('ix_job_positions_title', 'job_positions', ['title'])
    op.create_index('ix_job_company_title', 'job_positions', ['company_id', 'title'])

    op.create_table('applications',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('job_position_id', sa.Integer(), sa.ForeignKey('job_positions.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', applicationstatus, nullable=False, server_default='draft'),
        sa.Column('source', sa.String(120), nullable=False, server_default='manual'),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('created_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('updated_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.UniqueConstraint('user_id', 'job_position_id', name='uq_user_job_application'))
    op.create_index('ix_applications_status', 'applications', ['status'])
    op.create_index('ix_applications_user_id', 'applications', ['user_id'])
    op.create_index('ix_applications_job_position_id', 'applications', ['job_position_id'])

    op.create_table('interviews',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('application_id', sa.Integer(), sa.ForeignKey('applications.id', ondelete='CASCADE'), nullable=False),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('interview_type', interviewtype, nullable=False),
        sa.Column('result', sa.String(120), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('created_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('updated_by', sa.String(120), nullable=False, server_default='system'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.create_index('ix_interviews_application_id', 'interviews', ['application_id'])
    op.create_index('ix_interviews_scheduled_at', 'interviews', ['scheduled_at'])

    op.create_table('audit_logs',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('table_name', sa.String(120), nullable=False),
        sa.Column('record_id', sa.Integer(), nullable=False),
        sa.Column('action', auditaction, nullable=False),
        sa.Column('actor', sa.String(120), nullable=False, server_default='system'),
        sa.Column('changed_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('details', sa.Text(), nullable=True))
    op.create_index('ix_audit_logs_table_name', 'audit_logs', ['table_name'])
    op.create_index('ix_audit_logs_record_id', 'audit_logs', ['record_id'])
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])


def downgrade():
    op.drop_table('audit_logs')
    op.drop_table('interviews')
    op.drop_table('applications')
    op.drop_table('job_positions')
    op.drop_table('companies')
    op.drop_table('users')
    op.execute("DROP TYPE IF EXISTS auditaction")
    op.execute("DROP TYPE IF EXISTS interviewtype")
    op.execute("DROP TYPE IF EXISTS applicationstatus")
    op.execute("DROP TYPE IF EXISTS userrole")
