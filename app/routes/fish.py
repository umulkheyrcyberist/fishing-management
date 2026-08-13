import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from decimal import Decimal
from app import db
from models.fish import Fish
from services.inventory_service import InventoryService
from models.activity_log import ActivityLog

fish_bp = Blueprint('fish', __name__, url_prefix='/fish')


@fish_bp.route('/')
@login_required
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()

    query = Fish.query
    if search:
        query = query.filter((Fish.name.ilike(f'%{search}%')) | (Fish.code.ilike(f'%{search}%')))

    pagination = query.order_by(Fish.created_at.desc()).paginate(page=page, per_page=20)
    return render_template('fish.html', pagination=pagination, search=search)


@fish_bp.route('/add', methods=['POST'])
@login_required
def add():
    code = f"FSH-{Fish.query.count() + 1001}"
    name = request.form.get('name')
    species = request.form.get('species')
    category = request.form.get('category', 'Fresh')
    unit = request.form.get('unit', 'KG')
    purchase_price = Decimal(request.form.get('purchase_price', '0.00'))
    selling_price = Decimal(request.form.get('selling_price', '0.00'))
    min_stock = Decimal(request.form.get('min_stock_level', '10.00'))
    description = request.form.get('description')

    image_path = None
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            image_path = f"uploads/{filename}"

    fish = Fish(
        code=code,
        name=name,
        species=species,
        category=category,
        unit=unit,
        purchase_price=purchase_price,
        selling_price=selling_price,
        min_stock_level=min_stock,
        image_path=image_path,
        description=description
    )
    db.session.add(fish)
    db.session.flush()

    # Initialize inventory record
    InventoryService.initialize_inventory(fish.id)

    log = ActivityLog(
        user_id=current_user.id,
        action='CREATE',
        module='FISH',
        description=f'Added new fish species {name} ({code})',
        ip_address=request.remote_addr
    )
    db.session.add(log)
    db.session.commit()

    flash('Fish species added successfully.', 'success')
    return redirect(url_for('fish.index'))