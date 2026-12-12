"""Finance and billing endpoints."""
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.user import User
from app.core.security import get_current_active_user, require_permission
from app.models.finance import (
    Budget, Expense, Invoice, Payment, Subscription,
    CostAllocation, FinancialReport,
    BudgetStatus, BudgetPeriod, ExpenseCategory, ExpenseStatus,
    InvoiceStatus, PaymentStatus, SubscriptionStatus, Currency
)

router = APIRouter()


# Schemas
class BudgetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    period: BudgetPeriod
    custom_start: Optional[datetime] = None
    custom_end: Optional[datetime] = None
    total_allocated: float = Field(..., ge=0)
    currency: Currency = Currency.USD
    category_allocations: Optional[dict] = None
    alert_threshold_pct: float = Field(default=80.0, ge=0, le=100)
    hard_limit: bool = False


class BudgetUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    total_allocated: Optional[float] = Field(None, ge=0)
    category_allocations: Optional[dict] = None
    alert_threshold_pct: Optional[float] = Field(None, ge=0, le=100)
    hard_limit: Optional[bool] = None
    status: Optional[BudgetStatus] = None


class BudgetResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    period: BudgetPeriod
    custom_start: Optional[str]
    custom_end: Optional[str]
    total_allocated: float
    total_spent: float
    total_committed: float
    currency: Currency
    category_allocations: dict
    alert_threshold_pct: float
    hard_limit: bool
    status: BudgetStatus
    organization_id: UUID
    created_by: UUID
    period_start: str
    period_end: str
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class BudgetDetailResponse(BudgetResponse):
    expenses: List[dict] = []


class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    category: ExpenseCategory
    amount: float = Field(..., ge=0)
    currency: Currency = Currency.USD
    exchange_rate: float = Field(default=1.0, gt=0)
    expense_date: datetime
    vendor: Optional[str] = None
    vendor_invoice_number: Optional[str] = None
    budget_id: Optional[UUID] = None
    cost_center: Optional[str] = None
    project_id: Optional[UUID] = None
    project_type: Optional[str] = None
    tags: Optional[List[str]] = None
    metadata: Optional[dict] = None


class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    category: Optional[ExpenseCategory] = None
    amount: Optional[float] = Field(None, ge=0)
    currency: Optional[Currency] = None
    exchange_rate: Optional[float] = Field(None, gt=0)
    expense_date: Optional[datetime] = None
    vendor: Optional[str] = None
    vendor_invoice_number: Optional[str] = None
    budget_id: Optional[UUID] = None
    cost_center: Optional[str] = None
    project_id: Optional[UUID] = None
    project_type: Optional[str] = None
    status: Optional[ExpenseStatus] = None
    receipt_path: Optional[str] = None
    receipt_verified: Optional[bool] = None
    tags: Optional[List[str]] = None
    metadata: Optional[dict] = None


class ExpenseResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str]
    category: ExpenseCategory
    amount: float
    currency: Currency
    exchange_rate: float
    amount_usd: float
    expense_date: str
    vendor: Optional[str]
    vendor_invoice_number: Optional[str]
    budget_id: Optional[UUID]
    cost_center: Optional[str]
    project_id: Optional[UUID]
    project_type: Optional[str]
    status: ExpenseStatus
    receipt_path: Optional[str]
    receipt_verified: bool
    approval_request_id: Optional[UUID]
    tags: List[str]
    metadata: dict
    organization_id: UUID
    submitted_by: UUID
    approved_by: Optional[UUID]
    created_at: str
    updated_at: str
    approved_at: Optional[str]
    paid_at: Optional[str]

    class Config:
        from_attributes = True


class InvoiceCreate(BaseModel):
    invoice_number: str = Field(..., min_length=1, max_length=100)
    is_outgoing: bool = True
    counterparty_name: str = Field(..., min_length=1, max_length=255)
    counterparty_email: Optional[str] = None
    counterparty_address: Optional[str] = None
    counterparty_tax_id: Optional[str] = None
    our_name: str = Field(..., min_length=1, max_length=255)
    our_address: str = Field(..., min_length=1)
    our_tax_id: Optional[str] = None
    line_items: List[dict] = Field(default_factory=list)
    tax_rate: float = Field(default=0.0, ge=0)
    invoice_date: datetime
    due_date: datetime
    currency: Currency = Currency.USD
    notes: Optional[str] = None
    terms: Optional[str] = None
    subscription_id: Optional[UUID] = None


