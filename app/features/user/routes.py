from flask_login import logout_user
from sqlalchemy.exc import IntegrityError
from flask import Blueprint, flash, redirect, render_template, request, url_for
from app.features.user.service import UserService
from app.extensions import ValidationError

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
  """Handles both the display and submission of the registration form.

  GET: Renders the registration page.
  POST: Processes the registration form submission, validates input, and creates a new user.
  """
  if request.method == "GET":
    return render_template("pages/register.jinja")

  try:
    email = request.form.get("email", "").strip()
    name = request.form.get("name", "").strip()
    password = request.form.get("password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    employee_role = request.form.get("employee") is not None
    auditor_role = request.form.get("auditor") is not None
    payroll_role = request.form.get("payroll") is not None

    if not email:
      raise ValidationError("Email is a required field")
    elif not name:
      raise ValidationError("Full Name is a required field")
    elif not password:
      raise ValidationError("Password is a required field")
    elif not confirm_password:
      raise ValidationError("Confirm Password is a required field")
    elif password != confirm_password:
      raise ValidationError("Passwords do not match")
    elif not employee_role and not auditor_role and not payroll_role:
      raise ValidationError("Select at least one role")
    
    UserService.register(
      email=email,
      name=name,
      password=password,
      employee_role=employee_role,
      auditor_role=auditor_role,
      payroll_role=payroll_role
    )
    
    return redirect(url_for("auth.login"))
  except IntegrityError as e:
    flash(f"This email is already in use", "form_error")
    return render_template("pages/register.jinja", form_data=request.form.to_dict())
  except ValidationError as e:
    flash(e.message, "form_error")
    return render_template("pages/register.jinja", form_data=request.form.to_dict())
  
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
  """Handles both the display and submission of the login form.
     
  GET: Renders the login page.
  POST: Processes the login form submission, authenticates the user, and logs them in.
  """
  if request.method == "GET":
    return render_template("pages/login.jinja")
  
  try:
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()

    if not email:
      raise ValidationError("Email is a required field")
    elif not password:
      raise ValidationError("Password is required")
    
    UserService.login(
      email=email,
      password=password
    )
    
    return redirect(url_for("main.home"))
  except ValidationError as e:
    flash(e.message, "form_error")
    return render_template("pages/login.jinja", form_data=request.form.to_dict())
  
@auth_bp.route("/logout", methods=["GET"])
def logout():
  """Logs out the current user and redirects to the login page."""
  logout_user()
  return redirect(url_for("auth.login"))