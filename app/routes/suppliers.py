from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decimal import Decimal
from app import db
from models.supplier import Supplier
from models.activity_log import ActivityLog

suppliers_bp = Blueprint('suppliers', __name__, url_prefix='/suppliers')


@suppliers_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()

    query = Supplier.query
    if search:
        query = query.filter((Supplier.name.ilike(f'%{search}%')) | (Supplier.supplier_code.ilike(f'%{search}%')))

    pagination = query.order_by(Supplier.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('suppliers.html', pagination=pagination, search=search)


@suppliers_bp.route('/add', methods=['POST'])
@login_required
def add():
    code = f"SUP-{Supplier.query.count() + 1001}"
    name = request.form.get('name')
    phone = request.form.get('phone')
    email = request.form.get('email')
    address = request.form.get('address')
    s_type = request.form.get('supplier_type', 'Wholesale')
    opening_balance = Decimal(request.form.get('opening_balance', '0.00'))

    supplier = Supplier(
        supplier_code=code,
        name=name,
        phone=phone,
        email=email,
        address=address,
        supplier_type=s_type,
        opening_balance=opening_balance,
        current_balance=opening_balance
    )
    db.session.add(supplier)

    log = ActivityLog(
        user_id=current_user.id,
        action='CREATE',
        module='SUPPLIERS',
        description=f'Created supplier {name} ({code})',
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()

    flash('Supplier registered successfully.', 'success')
    return redirect(url_for('suppliers.index'))