from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from decimal import Decimal
from app import db
from models.inventory import Inventory, StockMovement
from models.fish import Fish
from services.inventory_service import InventoryService
from models.activity_log import ActivityLog

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory')


@inventory_bp.route('/')
@login_required
def index():
    inventories = db.session.query(Inventory, Fish).join(Fish, Inventory.fish_id == Fish.id).all()
    movements = StockMovement.query.order_by(StockMovement.created_at.desc()).limit(20).all()
    return render_template('inventory.html', inventories=inventories, movements=movements)


@inventory_bp.route('/adjust', methods=['POST'])
@login_required
def adjust():
    fish_id = int(request.form.get('fish_id'))
    new_qty = Decimal(request.form.get('quantity', '0.00'))
    new_weight = Decimal(request.form.get('weight_kg', '0.00'))
    adj_type = request.form.get('movement_type', 'ADJUSTMENT')
    notes = request.form.get('notes')

    try:
        InventoryService.adjust_stock(
            fish_id=fish_id,
            new_quantity=new_qty,
            new_weight_kg=new_weight,
            movement_type=adj_type,
            reference=f"ADJ-{current_user.id}",
            user_id=current_user.id,
            notes=notes
        )
        log = ActivityLog(
            user_id=current_user.id,
            action='ADJUSTMENT',
            module='INVENTORY',
            description=f'Stock adjusted for Fish ID {fish_id} to {new_weight}KG ({adj_type})',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        flash('Inventory adjusted successfully.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Failed to adjust inventory: {str(e)}', 'danger')

    return redirect(url_for('inventory.index'))