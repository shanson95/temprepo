import pytest
from app.extensions import db
from app.features.trip.models import Trip, TripStatus

def test_trip_detail_page_displayed(client, logged_in_employee, add_trip):
    """Test that trip details are displayed correctly"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee)
    
    response = client.get(f'/trip/{trip.id}')
    assert response.status_code == 200
    assert b'Test Trip' in response.data

def test_expenses_displayed_for_trip(client, logged_in_employee, add_expense, add_trip):
    """Test that expenses for a trip are displayed"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee)
    expense = add_expense("Test Expense", 100.00, trip=trip)
    
    response = client.get(f'/trip/{expense.trip_id}')
    assert response.status_code == 200
    assert b'Test Expense' in response.data
    assert b'$100.00' in response.data

def test_add_expense_functionality(client, logged_in_employee, add_trip):
    """Test that employees can add expenses to their trips"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee)
    
    data = {
        'expense_name': 'New Expense',
        'category': 'travel',
        'amount': '75.50',
        'description': 'Test description'
    }
    
    response = client.post(
        f'/trip/{trip.id}/add_expense',
        data=data,
        follow_redirects=True
    )
    
    assert response.status_code == 200
    
    # Verify expense was added
    from app.features.expense.models import Expense
    expenses = Expense.query.filter_by(trip_id=trip.id).all()
    assert len(expenses) > 0
    assert any(exp.name == 'New Expense' for exp in expenses)

def test_remove_expense_functionality(client, logged_in_employee, add_expense, add_trip):
    """Test that employees can remove expenses from their trips"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee)
    expense = add_expense("To Be Removed", 50.00, trip=trip)
    expense_id = expense.id
    
    # Remove the expense
    response = client.post(
        f'/trip/{expense.trip_id}/remove_expense/{expense_id}',
        follow_redirects=True
    )
    
    assert response.status_code == 200
    
    # Verify expense was removed
    from app.features.expense.models import Expense
    expense = db.session.get(Expense, expense_id)
    assert expense is None

def test_update_status_to_pending(client, logged_in_employee, add_trip):
    """Test that employees can change trip status from draft to pending"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee, status=TripStatus.draft)
    
    # Verify trip starts as draft
    assert trip.status == TripStatus.draft
    
    # Update status
    data = {'status': 'pending'}
    response = client.post(
        f'/trip/{trip.id}/update_status',
        data=data,
        follow_redirects=True
    )
    
    assert response.status_code == 200
    
    # Verify status was updated
    trip = db.session.get(Trip, trip.id)
    assert trip.status == TripStatus.pending

def test_status_badges_displayed(client, logged_in_employee, add_trip):
    """Test that color-coded status badges are displayed"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee, status=TripStatus.draft)
    
    response = client.get(f'/trip/{trip.id}')
    assert response.status_code == 200
    # Check for draft badge
    assert b'Draft' in response.data

