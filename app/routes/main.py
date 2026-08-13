from flask import Blueprint, redirect, url_for, request, render_template
from flask_login import login_required
from models.customer import Customer
from models.supplier import Supplier
from models.fish import Fish
from models.sale import Sale
from models.purchase import Purchase

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    return redirect(url_for('dashboard.index'))


@main_bp.route('/search')
@login_required
def search():
    query = request.args.get('q', '').strip()
    results = {
        'customers': [],
        'suppliers': [],
        'fish': [],
        'sales': [],
        'purchases': []
    }
    
    if query:
        results['customers'] = Customer.query.filter(
            (Customer.full_name.ilike(f'%{query}%')) | (Customer.customer_code.ilike(f'%{query}%'))
        ).limit(10).all()
        
        results['suppliers'] = Supplier.query.filter(
            (Supplier.name.ilike(f'%{query}%')) | (Supplier.supplier_code.ilike(f'%{query}%'))
        ).limit(10).all()
        
        results['fish'] = Fish.query.filter(
            (Fish.name.ilike(f'%{query}%')) | (Fish.code.ilike(f'%{query}%')) | (Fish.species.ilike(f'%{query}%'))
        ).limit(10).all()

        results['sales'] = Sale.query.filter(
            Sale.invoice_number.ilike(f'%{query}%')
        ).limit(10).all()

        results['purchases'] = Purchase.query.filter(
            Purchase.purchase_number.ilike(f'%{query}%')
        ).limit(10).all()

    return render_template('search_results.html', query=query, results=results)