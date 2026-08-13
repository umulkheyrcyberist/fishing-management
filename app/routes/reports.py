from flask import Blueprint, render_template, request
from flask_login import login_required
from datetime import datetime
from services.profit_service import ProfitService
from models.sale import Sale
from models.purchase import Purchase
from models.expense import Expense

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/')
@login_required
def index():
    start_str = request.args.get('start_date')
    end_str = request.args.get('end_date')

    start_date = datetime.strptime(start_str, '%Y-%m-%d') if start_str else None
    end_date = datetime.strptime(end_str, '%Y-%m-%d') if end_str else None

    summary = ProfitService.get_financial_summary(start_date=start_date, end_date=end_date)
    cash_bal = ProfitService.get_cash_balance()
    rec_pay = ProfitService.get_receivables_and_payables()

    return render_template('reports.html',
                           summary=summary,
                           cash_balance=cash_bal,
                           receivables=rec_pay['receivables'],
                           payables=rec_pay['payables'],
                           start_date=start_str,
                           end_date=end_str)