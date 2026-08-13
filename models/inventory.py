from datetime import datetime
from app import db


class Inventory(db.Model):
    __tablename__ = 'inventory'

    id = db.Column(db.Integer, primary_key=True)
    fish_id = db.Column(db.Integer, db.ForeignKey('fish.id'), nullable=False, unique=True)
    quantity_in_stock = db.Column(db.Numeric(12, 2), default=0.00)
    weight_kg_in_stock = db.Column(db.Numeric(12, 2), default=0.00)
    avg_unit_cost = db.Column(db.Numeric(12, 2), default=0.00)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Inventory FishID:{self.fish_id} Weight:{self.weight_kg_in_stock}KG>"


class StockMovement(db.Model):
    __tablename__ = 'stock_movements'

    id = db.Column(db.Integer, primary_key=True)
    fish_id = db.Column(db.Integer, db.ForeignKey('fish.id'), nullable=False)
    movement_type = db.Column(db.String(30), nullable=False)  # IN, OUT, SPOILED, DAMAGED, ADJUSTMENT, RETURN
    quantity = db.Column(db.Numeric(12, 2), nullable=False)
    weight_kg = db.Column(db.Numeric(12, 2), nullable=False)
    unit_cost = db.Column(db.Numeric(12, 2), default=0.00)
    total_value = db.Column(db.Numeric(12, 2), default=0.00)
    reference = db.Column(db.String(100), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    fish = db.relationship('Fish', backref=db.backref('stock_movements', lazy='dynamic'))
    user = db.relationship('User', backref=db.backref('stock_movements', lazy='dynamic'))

    def __repr__(self):
        return f"<StockMovement {self.movement_type} {self.weight_kg}KG>"