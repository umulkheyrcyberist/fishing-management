from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decimal import Decimal
from app import db
from models.customer import Customer
from models.activity_log import ActivityLog

customers_bp = Blueprint('customers', __name__, url_prefix='/customers')


@customers_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()

    query = Customer.query
    if search:
        query = query.filter((Customer.full_name.ilike(f'%{search}%')) | (Customer.customer_code.ilike(f'%{search}%')))

    pagination = query.order_by(Customer.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('customers.html', pagination=pagination, search=search)


@customers_bp.route('/add', methods=['POST'])
@login_required
def add():
    code = f"CST-{Customer.query.count() + 1001}"
    full_name = request.form.get('full_name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    address = request.form.get('address')
    c_type = request.form.get('customer_type', 'Retail')
    credit_limit = Decimal(request.form.get('credit_limit', '0.00'))
    opening_balance = Decimal(request.form.get('opening_balance', '0.00'))

    customer = Customer(
        customer_code=code,
        full_name=full_name,
        phone=phone,
        email=email,
        address=address,
        customer_type=c_type,
        credit_limit=credit_limit,
        opening_balance=opening_balance,
        current_balance=opening_balance
    )
    db.session.add(customer)

    log = ActivityLog(
        user_id=current_user.id,
        action='CREATE',
        module='CUSTOMERS',
        description=f'Created customer {full_name} ({code})',
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()

    flash('Customer created successfully.', 'success')
    return redirect(url_for('customers.index'))


@customers_bp.route('/<int:id>/edit', methods=['POST'])
@login_required
def edit(id):
    customer = Customer.query.get_or_404(id)
    customer.full_name = request.form.get('full_name')
    customer.phone = request.form.get('phone')
    customer.email = request.form.get('email')
    customer.address = request.form.get('address')
    customer.customer_type = request.form.get('customer_type')
    customer.credit_limit = Decimal(request.form.get('credit_limit', '0.00'))
    customer.status = request.form.get('status', 'Active')

    db.session.commit()
    flash('Customer updated successfully.', 'success')
    return redirect(url_for('customers.index'))


@customers_bp.route('/<int:id>/delete', methods=['POST'])
@login_required
def delete(id):
    if not current_user.has_role('OWNER', 'MANAGER'):
        flash('Permission denied.', 'danger')
        return redirect(url_for('customers.index'))

    customer = Customer.query.get_or_404(id)
    db.session.delete(customer)
    db.session.commit()

    flash('Customer deleted successfully.', 'info')
    return redirect(url_for('customers.index'))