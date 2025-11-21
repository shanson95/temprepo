from datetime import date, datetime
import logging

from flask_login import current_user
from sqlalchemy import select
from app.extensions import db
from app.features.expense.models import Expense, ExpenseCategory
from app.features.trip.models import Trip


class TripService:
    @staticmethod
    def get_trips_for_user():
        """Get all trips that belong to the current user

        Returns:
          A list of every trip that the current user owns.
        """
        trips = db.session.execute(
            select(Trip).filter_by(user_id=current_user.id)
        ).scalars()
        return [trip for trip in trips]

    @staticmethod
    def create_trip(
        name: str,
        distance: int,
        beginning_date: date,
        ending_date: date,
    ):
        """Create a new trip in the database

        Args:
          name (str): The name of the trip.
          distance (int): The distance that the user travelled for the trip.
          beginning_date (date): When the trip started.
          ending_date (date): When the trip ended.

        Returns:
          The newly created Trip object
        """
        try:
            new_trip = Trip(
                user_id=current_user.id,
                name=name,
                distance=distance,
                start_time=beginning_date,
                end_time=ending_date,
            )

            db.session.add(new_trip)
            db.session.commit()

            if distance > 50:
                TripService.add_meals_for_trip(new_trip)

            return new_trip
        except Exception as e:
            logging.error(e)
            db.session.rollback()
            raise e

    @staticmethod
    def add_meals_for_trip(trip: Trip):
        """Add meals automatically to a trip based on the per-diem allowance

        Args:
          trip (Trip): The trip to add meals for.
        """
        delta = trip.end_time - trip.start_time
        days = delta.days

        try:
            meals: list[Expense] = []

            for i in range(days * 3):  # 3 meals per day (i.e. 1 per 8 hours)
                new_meal_expense = Expense(
                    name="Pre-Approved Meal",
                    category=ExpenseCategory.meal,
                    amount=50,
                    description="Pre-approved meal (3 per day)",
                    trip=trip,
                )
                meals.append(new_meal_expense)

            db.session.add_all(meals)
            db.session.commit()
        except Exception as e:
            logging.exception(e)
            db.session.rollback()
            raise e
