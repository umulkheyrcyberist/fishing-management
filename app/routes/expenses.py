from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decimal import Decimal
from datetime import datetime
from app import db
from models.expense import Expense
from models.activity_log import ActivityLog

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')


@expenses_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category', '').strip()

    query = Expense.query
    if category:
        query = query.filter(Expense.category == category)

    pagination = query.order_by(Expense.expense_date.desc()).paginate(page=page, per_page=20)
    return render_template('expenses.html', pagination=pagination, category=category)


@expenses_bp.route('/add', methods=['POST'])
@login_required
def add():
    exp_num = f"EXP-{Expense.query.count() + 1001}"
    category = request.form.get('category')
    description = request.form.get('description')
    amount = Decimal(request.form.get('amount', '0.00'))
    method = request.form.get('payment_method', 'Cash')
    notes = request.form.get('notes')

    expense = Expense(
        expense_number=exp_num,
        category=category,
        description=description,
        amount=amount,
        payment_method=method,
        notes=notes,
        user_id=current_user.id
    )
    db.session.add(expense)

    log = ActivityLog(
        user_id=current_user.id,
        action='CREATE',
        module='EXPENSES',
        description=f'Added expense {exp_num} - {amount}',
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()

    flash('Expense recorded successfully.', 'success')
    return redirect(url_for('expenses.index'))