class InvoiceUpdate(BaseModel):
    invoice_number: Optional[str] = Field(None, min_length=1, max_length=100)
    counterparty_name: Optional[str] = Field(None, min_length=1, max_length=255)
    counterparty_email: Optional[str] = None
    counterparty_address: Optional[str] = None
    counterparty_tax_id: Optional[str] = None
    our_name: Optional[str] = Field(None, min_length=1, max_length=255)
    our_address: Optional[str] = None
    our_tax_id: Optional[str] = None
    line_items: Optional[List[dict]] = None
    tax_rate: Optional[float] = Field(None, ge=0)
    invoice_date: Optional[datetime] = None
    due_date: Optional[datetime] = None
    status: Optional[InvoiceStatus] = None
    paid_amount: Optional[float] = Field(None, ge=0)
    paid_at: Optional[datetime] = None
    payment_method: Optional[str] = None
    payment_reference: Optional[str] = None
    notes: Optional[str] = None
    terms: Optional[str] = None


class InvoiceResponse(BaseModel):
    id: UUID
    invoice_number: str
    is_outgoing: bool
    counterparty_name: str
    counterparty_email: Optional[str]
    counterparty_address: Optional[str]
    counterparty_tax_id: Optional[str]
    our_name: str
    our_address: str
    our_tax_id: Optional[str]
    subtotal: float
    tax_rate: float
    tax_amount: float
    total: float
    currency: Currency
    line_items: List[dict]
    invoice_date: str
    due_date: str
    status: InvoiceStatus
    paid_amount: float
    paid_at: Optional[str]
    payment_method: Optional[str]
    payment_reference: Optional[str]
    subscription_id: Optional[UUID]
    pdf_path: Optional[str]
    notes: Optional[str]
    terms: Optional[str]
    organization_id: UUID
    created_at: str
    updated_at: str
    sent_at: Optional[str]

    class Config:
        from_attributes = True


class PaymentCreate(BaseModel):
    amount: float = Field(..., gt=0)
    currency: Currency = Currency.USD
    is_outgoing: bool = False
    invoice_id: Optional[UUID] = None
    expense_id: Optional[UUID] = None
    subscription_id: Optional[UUID] = None
    method: str = Field(..., min_length=1, max_length=50)
    provider: Optional[str] = None
    provider_payment_id: Optional[str] = None
    provider_fee: float = Field(default=0.0, ge=0)
    initiated_at: datetime


class PaymentUpdate(BaseModel):
    status: Optional[PaymentStatus] = None
    completed_at: Optional[datetime] = None
    failure_reason: Optional[str] = None
    failure_code: Optional[str] = None
    refunded_amount: Optional[float] = Field(None, ge=0)
    refunded_at: Optional[datetime] = None
    refund_reason: Optional[str] = None
    metadata: Optional[dict] = None


class PaymentResponse(BaseModel):
    id: UUID
    amount: float
    currency: Currency
    is_outgoing: bool
    invoice_id: Optional[UUID]
    expense_id: Optional[UUID]
    subscription_id: Optional[UUID]
    method: str
    provider: Optional[str]
    provider_payment_id: Optional[str]
    provider_fee: float
    status: PaymentStatus
    initiated_at: str
    completed_at: Optional[str]
    failure_reason: Optional[str]
    failure_code: Optional[str]
    refunded_amount: float
    refunded_at: Optional[str]
    refund_reason: Optional[str]
    metadata: dict
    organization_id: UUID
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class SubscriptionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    is_customer_subscription: bool = True
    counterparty_name: str = Field(..., min_length=1, max_length=255)
    counterparty_email: Optional[str] = None
    counterparty_id: Optional[str] = None
    plan_name: str = Field(..., min_length=1, max_length=100)
    plan_interval: str = Field(..., min_length=1, max_length=20)
    plan_interval_count: int = Field(default=1, ge=1)
    amount: float = Field(..., ge=0)
    currency: Currency = Currency.USD
    setup_fee: float = Field(default=0.0, ge=0)
    provider: str = Field(..., min_length=1, max_length=50)
    provider_subscription_id: Optional[str] = None
    provider_price_id: Optional[str] = None
    current_period_start: datetime
    current_period_end: datetime
    trial_start: Optional[datetime] = None
    trial_end: Optional[datetime] = None
    auto_renew: bool = True
    payment_method_id: Optional[str] = None


class SubscriptionUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    plan_name: Optional[str] = Field(None, min_length=1, max_length=100)
    amount: Optional[float] = Field(None, ge=0)
    currency: Optional[Currency] = None
    status: Optional[SubscriptionStatus] = None
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    trial_start: Optional[datetime] = None
    trial_end: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    auto_renew: Optional[bool] = None
    payment_method_id: Optional[str] = None
    metadata: Optional[dict] = None


class SubscriptionResponse(BaseModel):
    id: UUID
    name: str
    description: Optional[str]
    is_customer_subscription: bool
    counterparty_name: str
    counterparty_email: Optional[str]
    counterparty_id: Optional[str]
    plan_name: str
    plan_interval: str
    plan_interval_count: int
    amount: float
    currency: Currency
    setup_fee: float
    provider: str
    provider_subscription_id: Optional[str]
    provider_price_id: Optional[str]
    status: SubscriptionStatus
    current_period_start: str
    current_period_end: str
    trial_start: Optional[str]
    trial_end: Optional[str]
    cancelled_at: Optional[str]
    ended_at: Optional[str]
    auto_renew: bool
    payment_method_id: Optional[str]
    metadata: dict
    organization_id: UUID
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class CostAllocationCreate(BaseModel):
    period_start: datetime
    period_end: datetime
    department: str = Field(..., min_length=1, max_length=100)
    project_id: Optional[UUID] = None
    project_type: Optional[str] = None
    compute_cost_usd: float = Field(default=0.0, ge=0)
    storage_cost_usd: float = Field(default=0.0, ge=0)
    network_cost_usd: float = Field(default=0.0, ge=0)
    ai_model_cost_usd: float = Field(default=0.0, ge=0)
    personnel_cost_usd: float = Field(default=0.0, ge=0)
    other_cost_usd: float = Field(default=0.0, ge=0)
    details: Optional[dict] = None


class CostAllocationResponse(BaseModel):
    id: UUID
    period_start: str
    period_end: str
    department: str
    project_id: Optional[UUID]
    project_type: Optional[str]
    compute_cost_usd: float
    storage_cost_usd: float
    network_cost_usd: float
    ai_model_cost_usd: float
    personnel_cost_usd: float
    other_cost_usd: float
    total_cost_usd: float
    details: dict
    organization_id: UUID
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


class FinancialReportCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    report_type: str = Field(..., min_length=1, max_length=50)
    period_start: datetime
    period_end: datetime


class FinancialReportResponse(BaseModel):
    id: UUID
    name: str
    report_type: str
    period_start: str
    period_end: str
    organization_id: UUID
    generated_by: UUID
    status: str
    data: dict
    summary: Optional[str]
    pdf_path: Optional[str]
    excel_path: Optional[str]
    json_path: Optional[str]
    error: Optional[str]
    created_at: str
    completed_at: Optional[str]

    class Config:
        from_attributes = True


