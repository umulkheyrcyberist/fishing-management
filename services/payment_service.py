from decimal import Decimal
from models.customer import Customer
from models.supplier import Supplier
from models.payment import Payment
from models.sale import Sale
from models.purchase import Purchase
from app import db


class PaymentService:

    @classmethod
    def process_customer_payment(cls, customer_id, amount, payment_method, reference, user_id, sale_id=None, notes=None):
        amt = Decimal(str(amount))
        customer = Customer.query.get(customer_id)
        if not customer:
            raise ValueError("Customer not found")

        customer.current_balance -= amt

        sale = None
        if sale_id:
            sale = Sale.query.get(sale_id)
            if sale:
                sale.paid_amount += amt
                sale.balance = sale.total - sale.paid_amount
                if sale.balance <= 0:
                    sale.payment_status = 'Paid'
                elif sale.paid_amount > 0:
                    sale.payment_status = 'Partial'

        payment_num = f"PAY-CST-{db.session.query(Payment).count() + 1001}"
        payment = Payment(
            payment_number=payment_num,
            payment_type='Customer',
            customer_id=customer_id,
            sale_id=sale_id,
            amount=amt,
            payment_method=payment_method,
            reference=reference,
            user_id=user_id,
            notes=notes
        )
        db.session.add(payment)
        return payment

    @classmethod
    def process_supplier_payment(cls, supplier_id, amount, payment_method, reference, user_id, purchase_id=None, notes=None):
        amt = Decimal(str(amount))
        supplier = Supplier.query.get(supplier_id)
        if not supplier:
            raise ValueError("Supplier not found")

        supplier.current_balance -= amt

        purchase = None
        if purchase_id:
            purchase = Purchase.query.get(purchase_id)
            if purchase:
                purchase.paid_amount += amt
                purchase.balance = purchase.total_cost - purchase.paid_amount
                if purchase.balance <= 0:
                    purchase.payment_status = 'Paid'
                elif purchase.paid_amount > 0:
                    purchase.payment_status = 'Partial'

        payment_num = f"PAY-SUP-{db.session.query(Payment).count() + 1001}"
        payment = Payment(
            payment_number=payment_num,
            payment_type='Supplier',
            supplier_id=supplier_id,
            purchase_id=purchase_id,
            amount=amt,
            payment_method=payment_method,
            reference=reference,
            user_id=user_id,
            notes=notes
        )
        db.session.add(payment)
        return payment