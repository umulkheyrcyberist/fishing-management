def test_inventory_flow(auth_client):
    res_fish = auth_client.post('/fish/add', data={
        'name': 'Yellowfin Tuna',
        'species': 'Thunnus albacares',
        'category': 'Fresh',
        'purchase_price': '5.00',
        'selling_price': '8.00',
        'min_stock_level': '10.00'
    }, follow_redirects=True)
    assert res_fish.status_code == 200
    assert b'Yellowfin Tuna' in res_fish.data