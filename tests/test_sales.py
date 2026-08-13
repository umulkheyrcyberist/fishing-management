def test_sales_flow(auth_client):
    auth_client.post('/customers/add', data={'full_name': 'Supermarket Corp'}, follow_redirects=True)
    auth_client.post('/fish/add', data={'name': 'Snapper', 'species': 'Lutjanus', 'purchase_price': '3.00', 'selling_price': '6.00'}, follow_redirects=True)

    # Initial purchase to add stock
    auth_client.post('/suppliers/add', data={'name': 'Fisherman Sam'}, follow_redirects=True)
    auth_client.post('/purchases/add', data={'supplier_id': '1', 'fish_id': '1', 'quantity': '1', 'weight_kg': '100', 'unit_cost': '3.00', 'paid_amount': '300.00'}, follow_redirects=True)

    res = auth_client.post('/sales/add', data={
        'customer_id': '1',
        'fish_id': '1',
        'quantity': '1',
        'weight_kg': '20',
        'unit_price': '6.00',
        'discount': '0.00',
        'paid_amount': '120.00'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'INV-' in res.data