"""Finance and billing models."""
import enum
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from uuid import uuid4

from sqlalchemy import (
    String,
    Text,
    DateTime,
    ForeignKey,
    Enum as SQLEnum,
    Index,
    Integer,
    Float,
    JSON,
    ARRAY,
    Boolean,
    Numeric,
    CheckConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class BudgetStatus(str, enum.Enum):
    """Budget status."""
    DRAFT = "draft"
    ACTIVE = "active"
    EXCEEDED = "exceeded"
    CLOSED = "closed"
    ARCHIVED = "archived"


class BudgetPeriod(str, enum.Enum):
    """Budget period."""
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    CUSTOM = "custom"


class ExpenseCategory(str, enum.Enum):
    """Expense categories."""
    COMPUTE = "compute"  # GPU, CPU, cloud instances
    STORAGE = "storage"  # Object storage, databases
    NETWORK = "network"  # Bandwidth, CDN
    AI_MODELS = "ai_models"  # Provider API costs (OpenAI, Anthropic, detection providers)
    PERSONNEL = "personnel"  # Salaries, contractors
    SOFTWARE = "software"  # SaaS subscriptions, licenses
    MARKETING = "marketing"  # Ads, content production
    OPERATIONS = "operations"  # Office, travel, utilities
    COMPLIANCE = "compliance"  # Audits, certifications
    OTHER = "other"


class ExpenseStatus(str, enum.Enum):
    """Expense status."""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"
    REIMBURSED = "reimbursed"


class InvoiceStatus(str, enum.Enum):
    """Invoice status."""
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus(str, enum.Enum):
    """Payment status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"
    DISPUTED = "disputed"


class SubscriptionStatus(str, enum.Enum):
    """Subscription status."""
    ACTIVE = "active"
    PAST_DUE = "past_due"
    CANCELLED = "cancelled"
    TRIALING = "trialing"
    PAUSED = "paused"


class Currency(str, enum.Enum):
    """Supported currencies."""
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    CHF = "CHF"
    JPY = "JPY"


class Budget(Base):
    """Budget allocation."""
    __tablename__ = "budgets"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Period
    period: Mapped[BudgetPeriod] = mapped_column(SQLEnum(BudgetPeriod), nullable=False)
    custom_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    custom_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Amounts
    total_allocated: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    total_spent: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    total_committed: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)  # Approved but not paid
    currency: Mapped[Currency] = mapped_column(SQLEnum(Currency), default=Currency.USD, nullable=False)

    # Breakdown by category
    category_allocations: Mapped[Dict[str, float]] = mapped_column(JSON, default=dict, nullable=False)

    # Alerts
    alert_threshold_pct: Mapped[float] = mapped_column(Float, default=80.0, nullable=False)  # Alert at 80%
    hard_limit: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Block spending over budget

    # Status
    status: Mapped[BudgetStatus] = mapped_column(SQLEnum(BudgetStatus), default=BudgetStatus.DRAFT, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    creator: Mapped["User"] = relationship()
    expenses: Mapped[List["Expense"]] = relationship(back_populates="budget")

    # Indexes
    __table_args__ = (
        Index("ix_budgets_org_period", "organization_id", "period_start", "period_end"),
        Index("ix_budgets_status", "status"),
        CheckConstraint("total_allocated >= 0", name="ck_budget_allocated_positive"),
        CheckConstraint("total_spent >= 0", name="ck_budget_spent_positive"),
    )


class Expense(Base):
    """Expense record."""
    __tablename__ = "expenses"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    category: Mapped[ExpenseCategory] = mapped_column(SQLEnum(ExpenseCategory), nullable=False)

    # Organization & Budget
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    budget_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("budgets.id", ondelete="SET NULL"), nullable=True)

    # Amount
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[Currency] = mapped_column(SQLEnum(Currency), default=Currency.USD, nullable=False)
    exchange_rate: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)  # To USD
    amount_usd: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)  # Normalized

    # Dates
    expense_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Vendor
    vendor: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    vendor_invoice_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Assignment
    submitted_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    approved_by: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Cost Center / Project
    cost_center: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    project_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), nullable=True)  # investigation, campaign, video project
    project_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Status
    status: Mapped[ExpenseStatus] = mapped_column(SQLEnum(ExpenseStatus), default=ExpenseStatus.PENDING, nullable=False)

    # Receipt
    receipt_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    receipt_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Approval
    approval_request_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("approval_requests.id", ondelete="SET NULL"), nullable=True)

    # Metadata
    expense_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    tags: Mapped[List[str]] = mapped_column(ARRAY(String), default=list, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    budget: Mapped[Optional["Budget"]] = relationship(back_populates="expenses")
    submitter: Mapped["User"] = relationship(foreign_keys=[submitted_by])
    approver: Mapped[Optional["User"]] = relationship(foreign_keys=[approved_by])

    # Indexes
    __table_args__ = (
        Index("ix_expenses_org_date", "organization_id", "expense_date"),
        Index("ix_expenses_budget", "budget_id"),
        Index("ix_expenses_status", "status"),
        Index("ix_expenses_category", "category"),
        Index("ix_expenses_project", "project_type", "project_id"),
        CheckConstraint("amount >= 0", name="ck_expense_amount_positive"),
    )


class Invoice(Base):
    """Invoice (sent to customers or received from vendors)."""
    __tablename__ = "invoices"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    invoice_number: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    # Type
    is_outgoing: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)  # True = we sent it, False = we received it

    # Parties
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    counterparty_name: Mapped[str] = mapped_column(String(255), nullable=False)
    counterparty_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    counterparty_address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    counterparty_tax_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Our Details
    our_name: Mapped[str] = mapped_column(String(255), nullable=False)
    our_address: Mapped[str] = mapped_column(Text, nullable=False)
    our_tax_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Amounts
    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    tax_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    tax_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    total: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[Currency] = mapped_column(SQLEnum(Currency), default=Currency.USD, nullable=False)

    # Line Items
    line_items: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    # [
    #   {"description": "...", "quantity": 1, "unit_price": 100.00, "total": 100.00, "tax_rate": 0.0}
    # ]

    # Dates
    invoice_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    due_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Status
    status: Mapped[InvoiceStatus] = mapped_column(SQLEnum(InvoiceStatus), default=InvoiceStatus.DRAFT, nullable=False)

    # Payment
    paid_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    payment_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    payment_reference: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Related Objects
    subscription_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)

    # Files
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    terms: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )
    sent_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    subscription: Mapped[Optional["Subscription"]] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_invoices_org_status", "organization_id", "status"),
        Index("ix_invoices_due_date", "due_date"),
        Index("ix_invoices_counterparty", "counterparty_name"),
        Index("ix_invoices_number", "invoice_number", unique=True),
    )


class Payment(Base):
    """Payment record."""
    __tablename__ = "payments"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic Info
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[Currency] = mapped_column(SQLEnum(Currency), default=Currency.USD, nullable=False)

    # Direction
    is_outgoing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # True = we paid, False = we received

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    # Related
    invoice_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("invoices.id", ondelete="SET NULL"), nullable=True)
    expense_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("expenses.id", ondelete="SET NULL"), nullable=True)
    subscription_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), ForeignKey("subscriptions.id", ondelete="SET NULL"), nullable=True)

    # Payment Details
    method: Mapped[str] = mapped_column(String(50), nullable=False)  # stripe, bank_transfer, crypto, manual
    provider: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # stripe, wise, coinbase
    provider_payment_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    provider_fee: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)

    # Status
    status: Mapped[PaymentStatus] = mapped_column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, nullable=False)

    # Dates
    initiated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Failure
    failure_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    failure_code: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Refund
    refunded_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    refunded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    refund_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Metadata
    payment_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()
    invoice: Mapped[Optional["Invoice"]] = relationship()
    expense: Mapped[Optional["Expense"]] = relationship()
    subscription: Mapped[Optional["Subscription"]] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_payments_org_status", "organization_id", "status"),
        Index("ix_payments_invoice", "invoice_id"),
        Index("ix_payments_provider", "provider", "provider_payment_id"),
        Index("ix_payments_dates", "initiated_at", "completed_at"),
    )


class Subscription(Base):
    """Subscription (customer or vendor)."""
    __tablename__ = "subscriptions"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Type
    is_customer_subscription: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)  # True = customer pays us, False = we pay vendor

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    # Counterparty
    counterparty_name: Mapped[str] = mapped_column(String(255), nullable=False)
    counterparty_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    counterparty_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # Stripe customer ID, etc.

    # Plan
    plan_name: Mapped[str] = mapped_column(String(100), nullable=False)
    plan_interval: Mapped[str] = mapped_column(String(20), nullable=False)  # month, year
    plan_interval_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Pricing
    amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[Currency] = mapped_column(SQLEnum(Currency), default=Currency.USD, nullable=False)
    setup_fee: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)

    # Provider
    provider: Mapped[str] = mapped_column(String(50), nullable=False)  # stripe, paddle, manual
    provider_subscription_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    provider_price_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Status
    status: Mapped[SubscriptionStatus] = mapped_column(SQLEnum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE, nullable=False)

    # Dates
    current_period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    current_period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    trial_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    trial_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Billing
    auto_renew: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    payment_method_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Metadata
    subscription_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    organization: Mapped["Organization"] = relationship()
    invoices: Mapped[List["Invoice"]] = relationship()
    payments: Mapped[List["Payment"]] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_subscriptions_org_status", "organization_id", "status"),
        Index("ix_subscriptions_provider", "provider", "provider_subscription_id"),
        Index("ix_subscriptions_period_end", "current_period_end"),
    )


class CostAllocation(Base):
    """Cost allocation for internal chargeback/showback."""
    __tablename__ = "cost_allocations"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)

    # Period
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Allocation
    department: Mapped[str] = mapped_column(String(100), nullable=False)  # engineering, marketing, sales, etc.
    project_id: Mapped[Optional[uuid4]] = mapped_column(UUID(as_uuid=True), nullable=True)
    project_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Costs
    compute_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    storage_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    network_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    ai_model_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    personnel_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    other_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)
    total_cost_usd: Mapped[float] = mapped_column(Numeric(12, 2), default=0.0, nullable=False)

    # Metadata
    details: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Indexes
    __table_args__ = (
        Index("ix_cost_allocations_org_period", "organization_id", "period_start", "period_end"),
        Index("ix_cost_allocations_dept", "department"),
        Index("ix_cost_allocations_project", "project_type", "project_id"),
    )


class FinancialReport(Base):
    """Generated financial reports."""
    __tablename__ = "financial_reports"

    id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid4)

    # Identity
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), nullable=False)  # pnl, cash_flow, budget_variance, department_costs

    # Organization
    organization_id: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    generated_by: Mapped[uuid4] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)

    # Period
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Status
    status: Mapped[str] = mapped_column(String(50), default="generating", nullable=False)

    # Content
    data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Files
    pdf_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    excel_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    json_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Error
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization: Mapped["Organization"] = relationship()
    generator: Mapped["User"] = relationship()

    # Indexes
    __table_args__ = (
        Index("ix_financial_reports_org_type", "organization_id", "report_type"),
        Index("ix_financial_reports_period", "period_start", "period_end"),
    )