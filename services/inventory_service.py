from decimal import Decimal
from datetime import datetime
from app import db
from models.inventory import Inventory, StockMovement
from models.fish import Fish


class InventoryService:

    @staticmethod
    def initialize_inventory(fish_id):
        inv = Inventory.query.filter_by(fish_id=fish_id).first()
        if not inv:
            inv = Inventory(
                fish_id=fish_id,
                quantity_in_stock=Decimal('0.00'),
                weight_kg_in_stock=Decimal('0.00'),
                avg_unit_cost=Decimal('0.00')
            )
            db.session.add(inv)
            db.session.flush()
        return inv

    @classmethod
    def record_stock_in(cls, fish_id, quantity, weight_kg, unit_cost, reference, user_id, notes=None):
        inv = cls.initialize_inventory(fish_id)
        qty = Decimal(str(quantity))
        weight = Decimal(str(weight_kg))
        cost = Decimal(str(unit_cost))

        # Weighted Average Cost Calculation
        current_total_val = inv.weight_kg_in_stock * inv.avg_unit_cost
        new_incoming_val = weight * cost
        new_weight = inv.weight_kg_in_stock + weight

        if new_weight > 0:
            inv.avg_unit_cost = (current_total_val + new_incoming_val) / new_weight
        else:
            inv.avg_unit_cost = cost

        inv.quantity_in_stock += qty
        inv.weight_kg_in_stock += weight
        inv.last_updated = datetime.utcnow()

        movement = StockMovement(
            fish_id=fish_id,
            movement_type='IN',
            quantity=qty,
            weight_kg=weight,
            unit_cost=cost,
            total_value=weight * cost,
            reference=reference,
            notes=notes or 'Stock added',
            user_id=user_id
        )
        db.session.add(movement)
        return inv

    @classmethod
    def record_stock_out(cls, fish_id, quantity, weight_kg, reference, user_id, allow_negative=False, notes=None):
        inv = cls.initialize_inventory(fish_id)
        qty = Decimal(str(quantity))
        weight = Decimal(str(weight_kg))

        if not allow_negative and inv.weight_kg_in_stock < weight:
            raise ValueError(f"Insufficient stock. Available: {inv.weight_kg_in_stock} KG, Requested: {weight} KG")

        inv.quantity_in_stock -= qty
        inv.weight_kg_in_stock -= weight
        inv.last_updated = datetime.utcnow()

        movement = StockMovement(
            fish_id=fish_id,
            movement_type='OUT',
            quantity=qty,
            weight_kg=weight,
            unit_cost=inv.avg_unit_cost,
            total_value=weight * inv.avg_unit_cost,
            reference=reference,
            notes=notes or 'Stock deducted for sale',
            user_id=user_id
        )
        db.session.add(movement)
        return inv

    @classmethod
    def adjust_stock(cls, fish_id, new_quantity, new_weight_kg, movement_type, reference, user_id, notes=None):
        inv = cls.initialize_inventory(fish_id)
        old_weight = inv.weight_kg_in_stock
        new_weight = Decimal(str(new_weight_kg))
        diff_weight = new_weight - old_weight

        inv.quantity_in_stock = Decimal(str(new_quantity))
        inv.weight_kg_in_stock = new_weight
        inv.last_updated = datetime.utcnow()

        movement = StockMovement(
            fish_id=fish_id,
            movement_type=movement_type,  # SPOILED, DAMAGED, ADJUSTMENT
            quantity=Decimal(str(new_quantity)),
            weight_kg=diff_weight,
            unit_cost=inv.avg_unit_cost,
            total_value=abs(diff_weight) * inv.avg_unit_cost,
            reference=reference,
            notes=notes,
            user_id=user_id
        )
        db.session.add(movement)
        return inv

    @classmethod
    def get_total_inventory_value(cls):
        inventories = Inventory.query.all()
        return sum(inv.weight_kg_in_stock * inv.avg_unit_cost for inv in inventories if inv.weight_kg_in_stock > 0)