# Budgets
@router.get("/budgets", response_model=List[BudgetResponse])
async def list_budgets(
    organization_id: UUID = Query(...),
    status: Optional[BudgetStatus] = Query(None),
    period: Optional[BudgetPeriod] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List budgets."""
    query = select(Budget).where(Budget.organization_id == organization_id)

    if status:
        query = query.where(Budget.status == status)
    if period:
        query = query.where(Budget.period == period)

    query = query.offset(skip).limit(limit).order_by(Budget.period_start.desc())
    result = await db.execute(query)
    budgets = result.scalars().all()
    return budgets


@router.post("/budgets", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
async def create_budget(
    budget_create: BudgetCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new budget."""
    # Determine period dates
    from dateutil.relativedelta import relativedelta
    now = datetime.now(timezone.utc)

    if budget_create.period == BudgetPeriod.MONTHLY:
        period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        period_end = period_start + relativedelta(months=1)
    elif budget_create.period == BudgetPeriod.QUARTERLY:
        quarter = (now.month - 1) // 3
        period_start = now.replace(month=quarter * 3 + 1, day=1, hour=0, minute=0, second=0, microsecond=0)
        period_end = period_start + relativedelta(months=3)
    elif budget_create.period == BudgetPeriod.YEARLY:
        period_start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        period_end = period_start + relativedelta(years=1)
    else:
        period_start = budget_create.custom_start or now
        period_end = budget_create.custom_end or (now + relativedelta(months=1))

    budget = Budget(
        organization_id=organization_id,
        created_by=current_user.id,
        name=budget_create.name,
        description=budget_create.description,
        period=budget_create.period,
        custom_start=budget_create.custom_start,
        custom_end=budget_create.custom_end,
        total_allocated=budget_create.total_allocated,
        currency=budget_create.currency,
        category_allocations=budget_create.category_allocations or {},
        alert_threshold_pct=budget_create.alert_threshold_pct,
        hard_limit=budget_create.hard_limit,
        period_start=period_start,
        period_end=period_end,
    )
    db.add(budget)
    await db.commit()
    await db.refresh(budget)
    return budget


@router.get("/budgets/{budget_id}", response_model=BudgetDetailResponse)
async def get_budget(
    budget_id: UUID,
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get budget with expenses."""
    result = await db.execute(
        select(Budget)
        .options(selectinload(Budget.expenses))
        .where(Budget.id == budget_id)
    )
    budget = result.scalar_one_or_none()

    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found",
        )

    expenses_data = [
        {
            "id": str(e.id),
            "title": e.title,
            "category": e.category.value,
            "amount_usd": e.amount_usd,
            "expense_date": e.expense_date.isoformat(),
            "status": e.status.value,
        }
        for e in budget.expenses
    ]

    return BudgetDetailResponse(
        **budget.__dict__,
        expenses=expenses_data,
    )


@router.patch("/budgets/{budget_id}", response_model=BudgetResponse)
async def update_budget(
    budget_id: UUID,
    budget_update: BudgetUpdate,
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update budget."""
    result = await db.execute(select(Budget).where(Budget.id == budget_id))
    budget = result.scalar_one_or_none()

    if not budget:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Budget not found",
        )

    update_data = budget_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(budget, field, value)

    await db.commit()
    await db.refresh(budget)
    return budget


# Expenses
@router.get("/expenses", response_model=List[ExpenseResponse])
async def list_expenses(
    organization_id: UUID = Query(...),
    budget_id: Optional[UUID] = Query(None),
    category: Optional[ExpenseCategory] = Query(None),
    status: Optional[ExpenseStatus] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    project_type: Optional[str] = Query(None),
    project_id: Optional[UUID] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List expenses."""
    query = select(Expense).where(Expense.organization_id == organization_id)

    if budget_id:
        query = query.where(Expense.budget_id == budget_id)
    if category:
        query = query.where(Expense.category == category)
    if status:
        query = query.where(Expense.status == status)
    if start_date:
        query = query.where(Expense.expense_date >= start_date)
    if end_date:
        query = query.where(Expense.expense_date <= end_date)
    if project_type:
        query = query.where(Expense.project_type == project_type)
    if project_id:
        query = query.where(Expense.project_id == project_id)

    query = query.offset(skip).limit(limit).order_by(Expense.expense_date.desc())
    result = await db.execute(query)
    expenses = result.scalars().all()
    return expenses


@router.post("/expenses", response_model=ExpenseResponse, status_code=status.HTTP_201_CREATED)
async def create_expense(
    expense_create: ExpenseCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new expense."""
    # Validate budget if provided
    if expense_create.budget_id:
        result = await db.execute(
            select(Budget).where(
                Budget.id == expense_create.budget_id,
                Budget.organization_id == organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Budget not found in this organization",
            )

    amount_usd = expense_create.amount * expense_create.exchange_rate

    expense = Expense(
        organization_id=organization_id,
        submitted_by=current_user.id,
        title=expense_create.title,
        description=expense_create.description,
        category=expense_create.category,
        amount=expense_create.amount,
        currency=expense_create.currency,
        exchange_rate=expense_create.exchange_rate,
        amount_usd=amount_usd,
        expense_date=expense_create.expense_date,
        vendor=expense_create.vendor,
        vendor_invoice_number=expense_create.vendor_invoice_number,
        budget_id=expense_create.budget_id,
        cost_center=expense_create.cost_center,
        project_id=expense_create.project_id,
        project_type=expense_create.project_type,
        tags=expense_create.tags or [],
        metadata=expense_create.metadata or {},
    )
    db.add(expense)
    await db.commit()
    await db.refresh(expense)
    return expense


@router.patch("/expenses/{expense_id}", response_model=ExpenseResponse)
async def update_expense(
    expense_id: UUID,
    expense_update: ExpenseUpdate,
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update expense."""
    result = await db.execute(select(Expense).where(Expense.id == expense_id))
    expense = result.scalar_one_or_none()

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    update_data = expense_update.model_dump(exclude_unset=True)

    # Recalculate amount_usd if amount or exchange_rate changed
    if "amount" in update_data or "exchange_rate" in update_data:
        amount = update_data.get("amount", expense.amount)
        exchange_rate = update_data.get("exchange_rate", expense.exchange_rate)
        update_data["amount_usd"] = amount * exchange_rate

    for field, value in update_data.items():
        setattr(expense, field, value)

    await db.commit()
    await db.refresh(expense)
    return expense


# Invoices
@router.get("/invoices", response_model=List[InvoiceResponse])
async def list_invoices(
    organization_id: UUID = Query(...),
    status: Optional[InvoiceStatus] = Query(None),
    is_outgoing: Optional[bool] = Query(None),
    counterparty_name: Optional[str] = Query(None),
    due_date_before: Optional[datetime] = Query(None),
    due_date_after: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List invoices."""
    query = select(Invoice).where(Invoice.organization_id == organization_id)

    if status:
        query = query.where(Invoice.status == status)
    if is_outgoing is not None:
        query = query.where(Invoice.is_outgoing == is_outgoing)
    if counterparty_name:
        query = query.where(Invoice.counterparty_name.ilike(f"%{counterparty_name}%"))
    if due_date_before:
        query = query.where(Invoice.due_date <= due_date_before)
    if due_date_after:
        query = query.where(Invoice.due_date >= due_date_after)

    query = query.offset(skip).limit(limit).order_by(Invoice.invoice_date.desc())
    result = await db.execute(query)
    invoices = result.scalars().all()
    return invoices


@router.post("/invoices", response_model=InvoiceResponse, status_code=status.HTTP_201_CREATED)
async def create_invoice(
    invoice_create: InvoiceCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new invoice."""
    # Calculate totals
    subtotal = sum(item.get("total", 0) for item in invoice_create.line_items)
    tax_amount = subtotal * invoice_create.tax_rate
    total = subtotal + tax_amount

    # Check invoice number uniqueness
    result = await db.execute(
        select(Invoice).where(
            Invoice.organization_id == organization_id,
            Invoice.invoice_number == invoice_create.invoice_number,
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invoice number already exists",
        )

    invoice = Invoice(
        organization_id=organization_id,
        invoice_number=invoice_create.invoice_number,
        is_outgoing=invoice_create.is_outgoing,
        counterparty_name=invoice_create.counterparty_name,
        counterparty_email=invoice_create.counterparty_email,
        counterparty_address=invoice_create.counterparty_address,
        counterparty_tax_id=invoice_create.counterparty_tax_id,
        our_name=invoice_create.our_name,
        our_address=invoice_create.our_address,
        our_tax_id=invoice_create.our_tax_id,
        subtotal=subtotal,
        tax_rate=invoice_create.tax_rate,
        tax_amount=tax_amount,
        total=total,
        currency=invoice_create.currency,
        line_items=invoice_create.line_items,
        invoice_date=invoice_create.invoice_date,
        due_date=invoice_create.due_date,
        notes=invoice_create.notes,
        terms=invoice_create.terms,
        subscription_id=invoice_create.subscription_id,
    )
    db.add(invoice)
    await db.commit()
    await db.refresh(invoice)
    return invoice


@router.patch("/invoices/{invoice_id}", response_model=InvoiceResponse)
async def update_invoice(
    invoice_id: UUID,
    invoice_update: InvoiceUpdate,
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update invoice."""
    result = await db.execute(select(Invoice).where(Invoice.id == invoice_id))
    invoice = result.scalar_one_or_none()

    if not invoice:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    update_data = invoice_update.model_dump(exclude_unset=True)

    # Recalculate totals if line_items changed
    if "line_items" in update_data:
        subtotal = sum(item.get("total", 0) for item in update_data["line_items"])
        tax_amount = subtotal * (update_data.get("tax_rate", invoice.tax_rate))
        total = subtotal + tax_amount
        update_data["subtotal"] = subtotal
        update_data["tax_amount"] = tax_amount
        update_data["total"] = total

    for field, value in update_data.items():
        setattr(invoice, field, value)

    await db.commit()
    await db.refresh(invoice)
    return invoice


# Payments
@router.get("/payments", response_model=List[PaymentResponse])
async def list_payments(
    organization_id: UUID = Query(...),
    status: Optional[PaymentStatus] = Query(None),
    is_outgoing: Optional[bool] = Query(None),
    invoice_id: Optional[UUID] = Query(None),
    method: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List payments."""
    query = select(Payment).where(Payment.organization_id == organization_id)

    if status:
        query = query.where(Payment.status == status)
    if is_outgoing is not None:
        query = query.where(Payment.is_outgoing == is_outgoing)
    if invoice_id:
        query = query.where(Payment.invoice_id == invoice_id)
    if method:
        query = query.where(Payment.method == method)
    if start_date:
        query = query.where(Payment.initiated_at >= start_date)
    if end_date:
        query = query.where(Payment.initiated_at <= end_date)

    query = query.offset(skip).limit(limit).order_by(Payment.initiated_at.desc())
    result = await db.execute(query)
    payments = result.scalars().all()
    return payments


@router.post("/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(
    payment_create: PaymentCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new payment."""
    # Validate invoice if provided
    if payment_create.invoice_id:
        result = await db.execute(
            select(Invoice).where(
                Invoice.id == payment_create.invoice_id,
                Invoice.organization_id == organization_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invoice not found in this organization",
            )

    payment = Payment(
        organization_id=organization_id,
        amount=payment_create.amount,
        currency=payment_create.currency,
        is_outgoing=payment_create.is_outgoing,
        invoice_id=payment_create.invoice_id,
        expense_id=payment_create.expense_id,
        subscription_id=payment_create.subscription_id,
        method=payment_create.method,
        provider=payment_create.provider,
        provider_payment_id=payment_create.provider_payment_id,
        provider_fee=payment_create.provider_fee,
        initiated_at=payment_create.initiated_at,
    )
    db.add(payment)
    await db.commit()
    await db.refresh(payment)
    return payment


@router.patch("/payments/{payment_id}", response_model=PaymentResponse)
async def update_payment(
    payment_id: UUID,
    payment_update: PaymentUpdate,
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update payment."""
    result = await db.execute(select(Payment).where(Payment.id == payment_id))
    payment = result.scalar_one_or_none()

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found",
        )

    update_data = payment_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(payment, field, value)

    await db.commit()
    await db.refresh(payment)
    return payment


# Subscriptions
@router.get("/subscriptions", response_model=List[SubscriptionResponse])
async def list_subscriptions(
    organization_id: UUID = Query(...),
    status: Optional[SubscriptionStatus] = Query(None),
    is_customer_subscription: Optional[bool] = Query(None),
    provider: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List subscriptions."""
    query = select(Subscription).where(Subscription.organization_id == organization_id)

    if status:
        query = query.where(Subscription.status == status)
    if is_customer_subscription is not None:
        query = query.where(Subscription.is_customer_subscription == is_customer_subscription)
    if provider:
        query = query.where(Subscription.provider == provider)

    query = query.offset(skip).limit(limit).order_by(Subscription.created_at.desc())
    result = await db.execute(query)
    subscriptions = result.scalars().all()
    return subscriptions


@router.post("/subscriptions", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_subscription(
    subscription_create: SubscriptionCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a new subscription."""
    subscription = Subscription(
        organization_id=organization_id,
        name=subscription_create.name,
        description=subscription_create.description,
        is_customer_subscription=subscription_create.is_customer_subscription,
        counterparty_name=subscription_create.counterparty_name,
        counterparty_email=subscription_create.counterparty_email,
        counterparty_id=subscription_create.counterparty_id,
        plan_name=subscription_create.plan_name,
        plan_interval=subscription_create.plan_interval,
        plan_interval_count=subscription_create.plan_interval_count,
        amount=subscription_create.amount,
        currency=subscription_create.currency,
        setup_fee=subscription_create.setup_fee,
        provider=subscription_create.provider,
        provider_subscription_id=subscription_create.provider_subscription_id,
        provider_price_id=subscription_create.provider_price_id,
        current_period_start=subscription_create.current_period_start,
        current_period_end=subscription_create.current_period_end,
        trial_start=subscription_create.trial_start,
        trial_end=subscription_create.trial_end,
        auto_renew=subscription_create.auto_renew,
        payment_method_id=subscription_create.payment_method_id,
    )
    db.add(subscription)
    await db.commit()
    await db.refresh(subscription)
    return subscription


@router.patch("/subscriptions/{subscription_id}", response_model=SubscriptionResponse)
async def update_subscription(
    subscription_id: UUID,
    subscription_update: SubscriptionUpdate,
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Update subscription."""
    result = await db.execute(select(Subscription).where(Subscription.id == subscription_id))
    subscription = result.scalar_one_or_none()

    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found",
        )

    update_data = subscription_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(subscription, field, value)

    if "status" in update_data and update_data["status"] == SubscriptionStatus.CANCELLED and not subscription.cancelled_at:
        subscription.cancelled_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(subscription)
    return subscription


# Cost Allocations
@router.get("/cost-allocations", response_model=List[CostAllocationResponse])
async def list_cost_allocations(
    organization_id: UUID = Query(...),
    department: Optional[str] = Query(None),
    project_type: Optional[str] = Query(None),
    project_id: Optional[UUID] = Query(None),
    period_start: Optional[datetime] = Query(None),
    period_end: Optional[datetime] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List cost allocations."""
    query = select(CostAllocation).where(CostAllocation.organization_id == organization_id)

    if department:
        query = query.where(CostAllocation.department == department)
    if project_type:
        query = query.where(CostAllocation.project_type == project_type)
    if project_id:
        query = query.where(CostAllocation.project_id == project_id)
    if period_start:
        query = query.where(CostAllocation.period_start >= period_start)
    if period_end:
        query = query.where(CostAllocation.period_end <= period_end)

    query = query.offset(skip).limit(limit).order_by(CostAllocation.period_start.desc())
    result = await db.execute(query)
    allocations = result.scalars().all()
    return allocations


@router.post("/cost-allocations", response_model=CostAllocationResponse, status_code=status.HTTP_201_CREATED)
async def create_cost_allocation(
    allocation_create: CostAllocationCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Create a cost allocation."""
    total_cost = (
        allocation_create.compute_cost_usd +
        allocation_create.storage_cost_usd +
        allocation_create.network_cost_usd +
        allocation_create.ai_model_cost_usd +
        allocation_create.personnel_cost_usd +
        allocation_create.other_cost_usd
    )

    allocation = CostAllocation(
        organization_id=organization_id,
        period_start=allocation_create.period_start,
        period_end=allocation_create.period_end,
        department=allocation_create.department,
        project_id=allocation_create.project_id,
        project_type=allocation_create.project_type,
        compute_cost_usd=allocation_create.compute_cost_usd,
        storage_cost_usd=allocation_create.storage_cost_usd,
        network_cost_usd=allocation_create.network_cost_usd,
        ai_model_cost_usd=allocation_create.ai_model_cost_usd,
        personnel_cost_usd=allocation_create.personnel_cost_usd,
        other_cost_usd=allocation_create.other_cost_usd,
        total_cost_usd=total_cost,
        details=allocation_create.details or {},
    )
    db.add(allocation)
    await db.commit()
    await db.refresh(allocation)
    return allocation


# Financial Reports
@router.get("/reports", response_model=List[FinancialReportResponse])
async def list_financial_reports(
    organization_id: UUID = Query(...),
    report_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """List financial reports."""
    query = select(FinancialReport).where(FinancialReport.organization_id == organization_id)

    if report_type:
        query = query.where(FinancialReport.report_type == report_type)
    if status:
        query = query.where(FinancialReport.status == status)

    query = query.offset(skip).limit(limit).order_by(FinancialReport.created_at.desc())
    result = await db.execute(query)
    reports = result.scalars().all()
    return reports


@router.post("/reports", response_model=FinancialReportResponse, status_code=status.HTTP_201_CREATED)
async def create_financial_report(
    report_create: FinancialReportCreate,
    organization_id: UUID = Query(...),
    current_user: User = Depends(require_permission("finance:write")),
    db: AsyncSession = Depends(get_db),
):
    """Generate a financial report."""
    report = FinancialReport(
        organization_id=organization_id,
        generated_by=current_user.id,
        name=report_create.name,
        report_type=report_create.report_type,
        period_start=report_create.period_start,
        period_end=report_create.period_end,
        status="generating",
    )
    db.add(report)
    await db.commit()
    await db.refresh(report)

    # TODO: Trigger async report generation
    return report


@router.get("/reports/{report_id}", response_model=FinancialReportResponse)
async def get_financial_report(
    report_id: UUID,
    current_user: User = Depends(require_permission("finance:read")),
    db: AsyncSession = Depends(get_db),
):
    """Get financial report details."""
    result = await db.execute(select(FinancialReport).where(FinancialReport.id == report_id))
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial report not found",
        )

    return report