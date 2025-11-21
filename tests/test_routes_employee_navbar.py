def test_report_link_visible_for_employee(client, logged_in_employee):
    """Test that the Report link is visible in navbar for employees"""
    logged_in_employee()
    response = client.get('/')
    assert response.status_code == 200
    assert b'Report' in response.data

def test_report_page_accessible(client, logged_in_employee):
    """Test that employees can access the /report page"""
    logged_in_employee()
    response = client.get('/report')
    assert response.status_code == 200

