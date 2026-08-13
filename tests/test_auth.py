def test_login_logout(client):
    res = client.post('/auth/login', data={'username': 'admin', 'password': 'Admin@12345'}, follow_redirects=True)
    assert res.status_code == 200
    assert b'Executive Dashboard' in res.data

    res_logout = client.get('/auth/logout', follow_redirects=True)
    assert res_logout.status_code == 200
    assert b'Logged out' in res_logout.data or b'Login' in res_logout.data