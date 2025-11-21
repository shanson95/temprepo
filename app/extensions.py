from functools import wraps
import logging
from flask import render_template
from flask_login import current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.exceptions import HTTPException

db = SQLAlchemy()
logger = logging.getLogger(__name__)
def catch_all(func):
    """Decorator to log and rollback on any unhandled exception."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as exc:
            logger.error(
                "An error occurred in %s: %s",
                func.__name__,
                exc,
                exc_info=True,
            )
            db.session.rollback()
            raise
    return wrapper


# Backwards compatibility for older imports
handle_exceptions = catch_all


def role_required(required_role):
    """
    Restrict a route to users having a specific role (enum instance).
    Returns 403 if the user lacks it.
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not getattr(current_user, "is_authenticated", False):
                return render_template("errors/unauthorized.jinja"), 403

            try:
                # current_user.roles is a list of enum values (e.g., [Role.employee, Role.auditor])
                if required_role not in current_user.roles:
                    return render_template("errors/unauthorized.jinja"), 403
            except Exception:
                # fail closed if anything goes wrong getting roles
                return render_template("errors/unauthorized.jinja"), 403

            return func(*args, **kwargs)
        return wrapper
    return decorator


class ValidationError(Exception):
  message: str
  
  def __init__(self, message):
    super().__init__(message)

    self.message = message