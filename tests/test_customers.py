def test_create_customer(auth_client):
    res = auth_client.post('/customers/add', data={
        'full_name': 'Ali Hassan',
        'phone': '123456789',
        'email': 'ali@test.com',
        'address': 'Port Side',
        'customer_type': 'Wholesale',
        'credit_limit': '500.00'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Ali Hassan' in res.data