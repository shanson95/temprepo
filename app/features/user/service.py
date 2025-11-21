from sqlalchemy import insert, select
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, current_user

from app.features.user.models import Role, User, user_roles
from app.extensions import db, ValidationError

class UserService:
  @staticmethod
  def register(
    email: str,
    name: str,
    password: str,
    employee_role: bool,
    auditor_role: bool,
    payroll_role: bool
  ):
    """Registers a new user with the provided details and roles.
    
    Args:
        email (str): The user's email address.
        name (str): The user's full name.
        password (str): The user's password.
        employee_role (bool): Whether to assign the employee role.
        auditor_role (bool): Whether to assign the auditor role.
        payroll_role (bool): Whether to assign the payroll role.
    Raises:
        Exception: If there is an error during user creation or role assignment.
    Returns:
        None
    """
    try:
      new_user = User(
        email=email,
        name=name,
        password_hash=generate_password_hash(password)
      )

      db.session.add(new_user)
      db.session.commit()

      if employee_role:
        db.session.execute(insert(user_roles).values(user_id=new_user.id, role=Role.employee))

      if auditor_role:
        db.session.execute(insert(user_roles).values(user_id=new_user.id, role=Role.auditor))

      if payroll_role:
        db.session.execute(insert(user_roles).values(user_id=new_user.id, role=Role.payroll))

      db.session.commit()
    except Exception as e:
      db.session.rollback()
      raise e
    
  @staticmethod
  def login(
    email: str,
    password: str,
  ):
    user = db.session.execute(select(User).filter_by(email=email)).scalar()

    if not user or not check_password_hash(user.password_hash, password):
      raise ValidationError("Invalid email or password")
    
    login_user(user, remember=True)

  """uses flask current_user to name the emoployee currently logged in, returns None if not authenticated"""
  def get_user_info(self):
    if current_user.is_authenticated:
      return {"name": current_user.name}
    return None