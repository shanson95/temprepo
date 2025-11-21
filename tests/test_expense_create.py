import io
import pytest
from decimal import Decimal
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.features.user.models import User, Role, user_roles
from app.features.expense.models import Expense, ExpenseImage

@pytest.fixture
def app():
    class TestConfig:
        ENV = "testing"
        DEBUG = True
        SECRET_KEY = "test"
        SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
        SQLALCHEMY_TRACK_MODIFICATIONS = False
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

def mk_user(email, roles):
    u = User(email=email, name="U", password_hash=generate_password_hash("pw"))
    db.session.add(u); db.session.commit()
    for r in roles:
        db.session.execute(user_roles.insert().values(user_id=u.id, role=r))
    db.session.commit()
    return u

def login(client, email, pw="pw"):
    return client.post("/login", data={"email": email, "password": pw}, follow_redirects=True)

def test_create_expense_minimal_ok(app, client):
    with app.app_context():
        mk_user("e@example.com", [Role.employee])
    login(client, "e@example.com")

    resp = client.post("/expenses/new", data={
        "category": "meal",
        "amount": "12.34",
        "description": "Lunch"
    }, follow_redirects=False)
    assert resp.status_code in (200, 201)

    with app.app_context():
        exps = db.session.query(Expense).all()
        assert len(exps) == 1
        assert exps[0].amount == Decimal("12.34")

def test_create_expense_with_file(app, client):
    with app.app_context():
        mk_user("e2@example.com", [Role.employee])
    login(client, "e2@example.com")

    fake = (io.BytesIO(b"hello"), "receipt.txt")
    resp = client.post("/expenses/new", data={
        "category": "Travel",   
        "amount": "1.00",
        "description": "Bus",
        "receipt": fake
    }, content_type="multipart/form-data")
    assert resp.status_code in (200, 201)

    with app.app_context():
        exps = db.session.query(Expense).all()
        imgs = db.session.query(ExpenseImage).all()
        assert len(exps) == 1
        assert len(imgs) == 1
        assert imgs[0].expense_id == exps[0].id

def test_invalid_amount_rejected(app, client):
    with app.app_context():
        mk_user("e3@example.com", [Role.employee])
    login(client, "e3@example.com")

    resp = client.post("/expenses/new", data={
        "category": "meal",
        "amount": "0",
        "description": "x"
    })
    assert resp.status_code == 400
    assert b"greater than 0" in resp.data or b"Amount" in resp.data

def test_missing_description_rejected(app, client):
    with app.app_context():
        mk_user("e4@example.com", [Role.employee])
    login(client, "e4@example.com")

    resp = client.post("/expenses/new", data={
        "category": "meal",
        "amount": "5.00",
        "description": ""
    })
    assert resp.status_code == 400
