import pytest
from datetime import datetime, timedelta

from app import create_app
from app.extensions import db
from app.config import TestConfig
from app.features.user.models import User, Role, user_roles
from app.features.trip.models import Trip, TripStatus
from app.features.expense.models import Expense, ExpenseCategory


@pytest.fixture
def app():
    app = create_app(TestConfig)
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.app_context():
        db.drop_all()
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def add_user(app):
    def _add(email: str, name: str, password_hash: str = "test_hash", roles: list = None):
        user = User(email=email, name=name, password_hash=password_hash)
        db.session.add(user)
        db.session.commit()

        if roles:
            for role in roles:
                db.session.execute(user_roles.insert().values(user_id=user.id, role=role))
            db.session.commit()

        return user
    return _add


@pytest.fixture
def add_trip(app, add_user):
    def _add(name: str, user=None, status: TripStatus = TripStatus.draft, distance: float = 100.0):
        if not user:
            user = add_user("employee@test.com", "Test Employee", roles=[Role.employee])

        trip = Trip(
            name=name,
            user_id=user.id,
            start_time=datetime.now() - timedelta(days=5),
            end_time=datetime.now() - timedelta(days=3),
            distance=distance,
            status=status,
        )
        db.session.add(trip)
        db.session.commit()
        return trip
    return _add


@pytest.fixture
def add_expense(app, add_trip):
    def _add(
        name: str,
        amount: float,
        category: ExpenseCategory = ExpenseCategory.travel,
        trip=None,
        description: str = None,
    ):
        if not trip:
            trip = add_trip("Test Trip")

        expense = Expense(
            name=name,
            category=category,
            amount=amount,
            trip_id=trip.id,
            description=description,
        )
        db.session.add(expense)
        db.session.commit()
        return expense
    return _add


@pytest.fixture
def logged_in_employee(app, client, add_user):
    def _login():
        employee = add_user("employee@test.com", "Test Employee", roles=[Role.employee])
        with client.session_transaction() as sess:
            sess["_user_id"] = str(employee.id)
            sess["_fresh"] = True
        return employee
    return _login