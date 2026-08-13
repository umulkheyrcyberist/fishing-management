from decimal import Decimal
from datetime import datetime
from sqlalchemy import func
from app import db
from models.sale import Sale
from models.expense import Expense
from models.payment import Payment
from models.customer import Customer
from models.supplier import Supplier


class ProfitService:

    @classmethod
    def get_financial_summary(cls, start_date=None, end_date=None):
        sales_query = db.session.query(
            func.coalesce(func.sum(Sale.total), 0).label('revenue'),
            func.coalesce(func.sum(Sale.cogs), 0).label('cogs')
        )
        expense_query = db.session.query(func.coalesce(func.sum(Expense.amount), 0).label('expenses'))

        if start_date:
            sales_query = sales_query.filter(Sale.sale_date >= start_date)
            expense_query = expense_query.filter(Expense.expense_date >= start_date)
        if end_date:
            sales_query = sales_query.filter(Sale.sale_date <= end_date)
            expense_query = expense_query.filter(Expense.expense_date <= end_date)

        sales_res = sales_query.first()
        revenue = Decimal(str(sales_res.revenue))
        cogs = Decimal(str(sales_res.cogs))
        gross_profit = revenue - cogs

        operating_expenses = Decimal(str(expense_query.scalar() or 0))
        net_profit = gross_profit - operating_expenses

        return {
            'revenue': revenue,
            'cogs': cogs,
            'gross_profit': gross_profit,
            'operating_expenses': operating_expenses,
            'net_profit': net_profit
        }

    @classmethod
    def get_cash_balance(cls):
        # Total Cash In (Customer Payments + Sales Cash) - Total Cash Out (Supplier Payments + Expenses)
        customer_in = db.session.query(func.coalesce(func.sum(Payment.amount), 0)).filter(
            Payment.payment_type == 'Customer'
        ).scalar() or Decimal('0.00')

        supplier_out = db.session.query(func.coalesce(func.sum(Payment.amount), 0)).filter(
            Payment.payment_type == 'Supplier'
        ).scalar() or Decimal('0.00')

        expense_out = db.session.query(func.coalesce(func.sum(Expense.amount), 0)).scalar() or Decimal('0.00')

        return Decimal(str(customer_in)) - Decimal(str(supplier_out)) - Decimal(str(expense_out))

    @classmethod
    def get_receivables_and_payables(cls):
        receivables = db.session.query(func.coalesce(func.sum(Customer.current_balance), 0)).filter(
            Customer.current_balance > 0
        ).scalar() or Decimal('0.00')

        payables = db.session.query(func.coalesce(func.sum(Supplier.current_balance), 0)).filter(
            Supplier.current_balance > 0
        ).scalar() or Decimal('0.00')

        return {
            'receivables': Decimal(str(receivables)),
            'payables': Decimal(str(payables))
        }