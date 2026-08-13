def test_purchase_flow(auth_client):
    auth_client.post('/suppliers/add', data={'name': 'Red Sea Boats', 'phone': '999'}, follow_redirects=True)
    auth_client.post('/fish/add', data={'name': 'Kingfish', 'species': 'Scomberomorus', 'purchase_price': '4.00', 'selling_price': '7.00'}, follow_redirects=True)

    res = auth_client.post('/purchases/add', data={
        'supplier_id': '1',
        'fish_id': '1',
        'quantity': '1',
        'weight_kg': '50',
        'unit_cost': '4.00',
        'paid_amount': '100.00'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'PUR-' in res.data