from datetime import datetime
from app import db


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    expense_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    currency = db.Column(db.String(10), default='USD')
    exchange_rate = db.Column(db.Numeric(12, 4), default=1.0000)
    payment_method = db.Column(db.String(30), default='Cash')
    expense_date = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    notes = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    user = db.relationship('User', backref=db.backref('expenses', lazy='dynamic'))

    def __repr__(self):
        return f"<Expense {self.expense_number} - {self.amount}>"