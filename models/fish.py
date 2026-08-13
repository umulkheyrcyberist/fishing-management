from datetime import datetime
from app import db


class Fish(db.Model):
    __tablename__ = 'fish'

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), default='Fresh')  # Fresh, Whole, Cut, Frozen
    unit = db.Column(db.String(20), default='KG')
    purchase_price = db.Column(db.Numeric(12, 2), nullable=False, default=0.00)
    selling_price = db.Column(db.Numeric(12, 2), nullable=False, default=0.00)
    min_stock_level = db.Column(db.Numeric(12, 2), default=10.00)
    image_path = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    inventory = db.relationship('Inventory', backref='fish', uselist=False, cascade="all, delete-orphan")
    purchases = db.relationship('Purchase', backref='fish', lazy='dynamic')
    sales = db.relationship('Sale', backref='fish', lazy='dynamic')

    def __repr__(self):
        return f"<Fish {self.name} ({self.species})>"