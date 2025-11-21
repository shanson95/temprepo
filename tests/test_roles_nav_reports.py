import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.features.user.models import User, Role, user_roles

@pytest.fixture
def app():
    class TestConfig:
        ENV = 'testing'
        DEBUG = True
        SECRET_KEY = 'test'
        SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
        SQLALCHEMY_TRACK_MODIFICATIONS = False
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

def create_user(email, password, name, roles):
    u = User(email=email, name=name, password_hash=generate_password_hash(password))
    db.session.add(u); db.session.commit()
    for r in roles:
        db.session.execute(user_roles.insert().values(user_id=u.id, role=r))
    db.session.commit()
    return u

def login(client, email, password):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)

def test_employee_cannot_see_reports_link_or_access_page(app, client):
    with app.app_context():
        create_user("emp@example.com", "pw", "Emp", [Role.employee])
    login(client, "emp@example.com", "pw")
    resp = client.get("/", follow_redirects=True)
    assert b"Approver Reports" not in resp.data
    resp2 = client.get("/reports")
    assert resp2.status_code == 403

def test_auditor_sees_reports_link_and_can_access(app, client):
    with app.app_context():
        create_user("aud@example.com", "pw", "Aud", [Role.employee, Role.auditor])
    login(client, "aud@example.com", "pw")
    resp = client.get("/", follow_redirects=True)
    assert b"Approver Reports" in resp.data
    resp2 = client.get("/reports")
    assert resp2.status_code == 200
    assert b"Approver Reports" in resp2.data
    
def test_unauthenticated_redirects_to_login(client):
    # No login; should redirect to /login because of @login_required
    resp = client.get("/reports", follow_redirects=False)
    assert resp.status_code in (302, 303)
    assert "/login" in resp.headers.get("Location", "")

def test_payroll_only_cannot_access(app, client):
    from werkzeug.security import generate_password_hash
    from app.features.user.models import User, Role, user_roles
    from app.extensions import db

    with app.app_context():
        u = User(email="payonly@example.com", name="Pay Only",
                 password_hash=generate_password_hash("pw"))
        db.session.add(u); db.session.commit()
        db.session.execute(user_roles.insert().values(user_id=u.id, role=Role.payroll))
        db.session.commit()

    client.post("/login", data={"email": "payonly@example.com", "password": "pw"}, follow_redirects=True)

    # Link hidden
    resp = client.get("/", follow_redirects=True)
    assert b"Approver Reports" not in resp.data

    # Direct access forbidden
    resp2 = client.get("/reports")
    assert resp2.status_code == 403