import pytest
from app.extensions import db
from app.features.trip.models import Trip, TripStatus

def test_create_trip_with_valid_data(client, logged_in_employee):
    """Test creating a trip with valid name, distance, and dates"""
    logged_in_employee()
    
    data = {
        'trip_name': 'Business Trip',
        'distance': '500',
        'start_date': '2025-01-01',
        'end_date': '2025-01-05'
    }
    
    response = client.post('/create_trip', data=data, follow_redirects=True)
    assert response.status_code == 200
    
    # Verify trip was created
    trip = Trip.query.filter_by(name='Business Trip').first()
    assert trip is not None
    assert trip.distance == 500.0
    assert trip.status == TripStatus.draft

def test_trip_validation_name_required(client, logged_in_employee):
    """Test that trip name is required"""
    logged_in_employee()
    
    data = {
        'distance': '500',
        'start_date': '2025-01-01',
        'end_date': '2025-01-05'
    }
    
    response = client.post('/create_trip', data=data, follow_redirects=True)
    assert b'Trip name is required' in response.data

def test_trip_validation_distance_required(client, logged_in_employee):
    """Test that distance is required"""
    logged_in_employee()
    
    data = {
        'trip_name': 'Business Trip',
        'start_date': '2025-01-01',
        'end_date': '2025-01-05'
    }
    
    response = client.post('/create_trip', data=data, follow_redirects=True)
    assert b'Distance is required' in response.data

def test_trip_validation_dates_required(client, logged_in_employee):
    """Test that dates are required"""
    logged_in_employee()
    
    data = {
        'trip_name': 'Business Trip',
        'distance': '500'
    }
    
    response = client.post('/create_trip', data=data, follow_redirects=True)
    assert b'Both start and end dates are required' in response.data

def test_trip_validation_end_date_after_start(client, logged_in_employee):
    """Test that end date must be after start date"""
    logged_in_employee()
    
    data = {
        'trip_name': 'Business Trip',
        'distance': '500',
        'start_date': '2025-01-10',
        'end_date': '2025-01-05'  # Before start date
    }
    
    response = client.post('/create_trip', data=data, follow_redirects=True)
    assert b'End date must be after start date' in response.data

def test_trip_distance_displayed(client, logged_in_employee, add_trip):
    """Test that distance is displayed on trip detail page"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee, distance=250.5)
    
    response = client.get(f'/trip/{trip.id}')
    assert response.status_code == 200
    assert b'250.5 miles' in response.data

def test_total_expenses_displayed(client, logged_in_employee, add_trip, add_expense):
    """Test that total expenses are displayed on trip detail page"""
    employee = logged_in_employee()
    trip = add_trip("Test Trip", user=employee)
    add_expense("Expense 1", 100.00, trip=trip)
    add_expense("Expense 2", 50.00, trip=trip)
    
    response = client.get(f'/trip/{trip.id}')
    assert response.status_code == 200
    assert b'$150.00' in response.data

