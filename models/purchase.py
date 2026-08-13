from datetime import datetime
from app import db


class Purchase(db.Model):
    __tablename__ = 'purchases'

    id = db.Column(db.Integer, primary_key=True)
    purchase_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    purchase_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    fish_id = db.Column(db.Integer, db.ForeignKey('fish.id'), nullable=False)
    quantity = db.Column(db.Numeric(12, 2), nullable=False)
    weight_kg = db.Column(db.Numeric(12, 2), nullable=False)
    unit_cost = db.Column(db.Numeric(12, 2), nullable=False)
    total_cost = db.Column(db.Numeric(12, 2), nullable=False)
    paid_amount = db.Column(db.Numeric(12, 2), default=0.00)
    balance = db.Column(db.Numeric(12, 2), default=0.00)
    payment_status = db.Column(db.String(20), default='Unpaid')  # Paid, Partial, Unpaid
    notes = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('purchases', lazy='dynamic'))
    payments = db.relationship('Payment', backref='purchase', lazy='dynamic')

    def __repr__(self):
        return f"<Purchase {self.purchase_number}>"