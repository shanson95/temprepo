from functools import wraps
import logging

from flask import redirect, render_template
from flask_login import current_user, login_required

from app.features.user.models import Role


def catch_all(
    *, error_message: str = "<h1>Internal Server Error</h1>", error_code: int = 500
):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logging.exception(f"An error occurred in {func.__name__}: {e}")
                return render_template("errors/server_error.jinja"), 500

        return wrapper

    return decorator

def form_errors(form=None):
    """Return a list of all form errors for rendering in templates."""
    errors = []

    # If no form was passed, just return an empty list so templates don't blow up
    if form is None:
        return errors

    if getattr(form, "errors", None):
        for field, msgs in form.errors.items():
            for msg in msgs:
                errors.append(f"{field}: {msg}")
    return errors

def require_roles(
    *,
    roles: list[Role],
    redirect_to: str | None = None,
):
    """Require the current user to have a specific role to access this route

    Args:
      roles (list[Role]): A list of which roles are able to access this route
      redirect_to (str | None): The URL to redirect to if the user does not have the role. By default, renders a "401 Unauthorized" template.
    """

    def decorator(func):
        @wraps(func)
        @login_required
        def wrapper(*args, **kwargs):
            if not any(role in roles for role in current_user.roles):
                if redirect_to is not None:
                    return redirect(redirect_to)
                return render_template("errors/unauthorized.jinja"), 401
            return func(*args, **kwargs)

        return wrapper

    return decorator
