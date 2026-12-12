"""Initial migration - tables first, then foreign keys."""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ### Phase 1: Create all tables WITHOUT foreign keys ###

    # Core tables (no dependencies)
    op.create_table('organizations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('logo_url', sa.String(length=500), nullable=True),
        sa.Column('settings', sa.JSON(), nullable=False),
        sa.Column('billing_email', sa.String(length=255), nullable=True),
        sa.Column('max_investigations_per_month', sa.Integer(), nullable=False),
        sa.Column('max_agents', sa.Integer(), nullable=False),
        sa.Column('max_storage_gb', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('trial_ends_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_organizations_slug'), 'organizations', ['slug'], unique=True)

    op.create_table('users',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('avatar_url', sa.String(length=500), nullable=True),
        sa.Column('role', sa.Enum('SUPER_ADMIN', 'ORG_ADMIN', 'MANAGER', 'ANALYST', 'VIEWER', name='userrole'), nullable=False),
        sa.Column('permissions', sa.JSON(), nullable=False),
        sa.Column('mfa_enabled', sa.Boolean(), nullable=False),
        sa.Column('mfa_secret', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True),
        sa.Column('failed_login_attempts', sa.Integer(), nullable=False),
        sa.Column('locked_until', sa.DateTime(timezone=True), nullable=True),
        sa.Column('trusted_devices', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index('ix_users_email_active', 'users', ['email', 'is_active'], unique=False)

    op.create_table('departments',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.Enum('MANAGEMENT', 'SECURITY', 'IDENTITY', 'INTELLIGENCE', 'CUSTOMER', 'ENGINEERING', 'MARKETING', 'HR_SKILL_ACADEMY', 'FINANCE_OPERATIONS', name='departmentname'), nullable=False),
        sa.Column('display_name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('building_name', sa.String(length=100), nullable=False),
        sa.Column('building_position', sa.JSON(), nullable=False),
        sa.Column('color', sa.String(length=7), nullable=False),
        sa.Column('icon', sa.String(length=50), nullable=False),
        sa.Column('max_agents', sa.Integer(), nullable=False),
        sa.Column('required_skills', postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    op.create_table('skills',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('version', sa.String(length=50), nullable=False),
        sa.Column('source_type', sa.Enum('GITHUB', 'ANTHROPIC', 'INTERNAL', 'MARKETPLACE', 'MCP', name='skillsourcetype'), nullable=False),
        sa.Column('source_url', sa.String(length=500), nullable=True),
        sa.Column('code_repo', sa.String(length=500), nullable=True),
        sa.Column('entry_point', sa.String(length=255), nullable=True),
        sa.Column('category', sa.Enum('DETECTION', 'ANALYSIS', 'GENERATION', 'UTILITY', 'WORKFLOW', name='skillcategory'), nullable=False),
        sa.Column('subcategory', sa.String(length=100), nullable=True),
        sa.Column('tags', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('dependencies', sa.JSON(), nullable=False),
        sa.Column('python_version', sa.String(length=20), nullable=False),
        sa.Column('required_permissions', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('denied_permissions', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('risk_level', sa.Enum('LOW', 'MEDIUM', 'HIGH', 'CRITICAL', name='skillrisklevel'), nullable=False),
        sa.Column('security_scan', sa.JSON(), nullable=True),
        sa.Column('sandbox_test', sa.JSON(), nullable=True),
        sa.Column('resource_limits', sa.JSON(), nullable=False),
        sa.Column('status', sa.Enum('DISCOVERED', 'EVALUATING', 'SCANNING', 'TESTING', 'APPROVED', 'REJECTED', 'DEPRECATED', name='skillstatus'), nullable=False),
        sa.Column('installed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('installed_by', sa.UUID(), nullable=True),
        sa.Column('approved_by', sa.UUID(), nullable=True),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('deprecated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('deprecation_reason', sa.Text(), nullable=True),
        sa.Column('assigned_agents', sa.ARRAY(sa.UUID()), nullable=False),
        sa.Column('documentation', sa.Text(), nullable=True),
        sa.Column('examples', sa.JSON(), nullable=False),
        sa.Column('test_cases', sa.JSON(), nullable=False),
        sa.Column('evaluation_criteria', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_skills_category_status', 'skills', ['category', 'status'], unique=False)
    op.create_index('ix_skills_name_version', 'skills', ['name', 'version'], unique=False)
    op.create_index('ix_skills_risk_status', 'skills', ['risk_level', 'status'], unique=False)
    op.create_index('ix_skills_source_status', 'skills', ['source_type', 'status'], unique=False)

    # Tables with org_id dependency only
    op.create_table('api_keys',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('key_prefix', sa.String(length=20), nullable=False),
        sa.Column('key_hash', sa.String(length=64), nullable=False),
        sa.Column('permissions', sa.JSON(), nullable=False),
        sa.Column('rate_limit', sa.Integer(), nullable=False),
        sa.Column('last_used_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_api_keys_prefix_hash', 'api_keys', ['key_prefix', 'key_hash'], unique=False)
    op.create_index('ix_api_keys_user_active', 'api_keys', ['user_id', 'revoked_at'], unique=False)

    op.create_table('refresh_tokens',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('jti', sa.String(length=36), nullable=False),
        sa.Column('token_hash', sa.String(length=64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('replaced_by_jti', sa.String(length=36), nullable=True),
        sa.Column('device_fingerprint', sa.String(length=255), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_refresh_tokens_jti'), 'refresh_tokens', ['jti'], unique=True)
    op.create_index('ix_refresh_tokens_user_active', 'refresh_tokens', ['user_id', 'revoked_at', 'expires_at'], unique=False)

    op.create_table('advisors',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('role', sa.Enum('CEO', 'CTO', 'CFO', 'CMO', 'CRO', 'CPO', 'CISO', 'COO', 'CHRO', 'GENERAL_COUNSEL', 'CSO', 'INVESTOR', name='advisorrole'), nullable=False),
        sa.Column('title', sa.String(length=150), nullable=False),
        sa.Column('system_prompt', sa.Text(), nullable=False),
        sa.Column('personality_traits', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('expertise_areas', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('communication_style', sa.String(length=100), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('temperature', sa.Float(), nullable=False),
        sa.Column('max_tokens', sa.Integer(), nullable=False),
        sa.Column('vote_weight', sa.Float(), nullable=False),
        sa.Column('veto_power', sa.Boolean(), nullable=False),
        sa.Column('avatar_config', sa.JSON(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_advisors_org_active', 'advisors', ['organization_id', 'is_active'], unique=False)
    op.create_index('ix_advisors_role', 'advisors', ['role'], unique=False)

    op.create_table('agents',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('role', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('department_id', sa.UUID(), nullable=False),
        sa.Column('emoji', sa.String(length=10), nullable=False),
        sa.Column('color', sa.String(length=7), nullable=False),
        sa.Column('position', sa.JSON(), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('temperature', sa.Float(), nullable=False),
        sa.Column('max_tokens', sa.Integer(), nullable=False),
        sa.Column('timeout_seconds', sa.Integer(), nullable=False),
        sa.Column('system_prompt', sa.Text(), nullable=False),
        sa.Column('permissions', postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column('skill_ids', postgresql.ARRAY(sa.UUID()), nullable=False),
        sa.Column('status', sa.Enum('IDLE', 'WORKING', 'THINKING', 'MEETING', 'LEARNING', 'INSTALLING_SKILL', 'WAITING_APPROVAL', 'COMPLETED', 'FAILED', 'OFFLINE', name='agentstatus'), nullable=False),
        sa.Column('current_task_id', sa.UUID(), nullable=True),
        sa.Column('metrics', sa.JSON(), nullable=False),
        sa.Column('created_by', sa.String(length=50), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_active_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_agents_active', 'agents', ['is_active', 'status'], unique=False)
    op.create_index('ix_agents_department_status', 'agents', ['department_id', 'status'], unique=False)

    op.create_table('organization_members',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('role', sa.Enum('SUPER_ADMIN', 'ORG_ADMIN', 'MANAGER', 'ANALYST', 'VIEWER', name='userrole'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'organization_id', name='uq_user_organization')
    )
    op.create_index('ix_org_members_org_role', 'organization_members', ['organization_id', 'role'], unique=False)

    op.create_table('investigations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('priority', sa.Enum('LOW', 'NORMAL', 'HIGH', 'URGENT', name='investigationpriority'), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('status', sa.Enum('CREATED', 'QUEUED', 'IN_PROGRESS', 'ANALYSIS_COMPLETE', 'QUALITY_REVIEW', 'REPORT_GENERATING', 'COMPLETED', 'FAILED', 'CANCELLED', name='investigationstatus'), nullable=False),
        sa.Column('modalities', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('providers', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('consensus_label', sa.Enum('DEEPFAKE', 'AUTHENTIC', 'INCONCLUSIVE', 'SUSPICIOUS', name='detectionlabel'), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('risk_score', sa.Float(), nullable=True),
        sa.Column('estimated_cost_usd', sa.Float(), nullable=False),
        sa.Column('actual_cost_usd', sa.Float(), nullable=False),
        sa.Column('merkle_root', sa.String(length=66), nullable=True),
        sa.Column('evidence_count', sa.Integer(), nullable=False),
        sa.Column('report_id', sa.UUID(), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_investigations_created', 'investigations', ['created_at'], unique=False)
    op.create_index('ix_investigations_org_status', 'investigations', ['organization_id', 'status'], unique=False)
    op.create_index('ix_investigations_user_status', 'investigations', ['user_id', 'status'], unique=False)

    op.create_table('tasks',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('objective', sa.Text(), nullable=False),
        sa.Column('priority', sa.Enum('LOW', 'NORMAL', 'HIGH', 'CRITICAL', name='taskpriority'), nullable=False),
        sa.Column('assigned_agent_id', sa.UUID(), nullable=True),
        sa.Column('required_skills', sa.ARRAY(sa.UUID()), nullable=False),
        sa.Column('input_data', sa.JSON(), nullable=False),
        sa.Column('expected_output', sa.JSON(), nullable=False),
        sa.Column('result', sa.JSON(), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('permissions', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('deadline', sa.DateTime(timezone=True), nullable=True),
        sa.Column('max_cost_usd', sa.Float(), nullable=True),
        sa.Column('actual_cost_usd', sa.Float(), nullable=False),
        sa.Column('parent_task_id', sa.UUID(), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'ASSIGNED', 'IN_PROGRESS', 'REVIEW', 'COMPLETED', 'FAILED', 'CANCELLED', name='taskstatus'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('assigned_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_tasks_agent_status', 'tasks', ['assigned_agent_id', 'status'], unique=False)
    op.create_index('ix_tasks_created', 'tasks', ['created_at'], unique=False)
    op.create_index('ix_tasks_parent', 'tasks', ['parent_task_id'], unique=False)
    op.create_index('ix_tasks_status_priority', 'tasks', ['status', 'priority'], unique=False)

    op.create_table('reports',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('investigation_id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('executive_summary', sa.Text(), nullable=False),
        sa.Column('technical_findings', sa.Text(), nullable=False),
        sa.Column('evidence_appendix', sa.Text(), nullable=False),
        sa.Column('limitations', sa.Text(), nullable=False),
        sa.Column('recommendations', sa.Text(), nullable=False),
        sa.Column('consensus_label', sa.Enum('DEEPFAKE', 'AUTHENTIC', 'INCONCLUSIVE', 'SUSPICIOUS', name='detectionlabel'), nullable=False),
        sa.Column('confidence', sa.Float(), nullable=False),
        sa.Column('risk_score', sa.Float(), nullable=False),
        sa.Column('provider_results', sa.JSON(), nullable=False),
        sa.Column('pdf_path', sa.String(length=500), nullable=True),
        sa.Column('json_path', sa.String(length=500), nullable=True),
        sa.Column('is_final', sa.Boolean(), nullable=False),
        sa.Column('approved_by', sa.UUID(), nullable=True),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_reports_investigation', 'reports', ['investigation_id'], unique=False)

    # Evidence
    op.create_table('evidence',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('investigation_id', sa.UUID(), nullable=False),
        sa.Column('filename', sa.String(length=255), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('content_type', sa.String(length=100), nullable=False),
        sa.Column('size_bytes', sa.Integer(), nullable=False),
        sa.Column('storage_path', sa.String(length=500), nullable=False),
        sa.Column('storage_bucket', sa.String(length=100), nullable=False),
        sa.Column('sha256_hash', sa.String(length=64), nullable=False),
        sa.Column('evidence_type', sa.Enum('VIDEO', 'AUDIO', 'IMAGE', 'DOCUMENT', 'METADATA', 'ANALYSIS_RESULT', 'REPORT', name='evidencetype'), nullable=False),
        sa.Column('file_metadata', sa.JSON(), nullable=False),
        sa.Column('virus_scanned', sa.Boolean(), nullable=False),
        sa.Column('virus_scan_result', sa.String(length=100), nullable=True),
        sa.Column('merkle_leaf_hash', sa.String(length=66), nullable=True),
        sa.Column('merkle_proof', sa.ARRAY(sa.String()), nullable=True),
        sa.Column('uploaded_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('processed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_evidence_hash', 'evidence', ['sha256_hash'], unique=False)
    op.create_index('ix_evidence_investigation_type', 'evidence', ['investigation_id', 'evidence_type'], unique=False)

    # Boardroom
    op.create_table('boardroom_sessions',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('topic', sa.Text(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('advisors', sa.JSON(), nullable=False),
        sa.Column('require_unanimous', sa.Boolean(), nullable=False),
        sa.Column('quorum', sa.Integer(), nullable=False),
        sa.Column('deadline', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.Enum('SCHEDULED', 'IN_PROGRESS', 'PAUSED', 'COMPLETED', 'CANCELLED', name='sessionstatus'), nullable=False),
        sa.Column('decision', sa.Text(), nullable=True),
        sa.Column('decision_rationale', sa.Text(), nullable=True),
        sa.Column('final_vote', sa.JSON(), nullable=True),
        sa.Column('cross_examination_enabled', sa.Boolean(), nullable=False),
        sa.Column('cross_examination_rounds', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_boardroom_sessions_created', 'boardroom_sessions', ['created_at'], unique=False)
    op.create_index('ix_boardroom_sessions_org_status', 'boardroom_sessions', ['organization_id', 'status'], unique=False)

    op.create_table('boardroom_templates',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('topic_template', sa.Text(), nullable=False),
        sa.Column('default_advisors', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('default_require_unanimous', sa.Boolean(), nullable=False),
        sa.Column('default_quorum', sa.Integer(), nullable=False),
        sa.Column('default_deadline_hours', sa.Integer(), nullable=False),
        sa.Column('default_cross_examination_rounds', sa.Integer(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('is_global', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_boardroom_templates_org', 'boardroom_templates', ['organization_id'], unique=False)

    # Finance
    op.create_table('budgets',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('period', sa.Enum('MONTHLY', 'QUARTERLY', 'YEARLY', 'CUSTOM', name='budgetperiod'), nullable=False),
        sa.Column('custom_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('custom_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('total_allocated', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('total_spent', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('total_committed', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('currency', sa.Enum('USD', 'EUR', 'GBP', 'CHF', 'JPY', name='currency'), nullable=False),
        sa.Column('category_allocations', sa.JSON(), nullable=False),
        sa.Column('alert_threshold_pct', sa.Float(), nullable=False),
        sa.Column('hard_limit', sa.Boolean(), nullable=False),
        sa.Column('status', sa.Enum('DRAFT', 'ACTIVE', 'EXCEEDED', 'CLOSED', 'ARCHIVED', name='budgetstatus'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('period_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('period_end', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('total_allocated >= 0', name='ck_budget_allocated_positive'),
        sa.CheckConstraint('total_spent >= 0', name='ck_budget_spent_positive'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_budgets_org_period', 'budgets', ['organization_id', 'period_start', 'period_end'], unique=False)
    op.create_index('ix_budgets_status', 'budgets', ['status'], unique=False)

    op.create_table('compliance_reports',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('framework', sa.String(length=50), nullable=False),
        sa.Column('period_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('period_end', sa.DateTime(timezone=True), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('generated_by', sa.UUID(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('findings', sa.JSON(), nullable=False),
        sa.Column('evidence', sa.JSON(), nullable=False),
        sa.Column('pdf_path', sa.String(length=500), nullable=True),
        sa.Column('json_path', sa.String(length=500), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_compliance_reports_org_framework', 'compliance_reports', ['organization_id', 'framework'], unique=False)
    op.create_index('ix_compliance_reports_period', 'compliance_reports', ['period_start', 'period_end'], unique=False)

    op.create_table('cost_allocations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('period_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('period_end', sa.DateTime(timezone=True), nullable=False),
        sa.Column('department', sa.String(length=100), nullable=False),
        sa.Column('project_id', sa.UUID(), nullable=True),
        sa.Column('project_type', sa.String(length=50), nullable=True),
        sa.Column('compute_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('storage_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('network_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('ai_model_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('personnel_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('other_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('total_cost_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('details', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_cost_allocations_dept', 'cost_allocations', ['department'], unique=False)
    op.create_index('ix_cost_allocations_org_period', 'cost_allocations', ['organization_id', 'period_start', 'period_end'], unique=False)
    op.create_index('ix_cost_allocations_project', 'cost_allocations', ['project_type', 'project_id'], unique=False)

    op.create_table('financial_reports',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('report_type', sa.String(length=50), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('generated_by', sa.UUID(), nullable=False),
        sa.Column('period_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('period_end', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('data', sa.JSON(), nullable=False),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('pdf_path', sa.String(length=500), nullable=True),
        sa.Column('excel_path', sa.String(length=500), nullable=True),
        sa.Column('json_path', sa.String(length=500), nullable=True),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_financial_reports_org_type', 'financial_reports', ['organization_id', 'report_type'], unique=False)
    op.create_index('ix_financial_reports_period', 'financial_reports', ['period_start', 'period_end'], unique=False)

    # Marketing
    op.create_table('marketing_campaigns',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('objective', sa.Text(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('target_audience', sa.JSON(), nullable=False),
        sa.Column('key_messages', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('positioning', sa.Text(), nullable=True),
        sa.Column('status', sa.Enum('DRAFT', 'ACTIVE', 'PAUSED', 'COMPLETED', 'ARCHIVED', name='campaignstatus'), nullable=False),
        sa.Column('budget_usd', sa.Float(), nullable=False),
        sa.Column('spent_usd', sa.Float(), nullable=False),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('metrics', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_marketing_campaigns_dates', 'marketing_campaigns', ['start_date', 'end_date'], unique=False)
    op.create_index('ix_marketing_campaigns_org_status', 'marketing_campaigns', ['organization_id', 'status'], unique=False)

    op.create_table('marketing_skills',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('book_source', sa.String(length=200), nullable=False),
        sa.Column('chapter', sa.String(length=200), nullable=True),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('principles', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('frameworks', sa.JSON(), nullable=False),
        sa.Column('templates', sa.JSON(), nullable=False),
        sa.Column('applicable_content_types', sa.ARRAY(sa.Enum('BLOG_POST', 'LANDING_PAGE', 'EMAIL_SEQUENCE', 'SOCIAL_POST', 'AD_COPY', 'VIDEO_SCRIPT', 'CASE_STUDY', 'WHITEPAPER', 'PRESS_RELEASE', 'NEWSLETTER', name='contenttype')), nullable=False),
        sa.Column('applicable_stages', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_marketing_skills_org_active', 'marketing_skills', ['organization_id', 'is_active'], unique=False)

    # Approvals
    op.create_table('approval_policies',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('approval_type', sa.Enum('SKILL_INSTALL', 'AGENT_DEPLOY', 'BUDGET_REQUEST', 'POLICY_CHANGE', 'DATA_ACCESS', 'PRODUCTION_DEPLOY', 'EXTERNAL_INTEGRATION', 'SECURITY_EXCEPTION', 'CONTENT_PUBLISH', 'CAMPAIGN_LAUNCH', name='approvaltype'), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('conditions', sa.JSON(), nullable=False),
        sa.Column('required_approvers', sa.JSON(), nullable=False),
        sa.Column('auto_approve_threshold', sa.JSON(), nullable=True),
        sa.Column('auto_reject_threshold', sa.JSON(), nullable=True),
        sa.Column('escalation_hours', sa.Integer(), nullable=False),
        sa.Column('escalation_approver_role', sa.String(length=100), nullable=True),
        sa.Column('default_expiry_hours', sa.Integer(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_default', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_approval_policies_active', 'approval_policies', ['is_active'], unique=False)
    op.create_index('ix_approval_policies_org_type', 'approval_policies', ['organization_id', 'approval_type'], unique=False)

    op.create_table('approval_requests',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('approval_type', sa.Enum('SKILL_INSTALL', 'AGENT_DEPLOY', 'BUDGET_REQUEST', 'POLICY_CHANGE', 'DATA_ACCESS', 'PRODUCTION_DEPLOY', 'EXTERNAL_INTEGRATION', 'SECURITY_EXCEPTION', 'CONTENT_PUBLISH', 'CAMPAIGN_LAUNCH', name='approvaltype'), nullable=False),
        sa.Column('priority', sa.Enum('LOW', 'NORMAL', 'HIGH', 'URGENT', name='approvalpriority'), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('requested_by', sa.UUID(), nullable=False),
        sa.Column('subject_type', sa.String(length=100), nullable=False),
        sa.Column('subject_id', sa.UUID(), nullable=False),
        sa.Column('subject_data', sa.JSON(), nullable=False),
        sa.Column('required_approvers', sa.JSON(), nullable=False),
        sa.Column('current_approver_index', sa.Integer(), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'IN_REVIEW', 'APPROVED', 'REJECTED', 'CHANGES_REQUESTED', 'EXPIRED', 'CANCELLED', name='approvalstatus'), nullable=False),
        sa.Column('decision', sa.Text(), nullable=True),
        sa.Column('decided_by', sa.UUID(), nullable=True),
        sa.Column('decided_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('request_metadata', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_approval_requests_expires', 'approval_requests', ['expires_at'], unique=False)
    op.create_index('ix_approval_requests_org_status', 'approval_requests', ['organization_id', 'status'], unique=False)
    op.create_index('ix_approval_requests_requester', 'approval_requests', ['requested_by'], unique=False)
    op.create_index('ix_approval_requests_subject', 'approval_requests', ['subject_type', 'subject_id'], unique=False)

    op.create_table('approval_templates',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('approval_type', sa.Enum('SKILL_INSTALL', 'AGENT_DEPLOY', 'BUDGET_REQUEST', 'POLICY_CHANGE', 'DATA_ACCESS', 'PRODUCTION_DEPLOY', 'EXTERNAL_INTEGRATION', 'SECURITY_EXCEPTION', 'CONTENT_PUBLISH', 'CAMPAIGN_LAUNCH', name='approvaltype'), nullable=False),
        sa.Column('title_template', sa.String(length=255), nullable=False),
        sa.Column('description_template', sa.Text(), nullable=True),
        sa.Column('default_priority', sa.Enum('LOW', 'NORMAL', 'HIGH', 'URGENT', name='approvalpriority'), nullable=False),
        sa.Column('default_required_approvers', sa.JSON(), nullable=False),
        sa.Column('default_metadata', sa.JSON(), nullable=False),
        sa.Column('default_expiry_hours', sa.Integer(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('is_global', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_approval_templates_org', 'approval_templates', ['organization_id'], unique=False)

    # Audit
    op.create_table('audit_logs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('event_type', sa.Enum('USER_LOGIN', 'USER_LOGOUT', 'USER_LOGIN_FAILED', 'MFA_CHALLENGE', 'MFA_SUCCESS', 'MFA_FAILED', 'PASSWORD_CHANGE', 'PASSWORD_RESET_REQUEST', 'PASSWORD_RESET_COMPLETE', 'API_KEY_CREATED', 'API_KEY_REVOKED', 'API_KEY_USED', 'PERMISSION_GRANTED', 'PERMISSION_REVOKED', 'ROLE_ASSIGNED', 'ROLE_REMOVED', 'POLICY_CHANGED', 'USER_CREATED', 'USER_UPDATED', 'USER_DELETED', 'USER_SUSPENDED', 'USER_REACTIVATED', 'ORG_CREATED', 'ORG_UPDATED', 'ORG_DELETED', 'ORG_MEMBER_ADDED', 'ORG_MEMBER_REMOVED', 'ORG_MEMBER_ROLE_CHANGED', 'AGENT_CREATED', 'AGENT_UPDATED', 'AGENT_DELETED', 'AGENT_DEPLOYED', 'AGENT_STOPPED', 'AGENT_SKILL_ADDED', 'AGENT_SKILL_REMOVED', 'SKILL_DISCOVERED', 'SKILL_SECURITY_SCAN_STARTED', 'SKILL_SECURITY_SCAN_COMPLETED', 'SKILL_SECURITY_SCAN_FAILED', 'SKILL_INSTALLED', 'SKILL_UNINSTALLED', 'SKILL_VERSION_CREATED', 'INVESTIGATION_CREATED', 'INVESTIGATION_STARTED', 'INVESTIGATION_COMPLETED', 'INVESTIGATION_FAILED', 'INVESTIGATION_CANCELLED', 'EVIDENCE_UPLOADED', 'EVIDENCE_PROCESSED', 'ANALYSIS_STARTED', 'ANALYSIS_COMPLETED', 'REPORT_GENERATED', 'REPORT_APPROVED', 'REPORT_DOWNLOAD', 'BOARDROOM_SESSION_CREATED', 'BOARDROOM_SESSION_STARTED', 'BOARDROOM_SESSION_COMPLETED', 'BOARDROOM_VOTE_CAST', 'BOARDROOM_DECISION_MADE', 'CAMPAIGN_CREATED', 'CAMPAIGN_LAUNCHED', 'CONTENT_CREATED', 'CONTENT_PUBLISHED', 'VIDEO_PROJECT_CREATED', 'VIDEO_RENDERED', 'APPROVAL_REQUESTED', 'APPROVAL_APPROVED', 'APPROVAL_REJECTED', 'APPROVAL_ESCALATED', 'BUDGET_CREATED', 'BUDGET_UPDATED', 'EXPENSE_RECORDED', 'INVOICE_CREATED', 'INVOICE_PAID', 'PAYMENT_PROCESSED', 'SUBSCRIPTION_CHANGED', 'DATA_EXPORT', 'DATA_IMPORT', 'DATA_DELETED', 'BACKUP_CREATED', 'BACKUP_RESTORED', 'SECURITY_SCAN_STARTED', 'SECURITY_SCAN_COMPLETED', 'VULNERABILITY_DETECTED', 'INCIDENT_CREATED', 'INCIDENT_RESOLVED', 'SYSTEM_CONFIG_CHANGED', 'FEATURE_FLAG_CHANGED', 'MAINTENANCE_STARTED', 'MAINTENANCE_COMPLETED', name='auditeventtype'), nullable=False),
        sa.Column('severity', sa.Enum('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL', name='auditseverity'), nullable=False),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('actor_type', sa.String(length=50), nullable=False),
        sa.Column('actor_id', sa.UUID(), nullable=True),
        sa.Column('actor_name', sa.String(length=255), nullable=True),
        sa.Column('actor_ip', sa.String(length=45), nullable=True),
        sa.Column('actor_user_agent', sa.Text(), nullable=True),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('resource_type', sa.String(length=100), nullable=True),
        sa.Column('resource_id', sa.UUID(), nullable=True),
        sa.Column('resource_name', sa.String(length=255), nullable=True),
        sa.Column('action', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('old_values', sa.JSON(), nullable=True),
        sa.Column('new_values', sa.JSON(), nullable=True),
        sa.Column('request_id', sa.String(length=100), nullable=True),
        sa.Column('session_id', sa.String(length=100), nullable=True),
        sa.Column('success', sa.Boolean(), nullable=False),
        sa.Column('error_code', sa.String(length=100), nullable=True),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('event_metadata', sa.JSON(), nullable=False),
        sa.Column('risk_score', sa.Float(), nullable=True),
        sa.Column('tags', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('timestamp', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_logs_actor_timestamp', 'audit_logs', ['actor_type', 'actor_id', 'timestamp'], unique=False)
    op.create_index('ix_audit_logs_category', 'audit_logs', ['category'], unique=False)
    op.create_index('ix_audit_logs_event_timestamp', 'audit_logs', ['event_type', 'timestamp'], unique=False)
    op.create_index('ix_audit_logs_org_category_timestamp', 'audit_logs', ['organization_id', 'category', 'timestamp'], unique=False)
    op.create_index('ix_audit_logs_org_timestamp', 'audit_logs', ['organization_id', 'timestamp'], unique=False)
    op.create_index('ix_audit_logs_request', 'audit_logs', ['request_id'], unique=False)
    op.create_index('ix_audit_logs_resource', 'audit_logs', ['resource_type', 'resource_id'], unique=False)
    op.create_index('ix_audit_logs_severity', 'audit_logs', ['severity'], unique=False)
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'], unique=False)

    op.create_table('audit_retention_policies',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('organization_id', sa.UUID(), nullable=True),
        sa.Column('is_global', sa.Boolean(), nullable=False),
        sa.Column('event_types', sa.ARRAY(sa.Enum('USER_LOGIN', 'USER_LOGOUT', 'USER_LOGIN_FAILED', 'MFA_CHALLENGE', 'MFA_SUCCESS', 'MFA_FAILED', 'PASSWORD_CHANGE', 'PASSWORD_RESET_REQUEST', 'PASSWORD_RESET_COMPLETE', 'API_KEY_CREATED', 'API_KEY_REVOKED', 'API_KEY_USED', 'PERMISSION_GRANTED', 'PERMISSION_REVOKED', 'ROLE_ASSIGNED', 'ROLE_REMOVED', 'POLICY_CHANGED', 'USER_CREATED', 'USER_UPDATED', 'USER_DELETED', 'USER_SUSPENDED', 'USER_REACTIVATED', 'ORG_CREATED', 'ORG_UPDATED', 'ORG_DELETED', 'ORG_MEMBER_ADDED', 'ORG_MEMBER_REMOVED', 'ORG_MEMBER_ROLE_CHANGED', 'AGENT_CREATED', 'AGENT_UPDATED', 'AGENT_DELETED', 'AGENT_DEPLOYED', 'AGENT_STOPPED', 'AGENT_SKILL_ADDED', 'AGENT_SKILL_REMOVED', 'SKILL_DISCOVERED', 'SKILL_SECURITY_SCAN_STARTED', 'SKILL_SECURITY_SCAN_COMPLETED', 'SKILL_SECURITY_SCAN_FAILED', 'SKILL_INSTALL', 'SKILL_UNINSTALL', 'SKILL_VERSION_CREATED', 'INVESTIGATION_CREATED', 'INVESTIGATION_STARTED', 'INVESTIGATION_COMPLETED', 'INVESTIGATION_FAILED', 'INVESTIGATION_CANCELLED', 'EVIDENCE_UPLOADED', 'EVIDENCE_PROCESSED', 'ANALYSIS_STARTED', 'ANALYSIS_COMPLETED', 'REPORT_GENERATED', 'REPORT_APPROVED', 'REPORT_DOWNLOADED', 'BOARDROOM_SESSION_CREATED', 'BOARDROOM_SESSION_STARTED', 'BOARDROOM_SESSION_COMPLETED', 'BOARDROOM_VOTE_CAST', 'BOARDROOM_DECISION_MADE', 'CAMPAIGN_CREATED', 'CAMPAIGN_LAUNCHED', 'CONTENT_CREATED', 'CONTENT_PUBLISHED', 'VIDEO_PROJECT_CREATED', 'VIDEO_RENDERED', 'APPROVAL_REQUESTED', 'APPROVAL_APPROVED', 'APPROVAL_REJECTED', 'APPROVAL_ESCALATED', 'BUDGET_CREATED', 'BUDGET_UPDATED', 'EXPENSE_RECORDED', 'INVOICE_CREATED', 'INVOICE_PAID', 'PAYMENT_PROCESSED', 'SUBSCRIPTION_CHANGED', 'DATA_EXPORT', 'DATA_IMPORT', 'DATA_DELETED', 'BACKUP_CREATED', 'BACKUP_RESTORED', 'SECURITY_SCAN_STARTED', 'SECURITY_SCAN_COMPLETED', 'VULNERABILITY_DETECTED', 'INCIDENT_CREATED', 'INCIDENT_RESOLVED', 'SYSTEM_CONFIG_CHANGED', 'FEATURE_FLAG_CHANGED', 'MAINTENANCE_STARTED', 'MAINTENANCE_COMPLETED', name='auditeventtype')), nullable=True),
        sa.Column('categories', sa.ARRAY(sa.String()), nullable=True),
        sa.Column('severities', sa.ARRAY(sa.Enum('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL', name='auditseverity')), nullable=True),
        sa.Column('retention_days', sa.Integer(), nullable=False),
        sa.Column('archive_after_days', sa.Integer(), nullable=True),
        sa.Column('delete_after_days', sa.Integer(), nullable=True),
        sa.Column('compliance_frameworks', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('legal_hold', sa.Boolean(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_retention_org_active', 'audit_retention_policies', ['organization_id', 'is_active'], unique=False)

    # Data Access Logs
    op.create_table('data_access_logs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('resource_type', sa.String(length=100), nullable=False),
        sa.Column('resource_id', sa.UUID(), nullable=False),
        sa.Column('access_type', sa.String(length=50), nullable=False),
        sa.Column('fields_accessed', sa.ARRAY(sa.String()), nullable=True),
        sa.Column('query', sa.Text(), nullable=True),
        sa.Column('purpose', sa.Text(), nullable=True),
        sa.Column('approved_by', sa.UUID(), nullable=True),
        sa.Column('approval_id', sa.UUID(), nullable=True),
        sa.Column('ip_address', sa.String(length=45), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('request_id', sa.String(length=100), nullable=True),
        sa.Column('accessed_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_data_access_logs_org_resource', 'data_access_logs', ['organization_id', 'resource_type', 'resource_id'], unique=False)
    op.create_index('ix_data_access_logs_resource_time', 'data_access_logs', ['resource_type', 'resource_id', 'accessed_at'], unique=False)
    op.create_index('ix_data_access_logs_user_time', 'data_access_logs', ['user_id', 'accessed_at'], unique=False)

    # Expenses
    op.create_table('expenses',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('category', sa.Enum('COMPUTE', 'STORAGE', 'NETWORK', 'AI_MODELS', 'PERSONNEL', 'SOFTWARE', 'MARKETING', 'OPERATIONS', 'COMPLIANCE', 'OTHER', name='expensecategory'), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('budget_id', sa.UUID(), nullable=True),
        sa.Column('amount', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('currency', sa.Enum('USD', 'EUR', 'GBP', 'CHF', 'JPY', name='currency'), nullable=False),
        sa.Column('exchange_rate', sa.Float(), nullable=False),
        sa.Column('amount_usd', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('expense_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('vendor', sa.String(length=255), nullable=True),
        sa.Column('vendor_invoice_number', sa.String(length=100), nullable=True),
        sa.Column('submitted_by', sa.UUID(), nullable=False),
        sa.Column('approved_by', sa.UUID(), nullable=True),
        sa.Column('cost_center', sa.String(length=100), nullable=True),
        sa.Column('project_id', sa.UUID(), nullable=True),
        sa.Column('project_type', sa.String(length=50), nullable=True),
        sa.Column('status', sa.Enum('PENDING', 'APPROVED', 'REJECTED', 'PAID', 'REIMBURSED', name='expensestatus'), nullable=False),
        sa.Column('receipt_path', sa.String(length=500), nullable=True),
        sa.Column('receipt_verified', sa.Boolean(), nullable=False),
        sa.Column('approval_request_id', sa.UUID(), nullable=True),
        sa.Column('expense_metadata', sa.JSON(), nullable=False),
        sa.Column('tags', sa.ARRAY(sa.String()), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('paid_at', sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint('amount >= 0', name='ck_expense_amount_positive'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_expenses_budget', 'expenses', ['budget_id'], unique=False)
    op.create_index('ix_expenses_category', 'expenses', ['category'], unique=False)
    op.create_index('ix_expenses_org_date', 'expenses', ['organization_id', 'expense_date'], unique=False)
    op.create_index('ix_expenses_project', 'expenses', ['project_type', 'project_id'], unique=False)
    op.create_index('ix_expenses_status', 'expenses', ['status'], unique=False)

    op.create_table('invoices',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('invoice_number', sa.String(length=100), nullable=False),
        sa.Column('is_outgoing', sa.Boolean(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('counterparty_name', sa.String(length=255), nullable=False),
        sa.Column('counterparty_email', sa.String(length=255), nullable=True),
        sa.Column('counterparty_address', sa.Text(), nullable=True),
        sa.Column('counterparty_tax_id', sa.String(length=100), nullable=True),
        sa.Column('our_name', sa.String(length=255), nullable=False),
        sa.Column('our_address', sa.Text(), nullable=False),
        sa.Column('our_tax_id', sa.String(length=100), nullable=True),
        sa.Column('subtotal', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('tax_rate', sa.Float(), nullable=False),
        sa.Column('tax_amount', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('total', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('currency', sa.Enum('USD', 'EUR', 'GBP', 'CHF', 'JPY', name='currency'), nullable=False),
        sa.Column('line_items', sa.JSON(), nullable=False),
        sa.Column('invoice_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.Enum('DRAFT', 'SENT', 'PAID', 'OVERDUE', 'CANCELLED', 'REFUNDED', name='invoicestatus'), nullable=False),
        sa.Column('paid_amount', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('paid_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('payment_method', sa.String(length=50), nullable=True),
        sa.Column('payment_reference', sa.String(length=255), nullable=True),
        sa.Column('subscription_id', sa.UUID(), nullable=True),
        sa.Column('pdf_path', sa.String(length=500), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('terms', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('invoice_number')
    )
    op.create_index('ix_invoices_counterparty', 'invoices', ['counterparty_name'], unique=False)
    op.create_index('ix_invoices_due_date', 'invoices', ['due_date'], unique=False)
    op.create_index('ix_invoices_number', 'invoices', ['invoice_number'], unique=True)
    op.create_index('ix_invoices_org_status', 'invoices', ['organization_id', 'status'], unique=False)

    op.create_table('payments',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('amount', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('currency', sa.Enum('USD', 'EUR', 'GBP', 'CHF', 'JPY', name='currency'), nullable=False),
        sa.Column('is_outgoing', sa.Boolean(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('invoice_id', sa.UUID(), nullable=True),
        sa.Column('expense_id', sa.UUID(), nullable=True),
        sa.Column('subscription_id', sa.UUID(), nullable=True),
        sa.Column('method', sa.String(length=50), nullable=False),
        sa.Column('provider', sa.String(length=100), nullable=True),
        sa.Column('provider_payment_id', sa.String(length=255), nullable=True),
        sa.Column('provider_fee', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', 'REFUNDED', 'DISPUTED', name='paymentstatus'), nullable=False),
        sa.Column('initiated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('failure_reason', sa.Text(), nullable=True),
        sa.Column('failure_code', sa.String(length=100), nullable=True),
        sa.Column('refunded_amount', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('refunded_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('refund_reason', sa.Text(), nullable=True),
        sa.Column('payment_metadata', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_payments_dates', 'payments', ['initiated_at', 'completed_at'], unique=False)
    op.create_index('ix_payments_invoice', 'payments', ['invoice_id'], unique=False)
    op.create_index('ix_payments_org_status', 'payments', ['organization_id', 'status'], unique=False)
    op.create_index('ix_payments_provider', 'payments', ['provider', 'provider_payment_id'], unique=False)

    op.create_table('subscriptions',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_customer_subscription', sa.Boolean(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('counterparty_name', sa.String(length=255), nullable=False),
        sa.Column('counterparty_email', sa.String(length=255), nullable=True),
        sa.Column('counterparty_id', sa.String(length=100), nullable=True),
        sa.Column('plan_name', sa.String(length=100), nullable=False),
        sa.Column('plan_interval', sa.String(length=20), nullable=False),
        sa.Column('plan_interval_count', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('currency', sa.Enum('USD', 'EUR', 'GBP', 'CHF', 'JPY', name='currency'), nullable=False),
        sa.Column('setup_fee', sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=False),
        sa.Column('provider_subscription_id', sa.String(length=255), nullable=True),
        sa.Column('provider_price_id', sa.String(length=255), nullable=True),
        sa.Column('status', sa.Enum('ACTIVE', 'PAST_DUE', 'CANCELLED', 'TRIALING', 'PAUSED', name='subscriptionstatus'), nullable=False),
        sa.Column('current_period_start', sa.DateTime(timezone=True), nullable=False),
        sa.Column('current_period_end', sa.DateTime(timezone=True), nullable=False),
        sa.Column('trial_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('trial_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('cancelled_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('ended_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('auto_renew', sa.Boolean(), nullable=False),
        sa.Column('payment_method_id', sa.String(length=255), nullable=True),
        sa.Column('subscription_metadata', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_subscriptions_org_status', 'subscriptions', ['organization_id', 'status'], unique=False)
    op.create_index('ix_subscriptions_period_end', 'subscriptions', ['current_period_end'], unique=False)
    op.create_index('ix_subscriptions_provider', 'subscriptions', ['provider', 'provider_subscription_id'], unique=False)

    # Marketing tasks and content
    op.create_table('marketing_tasks',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('campaign_id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('step_number', sa.Integer(), nullable=False),
        sa.Column('assigned_agent_id', sa.UUID(), nullable=True),
        sa.Column('assigned_user_id', sa.UUID(), nullable=True),
        sa.Column('content_type', sa.Enum('BLOG_POST', 'LANDING_PAGE', 'EMAIL_SEQUENCE', 'SOCIAL_POST', 'AD_COPY', 'VIDEO_SCRIPT', 'CASE_STUDY', 'WHITEPAPER', 'PRESS_RELEASE', 'NEWSLETTER', name='contenttype'), nullable=False),
        sa.Column('channels', sa.ARRAY(sa.Enum('WEBSITE', 'LINKEDIN', 'TWITTER', 'FACEBOOK', 'INSTAGRAM', 'YOUTUBE', 'EMAIL', 'GOOGLE_ADS', 'LINKEDIN_ADS', 'NEWSLETTER_PLATFORM', name='channeltype')), nullable=False),
        sa.Column('input_data', sa.JSON(), nullable=False),
        sa.Column('output_data', sa.JSON(), nullable=False),
        sa.Column('deliverables', sa.JSON(), nullable=False),
        sa.Column('status', sa.Enum('PLANNED', 'IN_PROGRESS', 'REVIEW', 'APPROVED', 'PUBLISHED', 'ARCHIVED', name='marketingtaskstatus'), nullable=False),
        sa.Column('reviewer_id', sa.UUID(), nullable=True),
        sa.Column('review_notes', sa.Text(), nullable=True),
        sa.Column('approved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('estimated_cost_usd', sa.Float(), nullable=False),
        sa.Column('actual_cost_usd', sa.Float(), nullable=False),
        sa.Column('tokens_used', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_marketing_tasks_agent_status', 'marketing_tasks', ['assigned_agent_id', 'status'], unique=False)
    op.create_index('ix_marketing_tasks_campaign_step', 'marketing_tasks', ['campaign_id', 'step_number'], unique=False)

    op.create_table('marketing_content',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('campaign_id', sa.UUID(), nullable=False),
        sa.Column('task_id', sa.UUID(), nullable=True),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('content_type', sa.Enum('BLOG_POST', 'LANDING_PAGE', 'EMAIL_SEQUENCE', 'SOCIAL_POST', 'AD_COPY', 'VIDEO_SCRIPT', 'CASE_STUDY', 'WHITEPAPER', 'PRESS_RELEASE', 'NEWSLETTER', name='contenttype'), nullable=False),
        sa.Column('channel', sa.Enum('WEBSITE', 'LINKEDIN', 'TWITTER', 'FACEBOOK', 'INSTAGRAM', 'YOUTUBE', 'EMAIL', 'GOOGLE_ADS', 'LINKEDIN_ADS', 'NEWSLETTER_PLATFORM', name='channeltype'), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('content_metadata', sa.JSON(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('parent_content_id', sa.UUID(), nullable=True),
        sa.Column('is_published', sa.Boolean(), nullable=False),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('external_id', sa.String(length=255), nullable=True),
        sa.Column('external_url', sa.String(length=500), nullable=True),
        sa.Column('views', sa.Integer(), nullable=False),
        sa.Column('clicks', sa.Integer(), nullable=False),
        sa.Column('conversions', sa.Integer(), nullable=False),
        sa.Column('engagement_rate', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_marketing_content_campaign_type', 'marketing_content', ['campaign_id', 'content_type'], unique=False)
    op.create_index('ix_marketing_content_published', 'marketing_content', ['is_published', 'published_at'], unique=False)

    op.create_table('marketing_workspaces',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('content_id', sa.UUID(), nullable=True),
        sa.Column('campaign_id', sa.UUID(), nullable=True),
        sa.Column('collaborators', sa.JSON(), nullable=False),
        sa.Column('state', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_activity_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_marketing_workspaces_org_activity', 'marketing_workspaces', ['organization_id', 'last_activity_at'], unique=False)

    # Video production
    op.create_table('video_projects',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('concept', sa.Text(), nullable=False),
        sa.Column('organization_id', sa.UUID(), nullable=False),
        sa.Column('created_by', sa.UUID(), nullable=False),
        sa.Column('style_preset', sa.String(length=50), nullable=False),
        sa.Column('color_palette', sa.JSON(), nullable=False),
        sa.Column('use_pictograms', sa.Boolean(), nullable=False),
        sa.Column('continuous_camera', sa.Boolean(), nullable=False),
        sa.Column('voice_id', sa.String(length=100), nullable=False),
        sa.Column('voice_settings', sa.JSON(), nullable=False),
        sa.Column('script', sa.Text(), nullable=True),
        sa.Column('script_version', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('duration_seconds', sa.Integer(), nullable=True),
        sa.Column('aspect_ratio', sa.String(length=20), nullable=False),
        sa.Column('output_path', sa.String(length=500), nullable=True),
        sa.Column('thumbnail_path', sa.String(length=500), nullable=True),
        sa.Column('estimated_cost_usd', sa.Float(), nullable=False),
        sa.Column('actual_cost_usd', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_video_projects_org_status', 'video_projects', ['organization_id', 'status'], unique=False)

    op.create_table('video_scenes',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('project_id', sa.UUID(), nullable=False),
        sa.Column('scene_number', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('narration', sa.Text(), nullable=True),
        sa.Column('pictogram', sa.String(length=255), nullable=True),
        sa.Column('animation', sa.String(length=100), nullable=True),
        sa.Column('camera_move', sa.String(length=100), nullable=True),
        sa.Column('start_time', sa.Float(), nullable=False),
        sa.Column('duration', sa.Float(), nullable=False),
        sa.Column('assets', sa.JSON(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('render_path', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_video_scenes_project_number', 'video_scenes', ['project_id', 'scene_number'], unique=False)

    # Task assignments and events
    op.create_table('task_assignments',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('task_id', sa.UUID(), nullable=False),
        sa.Column('agent_id', sa.UUID(), nullable=False),
        sa.Column('assigned_by', sa.String(length=50), nullable=False),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('is_current', sa.Boolean(), nullable=False),
        sa.Column('completed', sa.Boolean(), nullable=False),
        sa.Column('assigned_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_task_assignments_agent', 'task_assignments', ['agent_id'], unique=False)
    op.create_index('ix_task_assignments_task_current', 'task_assignments', ['task_id', 'is_current'], unique=False)

    op.create_table('task_events',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('task_id', sa.UUID(), nullable=False),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('actor', sa.String(length=100), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('event_metadata', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_task_events_task_time', 'task_events', ['task_id', 'created_at'], unique=False)

    # Skill installations and versions
    op.create_table('skill_installations',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('skill_id', sa.UUID(), nullable=False),
        sa.Column('agent_id', sa.UUID(), nullable=False),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('container_id', sa.String(length=100), nullable=True),
        sa.Column('test_results', sa.JSON(), nullable=True),
        sa.Column('proficiency_score', sa.Float(), nullable=True),
        sa.Column('installed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('activated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('rolled_back_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_skill_installations_agent', 'skill_installations', ['agent_id'], unique=False)
    op.create_index('ix_skill_installations_skill', 'skill_installations', ['skill_id'], unique=False)
    op.create_index('ix_skill_installations_status', 'skill_installations', ['status'], unique=False)

    op.create_table('skill_versions',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('skill_id', sa.UUID(), nullable=False),
        sa.Column('version', sa.String(length=50), nullable=False),
        sa.Column('changelog', sa.Text(), nullable=True),
        sa.Column('security_scan', sa.JSON(), nullable=True),
        sa.Column('sandbox_test', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('skill_id', 'version', name='uq_skill_version')
    )
    op.create_index('ix_skill_versions_skill', 'skill_versions', ['skill_id'], unique=False)

    # Agent skills
    op.create_table('agent_skills',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('agent_id', sa.UUID(), nullable=False),
        sa.Column('skill_id', sa.UUID(), nullable=False),
        sa.Column('proficiency_level', sa.String(length=20), nullable=False),
        sa.Column('proficiency_score', sa.Float(), nullable=False),
        sa.Column('learning_phase', sa.String(length=20), nullable=False),
        sa.Column('tasks_completed', sa.Integer(), nullable=False),
        sa.Column('tasks_passed', sa.Integer(), nullable=False),
        sa.Column('last_learning_task_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('assigned_by', sa.String(length=50), nullable=False),
        sa.Column('assigned_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('certified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('agent_id', 'skill_id', name='uq_agent_skill')
    )
    op.create_index('ix_agent_skills_agent', 'agent_skills', ['agent_id'], unique=False)
    op.create_index('ix_agent_skills_skill', 'agent_skills', ['skill_id'], unique=False)

    # Analysis results
    op.create_table('analysis_results',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('investigation_id', sa.UUID(), nullable=False),
        sa.Column('evidence_id', sa.UUID(), nullable=True),
        sa.Column('provider', sa.String(length=100), nullable=False),
        sa.Column('agent_id', sa.UUID(), nullable=True),
        sa.Column('modality', sa.String(length=50), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', name='analysisstatus'), nullable=False),
        sa.Column('label', sa.Enum('DEEPFAKE', 'AUTHENTIC', 'INCONCLUSIVE', 'SUSPICIOUS', name='detectionlabel'), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=True),
        sa.Column('score', sa.Float(), nullable=True),
        sa.Column('details', sa.JSON(), nullable=False),
        sa.Column('heatmaps', sa.JSON(), nullable=True),
        sa.Column('flags', sa.JSON(), nullable=False),
        sa.Column('cost_usd', sa.Float(), nullable=False),
        sa.Column('latency_ms', sa.Integer(), nullable=False),
        sa.Column('error', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_analysis_results_evidence', 'analysis_results', ['evidence_id'], unique=False)
    op.create_index('ix_analysis_results_investigation_provider', 'analysis_results', ['investigation_id', 'provider'], unique=False)

    # Approval steps
    op.create_table('approval_steps',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('request_id', sa.UUID(), nullable=False),
        sa.Column('step_number', sa.Integer(), nullable=False),
        sa.Column('approver_id', sa.UUID(), nullable=False),
        sa.Column('approver_role', sa.String(length=100), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'IN_REVIEW', 'APPROVED', 'REJECTED', 'CHANGES_REQUESTED', 'EXPIRED', 'CANCELLED', name='approvalstatus'), nullable=False),
        sa.Column('decision', sa.Text(), nullable=True),
        sa.Column('decided_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('delegated_to', sa.UUID(), nullable=True),
        sa.Column('delegated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_approval_steps_approver_status', 'approval_steps', ['approver_id', 'status'], unique=False)
    op.create_index('ix_approval_steps_request_number', 'approval_steps', ['request_id', 'step_number'], unique=False)

    # Boardroom turns and votes
    op.create_table('boardroom_turns',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('session_id', sa.UUID(), nullable=False),
        sa.Column('advisor_id', sa.UUID(), nullable=False),
        sa.Column('turn_number', sa.Integer(), nullable=False),
        sa.Column('phase', sa.String(length=50), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('reasoning', sa.Text(), nullable=True),
        sa.Column('references_turn_id', sa.UUID(), nullable=True),
        sa.Column('is_cross_examination', sa.Boolean(), nullable=False),
        sa.Column('cross_examination_question', sa.Text(), nullable=True),
        sa.Column('tokens_used', sa.Integer(), nullable=False),
        sa.Column('cost_usd', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_boardroom_turns_session_number', 'boardroom_turns', ['session_id', 'turn_number'], unique=False)

    op.create_table('boardroom_votes',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('session_id', sa.UUID(), nullable=False),
        sa.Column('advisor_id', sa.UUID(), nullable=False),
        sa.Column('vote', sa.Enum('APPROVE', 'REJECT', 'ABSTAIN', 'REQUEST_INFO', name='votetype'), nullable=False),
        sa.Column('rationale', sa.Text(), nullable=True),
        sa.Column('weight', sa.Float(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_boardroom_votes_session_advisor', 'boardroom_votes', ['session_id', 'advisor_id'], unique=True)

    # ### Phase 2: Add all foreign key constraints ###

    # Note: organizations table does NOT have a created_by column in the model
    # Skip: op.create_foreign_key('fk_organizations_created_by', 'organizations', 'users', ['created_by'], ['id'], ondelete='RESTRICT')

    # users -> organizations (org membership)
    op.create_foreign_key('fk_organization_members_user_id', 'organization_members', 'users', ['user_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_organization_members_organization_id', 'organization_members', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # api_keys -> users, organizations
    op.create_foreign_key('fk_api_keys_user_id', 'api_keys', 'users', ['user_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_api_keys_organization_id', 'api_keys', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # refresh_tokens -> users
    op.create_foreign_key('fk_refresh_tokens_user_id', 'refresh_tokens', 'users', ['user_id'], ['id'], ondelete='CASCADE')

    # advisors -> organizations
    op.create_foreign_key('fk_advisors_organization_id', 'advisors', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # agents -> departments, tasks
    op.create_foreign_key('fk_agents_department_id', 'agents', 'departments', ['department_id'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_agents_current_task_id', 'agents', 'tasks', ['current_task_id'], ['id'], ondelete='SET NULL')

    # investigations -> users, organizations, reports
    op.create_foreign_key('fk_investigations_user_id', 'investigations', 'users', ['user_id'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_investigations_organization_id', 'investigations', 'organizations', ['organization_id'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_investigations_report_id', 'investigations', 'reports', ['report_id'], ['id'], ondelete='SET NULL')

    # tasks -> agents, tasks (self-ref)
    op.create_foreign_key('fk_tasks_assigned_agent_id', 'tasks', 'agents', ['assigned_agent_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_tasks_parent_task_id', 'tasks', 'tasks', ['parent_task_id'], ['id'], ondelete='SET NULL')

    # reports -> investigations, users
    op.create_foreign_key('fk_reports_investigation_id', 'reports', 'investigations', ['investigation_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_reports_approved_by', 'reports', 'users', ['approved_by'], ['id'], ondelete='SET NULL')

    # evidence -> investigations
    op.create_foreign_key('fk_evidence_investigation_id', 'evidence', 'investigations', ['investigation_id'], ['id'], ondelete='CASCADE')

    # boardroom_sessions -> organizations, users
    op.create_foreign_key('fk_boardroom_sessions_organization_id', 'boardroom_sessions', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_boardroom_sessions_created_by', 'boardroom_sessions', 'users', ['created_by'], ['id'], ondelete='RESTRICT')

    # boardroom_templates -> organizations
    op.create_foreign_key('fk_boardroom_templates_organization_id', 'boardroom_templates', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # budgets -> organizations, users
    op.create_foreign_key('fk_budgets_organization_id', 'budgets', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_budgets_created_by', 'budgets', 'users', ['created_by'], ['id'], ondelete='RESTRICT')

    # compliance_reports -> organizations, users
    op.create_foreign_key('fk_compliance_reports_organization_id', 'compliance_reports', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_compliance_reports_generated_by', 'compliance_reports', 'users', ['generated_by'], ['id'], ondelete='RESTRICT')

    # cost_allocations -> organizations
    op.create_foreign_key('fk_cost_allocations_organization_id', 'cost_allocations', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # financial_reports -> organizations, users
    op.create_foreign_key('fk_financial_reports_organization_id', 'financial_reports', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_financial_reports_generated_by', 'financial_reports', 'users', ['generated_by'], ['id'], ondelete='RESTRICT')

    # marketing_campaigns -> organizations, users
    op.create_foreign_key('fk_marketing_campaigns_organization_id', 'marketing_campaigns', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_marketing_campaigns_created_by', 'marketing_campaigns', 'users', ['created_by'], ['id'], ondelete='RESTRICT')

    # marketing_skills -> organizations
    op.create_foreign_key('fk_marketing_skills_organization_id', 'marketing_skills', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # approval_policies -> organizations
    op.create_foreign_key('fk_approval_policies_organization_id', 'approval_policies', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # approval_requests -> organizations, users
    op.create_foreign_key('fk_approval_requests_organization_id', 'approval_requests', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_approval_requests_requested_by', 'approval_requests', 'users', ['requested_by'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_approval_requests_decided_by', 'approval_requests', 'users', ['decided_by'], ['id'], ondelete='SET NULL')

    # approval_templates -> organizations
    op.create_foreign_key('fk_approval_templates_organization_id', 'approval_templates', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # audit_logs -> organizations
    op.create_foreign_key('fk_audit_logs_organization_id', 'audit_logs', 'organizations', ['organization_id'], ['id'], ondelete='SET NULL')

    # audit_retention_policies -> organizations
    op.create_foreign_key('fk_audit_retention_policies_organization_id', 'audit_retention_policies', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # data_access_logs -> organizations, users, approval_requests
    op.create_foreign_key('fk_data_access_logs_organization_id', 'data_access_logs', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_data_access_logs_user_id', 'data_access_logs', 'users', ['user_id'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_data_access_logs_approved_by', 'data_access_logs', 'users', ['approved_by'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_data_access_logs_approval_id', 'data_access_logs', 'approval_requests', ['approval_id'], ['id'], ondelete='SET NULL')

    # expenses -> organizations, budgets, users, approval_requests
    op.create_foreign_key('fk_expenses_organization_id', 'expenses', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_expenses_budget_id', 'expenses', 'budgets', ['budget_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_expenses_submitted_by', 'expenses', 'users', ['submitted_by'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_expenses_approved_by', 'expenses', 'users', ['approved_by'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_expenses_approval_request_id', 'expenses', 'approval_requests', ['approval_request_id'], ['id'], ondelete='SET NULL')

    # invoices -> organizations, subscriptions
    op.create_foreign_key('fk_invoices_organization_id', 'invoices', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_invoices_subscription_id', 'invoices', 'subscriptions', ['subscription_id'], ['id'], ondelete='SET NULL')

    # payments -> organizations, invoices, expenses, subscriptions
    op.create_foreign_key('fk_payments_organization_id', 'payments', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_payments_invoice_id', 'payments', 'invoices', ['invoice_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_payments_expense_id', 'payments', 'expenses', ['expense_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_payments_subscription_id', 'payments', 'subscriptions', ['subscription_id'], ['id'], ondelete='SET NULL')

    # subscriptions -> organizations
    op.create_foreign_key('fk_subscriptions_organization_id', 'subscriptions', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # marketing_tasks -> marketing_campaigns, agents, users
    op.create_foreign_key('fk_marketing_tasks_campaign_id', 'marketing_tasks', 'marketing_campaigns', ['campaign_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_marketing_tasks_assigned_agent_id', 'marketing_tasks', 'agents', ['assigned_agent_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_marketing_tasks_assigned_user_id', 'marketing_tasks', 'users', ['assigned_user_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_marketing_tasks_reviewer_id', 'marketing_tasks', 'users', ['reviewer_id'], ['id'], ondelete='SET NULL')

    # marketing_content -> marketing_campaigns, marketing_tasks, marketing_content (self-ref)
    op.create_foreign_key('fk_marketing_content_campaign_id', 'marketing_content', 'marketing_campaigns', ['campaign_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_marketing_content_task_id', 'marketing_content', 'marketing_tasks', ['task_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_marketing_content_parent_content_id', 'marketing_content', 'marketing_content', ['parent_content_id'], ['id'], ondelete='SET NULL')

    # marketing_workspaces -> marketing_campaigns, marketing_content, users, organizations
    op.create_foreign_key('fk_marketing_workspaces_campaign_id', 'marketing_workspaces', 'marketing_campaigns', ['campaign_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_marketing_workspaces_content_id', 'marketing_workspaces', 'marketing_content', ['content_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_marketing_workspaces_created_by', 'marketing_workspaces', 'users', ['created_by'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_marketing_workspaces_organization_id', 'marketing_workspaces', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')

    # video_projects -> organizations, users
    op.create_foreign_key('fk_video_projects_organization_id', 'video_projects', 'organizations', ['organization_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_video_projects_created_by', 'video_projects', 'users', ['created_by'], ['id'], ondelete='RESTRICT')

    # video_scenes -> video_projects
    op.create_foreign_key('fk_video_scenes_project_id', 'video_scenes', 'video_projects', ['project_id'], ['id'], ondelete='CASCADE')

    # task_assignments -> tasks, agents
    op.create_foreign_key('fk_task_assignments_task_id', 'task_assignments', 'tasks', ['task_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_task_assignments_agent_id', 'task_assignments', 'agents', ['agent_id'], ['id'], ondelete='CASCADE')

    # task_events -> tasks
    op.create_foreign_key('fk_task_events_task_id', 'task_events', 'tasks', ['task_id'], ['id'], ondelete='CASCADE')

    # skill_installations -> skills, agents
    op.create_foreign_key('fk_skill_installations_skill_id', 'skill_installations', 'skills', ['skill_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_skill_installations_agent_id', 'skill_installations', 'agents', ['agent_id'], ['id'], ondelete='CASCADE')

    # skill_versions -> skills
    op.create_foreign_key('fk_skill_versions_skill_id', 'skill_versions', 'skills', ['skill_id'], ['id'], ondelete='CASCADE')

    # agent_skills -> agents, skills
    op.create_foreign_key('fk_agent_skills_agent_id', 'agent_skills', 'agents', ['agent_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_agent_skills_skill_id', 'agent_skills', 'skills', ['skill_id'], ['id'], ondelete='CASCADE')

    # analysis_results -> investigations, evidence, agents
    op.create_foreign_key('fk_analysis_results_investigation_id', 'analysis_results', 'investigations', ['investigation_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_analysis_results_evidence_id', 'analysis_results', 'evidence', ['evidence_id'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_analysis_results_agent_id', 'analysis_results', 'agents', ['agent_id'], ['id'], ondelete='SET NULL')

    # approval_steps -> approval_requests, users
    op.create_foreign_key('fk_approval_steps_request_id', 'approval_steps', 'approval_requests', ['request_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_approval_steps_approver_id', 'approval_steps', 'users', ['approver_id'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_approval_steps_delegated_to', 'approval_steps', 'users', ['delegated_to'], ['id'], ondelete='SET NULL')

    # boardroom_turns -> boardroom_sessions, advisors, boardroom_turns (self-ref)
    op.create_foreign_key('fk_boardroom_turns_session_id', 'boardroom_turns', 'boardroom_sessions', ['session_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_boardroom_turns_advisor_id', 'boardroom_turns', 'advisors', ['advisor_id'], ['id'], ondelete='RESTRICT')
    op.create_foreign_key('fk_boardroom_turns_references_turn_id', 'boardroom_turns', 'boardroom_turns', ['references_turn_id'], ['id'], ondelete='SET NULL')

    # boardroom_votes -> boardroom_sessions, advisors
    op.create_foreign_key('fk_boardroom_votes_session_id', 'boardroom_votes', 'boardroom_sessions', ['session_id'], ['id'], ondelete='CASCADE')
    op.create_foreign_key('fk_boardroom_votes_advisor_id', 'boardroom_votes', 'advisors', ['advisor_id'], ['id'], ondelete='RESTRICT')

    # skills -> users (installed_by, approved_by)
    op.create_foreign_key('fk_skills_installed_by', 'skills', 'users', ['installed_by'], ['id'], ondelete='SET NULL')
    op.create_foreign_key('fk_skills_approved_by', 'skills', 'users', ['approved_by'], ['id'], ondelete='SET NULL')


def downgrade() -> None:
    # Drop all foreign keys first (in reverse order)
    # This is complex - for simplicity, drop tables in reverse order
    # which will cascade drop FKs
    op.drop_index('ix_boardroom_votes_session_advisor', table_name='boardroom_votes')
    op.drop_table('boardroom_votes')
    op.drop_index('ix_boardroom_turns_session_number', table_name='boardroom_turns')
    op.drop_table('boardroom_turns')
    op.drop_index('ix_approval_steps_request_number', table_name='approval_steps')
    op.drop_index('ix_approval_steps_approver_status', table_name='approval_steps')
    op.drop_table('approval_steps')
    op.drop_index('ix_analysis_results_investigation_provider', table_name='analysis_results')
    op.drop_index('ix_analysis_results_evidence', table_name='analysis_results')
    op.drop_table('analysis_results')
    op.drop_index('ix_agent_skills_skill', table_name='agent_skills')
    op.drop_index('ix_agent_skills_agent', table_name='agent_skills')
    op.drop_table('agent_skills')
    op.drop_index('ix_skill_versions_skill', table_name='skill_versions')
    op.drop_table('skill_versions')
    op.drop_index('ix_skill_installations_status', table_name='skill_installations')
    op.drop_index('ix_skill_installations_skill', table_name='skill_installations')
    op.drop_index('ix_skill_installations_agent', table_name='skill_installations')
    op.drop_table('skill_installations')
    op.drop_index('ix_task_events_task_time', table_name='task_events')
    op.drop_table('task_events')
    op.drop_index('ix_task_assignments_task_current', table_name='task_assignments')
    op.drop_index('ix_task_assignments_agent', table_name='task_assignments')
    op.drop_table('task_assignments')
    op.drop_index('ix_video_scenes_project_number', table_name='video_scenes')
    op.drop_table('video_scenes')
    op.drop_index('ix_video_projects_org_status', table_name='video_projects')
    op.drop_table('video_projects')
    op.drop_index('ix_marketing_workspaces_org_activity', table_name='marketing_workspaces')
    op.drop_table('marketing_workspaces')
    op.drop_index('ix_marketing_content_published', table_name='marketing_content')
    op.drop_index('ix_marketing_content_campaign_type', table_name='marketing_content')
    op.drop_table('marketing_content')
    op.drop_index('ix_marketing_tasks_campaign_step', table_name='marketing_tasks')
    op.drop_index('ix_marketing_tasks_agent_status', table_name='marketing_tasks')
    op.drop_table('marketing_tasks')
    op.drop_index('ix_payments_provider', table_name='payments')
    op.drop_index('ix_payments_org_status', table_name='payments')
    op.drop_index('ix_payments_invoice', table_name='payments')
    op.drop_index('ix_payments_dates', table_name='payments')
    op.drop_table('payments')
    op.drop_index('ix_invoices_org_status', table_name='invoices')
    op.drop_index('ix_invoices_number', table_name='invoices')
    op.drop_index('ix_invoices_due_date', table_name='invoices')
    op.drop_index('ix_invoices_counterparty', table_name='invoices')
    op.drop_table('invoices')
    op.drop_index('ix_expenses_status', table_name='expenses')
    op.drop_index('ix_expenses_project', table_name='expenses')
    op.drop_index('ix_expenses_org_date', table_name='expenses')
    op.drop_index('ix_expenses_category', table_name='expenses')
    op.drop_index('ix_expenses_budget', table_name='expenses')
    op.drop_table('expenses')
    op.drop_index('ix_data_access_logs_user_time', table_name='data_access_logs')
    op.drop_index('ix_data_access_logs_resource_time', table_name='data_access_logs')
    op.drop_index('ix_data_access_logs_org_resource', table_name='data_access_logs')
    op.drop_table('data_access_logs')
    op.drop_index('ix_audit_retention_org_active', table_name='audit_retention_policies')
    op.drop_table('audit_retention_policies')
    op.drop_index('ix_audit_logs_timestamp', table_name='audit_logs')
    op.drop_index('ix_audit_logs_severity', table_name='audit_logs')
    op.drop_index('ix_audit_logs_resource', table_name='audit_logs')
    op.drop_index('ix_audit_logs_request', table_name='audit_logs')
    op.drop_index('ix_audit_logs_org_timestamp', table_name='audit_logs')
    op.drop_index('ix_audit_logs_org_category_timestamp', table_name='audit_logs')
    op.drop_index('ix_audit_logs_event_timestamp', table_name='audit_logs')
    op.drop_index('ix_audit_logs_category', table_name='audit_logs')
    op.drop_index('ix_audit_logs_actor_timestamp', table_name='audit_logs')
    op.drop_table('audit_logs')
    op.drop_index('ix_approval_templates_org', table_name='approval_templates')
    op.drop_table('approval_templates')
    op.drop_index('ix_approval_requests_subject', table_name='approval_requests')
    op.drop_index('ix_approval_requests_requester', table_name='approval_requests')
    op.drop_index('ix_approval_requests_org_status', table_name='approval_requests')
    op.drop_index('ix_approval_requests_expires', table_name='approval_requests')
    op.drop_table('approval_requests')
    op.drop_index('ix_approval_policies_org_type', table_name='approval_policies')
    op.drop_index('ix_approval_policies_active', table_name='approval_policies')
    op.drop_table('approval_policies')
    op.drop_index('ix_marketing_skills_org_active', table_name='marketing_skills')
    op.drop_table('marketing_skills')
    op.drop_index('ix_marketing_campaigns_org_status', table_name='marketing_campaigns')
    op.drop_index('ix_marketing_campaigns_dates', table_name='marketing_campaigns')
    op.drop_table('marketing_campaigns')
    op.drop_index('ix_financial_reports_period', table_name='financial_reports')
    op.drop_index('ix_financial_reports_org_type', table_name='financial_reports')
    op.drop_table('financial_reports')
    op.drop_index('ix_cost_allocations_project', table_name='cost_allocations')
    op.drop_index('ix_cost_allocations_org_period', table_name='cost_allocations')
    op.drop_index('ix_cost_allocations_dept', table_name='cost_allocations')
    op.drop_table('cost_allocations')
    op.drop_index('ix_compliance_reports_period', table_name='compliance_reports')
    op.drop_index('ix_compliance_reports_org_framework', table_name='compliance_reports')
    op.drop_table('compliance_reports')
    op.drop_index('ix_budgets_status', table_name='budgets')
    op.drop_index('ix_budgets_org_period', table_name='budgets')
    op.drop_table('budgets')
    op.drop_index('ix_boardroom_templates_org', table_name='boardroom_templates')
    op.drop_table('boardroom_templates')
    op.drop_index('ix_boardroom_sessions_org_status', table_name='boardroom_sessions')
    op.drop_index('ix_boardroom_sessions_created', table_name='boardroom_sessions')
    op.drop_table('boardroom_sessions')
    op.drop_index('ix_evidence_investigation_type', table_name='evidence')
    op.drop_index('ix_evidence_hash', table_name='evidence')
    op.drop_table('evidence')
    op.drop_index('ix_reports_investigation', table_name='reports')
    op.drop_table('reports')
    op.drop_index('ix_tasks_status_priority', table_name='tasks')
    op.drop_index('ix_tasks_parent', table_name='tasks')
    op.drop_index('ix_tasks_created', table_name='tasks')
    op.drop_index('ix_tasks_agent_status', table_name='tasks')
    op.drop_table('tasks')
    op.drop_index('ix_investigations_user_status', table_name='investigations')
    op.drop_index('ix_investigations_org_status', table_name='investigations')
    op.drop_index('ix_investigations_created', table_name='investigations')
    op.drop_table('investigations')
    op.drop_index('ix_org_members_org_role', table_name='organization_members')
    op.drop_table('organization_members')
    op.drop_index('ix_agents_department_status', table_name='agents')
    op.drop_index('ix_agents_active', table_name='agents')
    op.drop_table('agents')
    op.drop_index('ix_advisors_role', table_name='advisors')
    op.drop_index('ix_advisors_org_active', table_name='advisors')
    op.drop_table('advisors')
    op.drop_index('ix_refresh_tokens_user_active', table_name='refresh_tokens')
    op.drop_index(op.f('ix_refresh_tokens_jti'), table_name='refresh_tokens')
    op.drop_table('refresh_tokens')
    op.drop_index('ix_api_keys_user_active', table_name='api_keys')
    op.drop_index('ix_api_keys_prefix_hash', table_name='api_keys')
    op.drop_table('api_keys')
    op.drop_index('ix_users_email_active', table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    op.drop_table('departments')
    op.drop_index('ix_skills_source_status', table_name='skills')
    op.drop_index('ix_skills_risk_status', table_name='skills')
    op.drop_index('ix_skills_name_version', table_name='skills')
    op.drop_index('ix_skills_category_status', table_name='skills')
    op.drop_table('skills')
    op.drop_index(op.f('ix_organizations_slug'), table_name='organizations')
    op.drop_table('organizations')