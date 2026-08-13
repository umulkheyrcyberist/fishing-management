from datetime import datetime
from app import db


class Business(db.Model):
    __tablename__ = 'businesses'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False, default='INAMACALIN FISHING MANAGEMENT')
    phone = db.Column(db.String(50), nullable=True)
    email = db.Column(db.String(100), nullable=True)
    address = db.Column(db.Text, nullable=True)
    currency = db.Column(db.String(10), default='USD')
    exchange_rate = db.Column(db.Numeric(12, 4), default=1.0000)
    logo_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Business {self.name}>"