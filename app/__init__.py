import os
from dotenv import load_dotenv
from flask import Flask
from flask_login import LoginManager

from app.extensions import db
from app.decorators import form_errors
from app.features.main.routes import main_bp
from app.features.user.routes import auth_bp
from app.features.trip.routes import trip_bp
from app.features.expense.routes import expense_bp

from app.features.user.models import User, Role
from app.features.trip.models import TripStatus
from app.features.expense.models import ExpenseCategory


def create_app(config_class=None):
    load_dotenv()

    app = Flask(__name__)

    # -----------------------------
    # Config handling
    # -----------------------------
    if config_class is None:
        # Normal dev/prod run: use DevConfig
        app.config.from_object("app.config.DevConfig")
    else:
        # TESTS or run.py pass a config class explicitly
        app.config.from_object(config_class)

    # Ensure we have a DB URI for non-testing runs
    if not app.config.get("TESTING", False):
        if not app.config.get("SQLALCHEMY_DATABASE_URI"):
            app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
                "SQLALCHEMY_DATABASE_URI",
                "sqlite:///app.db",
            )

    # Uploads + secret key
    app.config.setdefault(
        "UPLOAD_FOLDER",
        os.path.join(app.root_path, "static", "uploads"),
    )

    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = os.getenv(
            "SECRET_KEY",
            "dev-secret-change-me",
        )

    app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)

    # -----------------------------
    # Extensions + blueprints
    # -----------------------------
    db.init_app(app)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(trip_bp)
    app.register_blueprint(expense_bp)

    # Make sure tables exist for the current engine
    with app.app_context():
        db.create_all()

    # -----------------------------
    # Login manager
    # -----------------------------
    login_manager = LoginManager()
    login_manager.login_view = "auth.login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id: str):
        return db.session.get(User, int(user_id))

    # -----------------------------
    # Enums in templates
    # -----------------------------
    @app.context_processor
    def inject_enums():
        return dict(
            Role=Role,
            ExpenseCategory=ExpenseCategory,
            TripStatus=TripStatus,
        )
    app.jinja_env.globals["form_errors"] = form_errors
    return app