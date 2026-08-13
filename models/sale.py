from datetime import datetime
from app import db


class Sale(db.Model):
    __tablename__ = 'sales'

    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    sale_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    fish_id = db.Column(db.Integer, db.ForeignKey('fish.id'), nullable=False)
    quantity = db.Column(db.Numeric(12, 2), nullable=False)
    weight_kg = db.Column(db.Numeric(12, 2), nullable=False)
    unit_price = db.Column(db.Numeric(12, 2), nullable=False)
    discount = db.Column(db.Numeric(12, 2), default=0.00)
    tax = db.Column(db.Numeric(12, 2), default=0.00)
    total = db.Column(db.Numeric(12, 2), nullable=False)
    cogs = db.Column(db.Numeric(12, 2), default=0.00)
    paid_amount = db.Column(db.Numeric(12, 2), default=0.00)
    balance = db.Column(db.Numeric(12, 2), default=0.00)
    payment_status = db.Column(db.String(20), default='Credit')  # Paid, Partial, Credit
    notes = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('sales', lazy='dynamic'))
    payments = db.relationship('Payment', backref='sale', lazy='dynamic')

    def __repr__(self):
        return f"<Sale {self.invoice_number}>"