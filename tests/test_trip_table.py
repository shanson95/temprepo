import pytest
from app.features.trip.models import TripStatus
from app.features.user.models import Role


def test_trip_table_shows_trip_name(client, logged_in_employee, add_trip):
    """test trip names display correctly"""

    employee = logged_in_employee()
    add_trip("Test trip", user =employee)

    response = client.get("/")
    assert b"Test" in response.data

def test_trip_table_shows_distance(client, logged_in_employee, add_trip):
    """test trip-dstance displays correctly"""

    employee = logged_in_employee()
    add_trip("test trip", user =employee, distance=727.0)

    response = client.get("/")
    assert b"727.0" in response.data

def test_trip_table_shows_total_cost(client, logged_in_employee, add_trip, add_expense):
    """test trip total exps display correctly"""

    employee = logged_in_employee()
    trip = add_trip("test trip", user =employee)
    add_expense("Hotel", 727.00, trip=trip)
    add_expense("Food", 272.00, trip=trip)

    response = client.get("/")
    assert b"999.00" in response.data    

def test_trip_table_shows_status(client, logged_in_employee, add_trip):
    """test trip status display correctly"""

    employee = logged_in_employee()
    add_trip("draft type trip", user =employee, status=TripStatus.draft)
    add_trip("pending type trip", user =employee, status=TripStatus.pending)

    response = client.get("/")
    assert b"draft" in response.data   
    assert b"pending" in response.data  

def test_trip_table_shows_view(client, logged_in_employee, add_trip):
    """test view link displays correctly for each trip"""

    employee = logged_in_employee()
    trip = add_trip("test trip", user=employee)

    response = client.get("/")
    assert b"View" in response.data   
    assert f"/trip/{trip.id}".encode() in response.data  


def test_trip_table_show_current_user_trip(client, logged_in_employee, add_trip, add_user):
    """test that user can only see their trips in table"""

    employee = logged_in_employee()
    other_emp = add_user("other@test.com", "Other Emp", roles=[Role.employee])
    add_trip("current test trip", user=employee)
    add_trip("other test trip", user=other_emp)

    response = client.get("/")
    assert b"current" in response.data   
    assert b"other" not in response.data  

def test_trip_table_show_multiple_trips(client, logged_in_employee, add_trip, add_expense):
    """test that muiltiple trips show all their info"""

    employee = logged_in_employee()
    trip1 = add_trip("trip1", user=employee, distance=727.0, status=TripStatus.draft)
    trip2 = add_trip("trip2", user=employee, distance=272.0, status=TripStatus.pending)

    add_expense("trip1 exp", 50.00, trip=trip1)
    add_expense("trip2 exp", 75.00, trip=trip2)

    response = client.get("/")
    assert b"trip1" in response.data   
    assert b"trip2" in response.data  
    assert b"727.0" in response.data   
    assert b"272.0" in response.data 
    assert b"50.00" in response.data   
    assert b"75.00" in response.data 