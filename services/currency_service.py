from decimal import Decimal
from models.business import Business


class CurrencyService:

    @staticmethod
    def get_business_config():
        biz = Business.query.first()
        if not biz:
            return {'currency': 'USD', 'exchange_rate': Decimal('1.0000')}
        return {
            'currency': biz.currency or 'USD',
            'exchange_rate': Decimal(str(biz.exchange_rate or '1.0000'))
        }

    @classmethod
    def convert_amount(cls, amount, from_curr='USD', to_curr='SLSH'):
        if amount is None:
            return Decimal('0.00')
        
        num_amount = Decimal(str(amount))
        if from_curr == to_curr:
            return num_amount.quantize(Decimal('0.01'))

        biz_cfg = cls.get_business_config()
        rate = biz_cfg['exchange_rate']

        if from_curr == 'USD' and to_curr == 'SLSH':
            return (num_amount * rate).quantize(Decimal('0.01'))
        elif from_curr == 'SLSH' and to_curr == 'USD':
            if rate == 0:
                return Decimal('0.00')
            return (num_amount / rate).quantize(Decimal('0.01'))

        return num_amount.quantize(Decimal('0.01'))

    @classmethod
    def format_currency(cls, amount, currency='USD'):
        if amount is None:
            amount = 0.00
        val = Decimal(str(amount))
        if currency == 'SLSH':
            return f"SLSH {val:,.2f}"
        return f"${val:,.2f}"