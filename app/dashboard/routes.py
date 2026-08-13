from flask import Blueprint, render_template
from flask_login import login_required
from datetime import datetime, timedelta
from app import db
from services.profit_service import ProfitService
from services.inventory_service import InventoryService
from models.sale import Sale
from models.purchase import Purchase
from models.payment import Payment
from models.customer import Customer
from models.supplier import Supplier
from models.fish import Fish
from models.inventory import Inventory

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')


@dashboard_bp.route('/')
@login_required
def index():
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    # Today's KPIs
    today_financials = ProfitService.get_financial_summary(start_date=today_start)
    cash_balance = ProfitService.get_cash_balance()
    inv_value = InventoryService.get_total_inventory_value()
    rec_pay = ProfitService.get_receivables_and_payables()

    # Today's Purchases
    today_purchases = db.session.query(db.func.coalesce(db.func.sum(Purchase.total_cost), 0)).filter(
        Purchase.purchase_date >= today_start
    ).scalar()

    # Recent Records
    recent_sales = Sale.query.order_by(Sale.sale_date.desc()).limit(5).all()
    recent_purchases = Purchase.query.order_by(Purchase.purchase_date.desc()).limit(5).all()
    recent_payments = Payment.query.order_by(Payment.payment_date.desc()).limit(5).all()

    # Low Stock Alerts
    low_stock_fish = db.session.query(Fish, Inventory).join(Inventory, Fish.id == Inventory.fish_id).filter(
        Inventory.weight_kg_in_stock <= Fish.min_stock_level
    ).all()

    return render_template('dashboard.html',
                           today_sales=today_financials['revenue'],
                           today_purchases=today_purchases,
                           today_expenses=today_financials['operating_expenses'],
                           today_profit=today_financials['net_profit'],
                           cash_balance=cash_balance,
                           inventory_value=inv_value,
                           customer_receivables=rec_pay['receivables'],
                           supplier_payables=rec_pay['payables'],
                           recent_sales=recent_sales,
                           recent_purchases=recent_purchases,
                           recent_payments=recent_payments,
                           low_stock_fish=low_stock_fish)