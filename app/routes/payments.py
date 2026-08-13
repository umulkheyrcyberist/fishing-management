from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decimal import Decimal
from app import db
from models.payment import Payment
from models.customer import Customer
from models.supplier import Supplier
from services.payment_service import PaymentService
from models.activity_log import ActivityLog

payments_bp = Blueprint('payments', __name__, url_prefix='/payments')


@payments_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    pagination = Payment.query.order_by(Payment.payment_date.desc()).paginate(page=page, per_page=20)
    customers = Customer.query.filter(Customer.status == 'Active').all()
    suppliers = Supplier.query.filter(Supplier.status == 'Active').all()
    return render_template('payments.html', pagination=pagination, customers=customers, suppliers=suppliers)


@payments_bp.route('/add', methods=['POST'])
@login_required
def add():
    p_type = request.form.get('payment_type')
    amount = Decimal(request.form.get('amount', '0.00'))
    method = request.form.get('payment_method', 'Cash')
    ref = request.form.get('reference')
    notes = request.form.get('notes')

    try:
        if p_type == 'Customer':
            c_id = int(request.form.get('customer_id'))
            PaymentService.process_customer_payment(c_id, amount, method, ref, current_user.id, notes=notes)
        elif p_type == 'Supplier':
            s_id = int(request.form.get('supplier_id'))
            PaymentService.process_supplier_payment(s_id, amount, method, ref, current_user.id, notes=notes)

        log = ActivityLog(
            user_id=current_user.id,
            action='PAYMENT',
            module='PAYMENTS',
            description=f'Processed {p_type} payment of {amount}',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        flash('Payment recorded successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Payment processing error: {str(e)}', 'danger')

    return redirect(url_for('payments.index'))