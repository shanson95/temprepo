import pytest
from app.features.trip.models import TripStatus
from app.features.user.models import Role

def test_my_exp_show_draft_total(client, logged_in_employee, add_trip, add_expense):
    """test that draft exps are correctly totaled"""
    
    employee = logged_in_employee()
    draft_trip = add_trip("draft type trip", user=employee, status=TripStatus.draft)

    add_expense("exp1", 27.00, trip=draft_trip)
    add_expense("exp2", 72.00, trip=draft_trip)

    response = client.get("/")
    assert b"99.00" in response.data

def test_my_exp_show_pending_total(client, logged_in_employee, add_trip, add_expense):
    """test that pending exps are correctly totaled"""
    
    employee = logged_in_employee()
    pending_trip = add_trip("pending type trip", user=employee, status=TripStatus.pending)

    add_expense("exp1", 127.00, trip=pending_trip)
    add_expense("exp2", 172.00, trip=pending_trip)

    response = client.get("/")
    assert b"299.00" in response.data    

def test_my_exp_show_approved_total(client, logged_in_employee, add_trip, add_expense):
    """test that approved exps are correctly totaled"""
    
    employee = logged_in_employee()
    app_trip = add_trip("aproved type trip", user=employee, status=TripStatus.approved)

    add_expense("exp1", 721.00, trip=app_trip)
    add_expense("exp2", 27.50, trip=app_trip)

    response = client.get("/")
    assert b"748.50" in response.data    

def test_my_exp_show_total(client, logged_in_employee, add_trip, add_expense):
    """test that total exps are correctly totaled"""
    
    employee = logged_in_employee()
    app_trip = add_trip("aproved type trip", user=employee, status=TripStatus.approved)
    pending_trip = add_trip("pending type trip", user=employee, status=TripStatus.pending)
    draft_trip = add_trip("draft type trip", user=employee, status=TripStatus.draft)

    add_expense("draft1", 721.00, trip=app_trip)
    add_expense("pend2", 27.50, trip=app_trip)
    add_expense("app2", 400.00, trip=app_trip)

    response = client.get("/")
    assert b"1148.50" in response.data   

def test_my_exp_show_zero_for_no_trips(client, logged_in_employee, add_trip, add_expense):
    """test that total exps are correctly totaled"""
    
    employee = logged_in_employee()

    response = client.get("/")
    assert b"0.00" in response.data   

def test_trip_table_show_current_user_trip(client, logged_in_employee, add_trip, add_user, add_expense):
    """test that user can only see their exps in table"""

    employee = logged_in_employee()
    other_emp = add_user("other@test.com", "Other Emp", roles=[Role.employee])
    curr_user_trip = add_trip("current test trip", user=employee, status=TripStatus.draft)
    other_user_trip = add_trip("other user test trip", user=other_emp, status=TripStatus.draft)

    add_expense("curr user exp", 27.50, trip=curr_user_trip)
    add_expense("other user exp", 400.00, trip=other_user_trip)

    response = client.get("/")
    assert b"27.50" in response.data   
    assert b"400.00" not in response.data  

def test_my_exp_show_zero_for_paid_status(client, logged_in_employee, add_trip, add_expense):
    """test that approved exps are correctly totaled"""
    
    employee = logged_in_employee()
    paid_trip = add_trip("paid type trip", user=employee, status=TripStatus.paid)

    add_expense("exp1", 721.00, trip=paid_trip)

    response = client.get("/")
    assert b"0.00" in response.data    