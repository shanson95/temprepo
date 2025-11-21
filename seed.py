from datetime import datetime, timedelta
from decimal import Decimal
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.features.user.models import User, Role, user_roles
from app.features.trip.models import Trip, TripStatus, TripComment
from app.features.expense.models import Expense, ExpenseCategory, ExpenseImage
from app.features.ledger.models import LineItem

def seed_database():
    """Seed the database with sample data"""
    
    # Clear existing data
    print("Clearing existing data...")
    db.session.execute(user_roles.delete())
    ExpenseImage.query.delete()
    Expense.query.delete()
    TripComment.query.delete()
    Trip.query.delete()
    LineItem.query.delete()
    User.query.delete()
    db.session.commit()
    
    print("Creating users...")
    # Create users
    employee1 = User(
        email="john.doe@company.com",
        name="John Doe",
        password_hash=generate_password_hash("password123")
    )
    
    employee2 = User(
        email="jane.smith@company.com",
        name="Jane Smith",
        password_hash=generate_password_hash("password123")
    )
    
    auditor = User(
        email="auditor@company.com",
        name="Alice Auditor",
        password_hash=generate_password_hash("password123")
    )
    
    payroll_user = User(
        email="payroll@company.com",
        name="Bob Payroll",
        password_hash=generate_password_hash("password123")
    )
    
    db.session.add_all([employee1, employee2, auditor, payroll_user])
    db.session.commit()
    
    # Assign roles
    print("Assigning roles...")
    db.session.execute(
        user_roles.insert().values([
            {"user_id": employee1.id, "role": Role.employee},
            {"user_id": employee2.id, "role": Role.employee},
            {"user_id": auditor.id, "role": Role.auditor},
            {"user_id": payroll_user.id, "role": Role.payroll},
        ])
    )
    db.session.commit()
    
    print("Creating trips...")
    # Create trips
    trip1 = Trip(
        name="Client Meeting - NYC",
        user_id=employee1.id,
        start_time=datetime.now() - timedelta(days=7),
        end_time=datetime.now() - timedelta(days=5),
        distance=895.0,
        status=TripStatus.approved
    )
    
    trip2 = Trip(
        name="Conference - San Francisco",
        user_id=employee1.id,
        start_time=datetime.now() - timedelta(days=3),
        end_time=datetime.now() - timedelta(days=1),
        distance=500.0,
        status=TripStatus.pending
    )
    
    trip3 = Trip(
        name="Training Session - Boston",
        user_id=employee2.id,
        start_time=datetime.now() - timedelta(days=10),
        end_time=datetime.now() - timedelta(days=8),
        distance=350.0,
        status=TripStatus.returned
    )
    
    db.session.add_all([trip1, trip2, trip3])
    db.session.commit()
    
    print("Creating expenses...")
    # Create expenses for trips
    expense1 = Expense(
        user_id=employee1.id,
        trip_id=trip1.id,
        name="Hotel Stay",
        category=ExpenseCategory.travel,
        amount=Decimal("450.00"),
        description="3 nights at Marriott Downtown",
    )
    
    expense2 = Expense(
        user_id=employee1.id,
        trip_id=trip1.id,
        name="Client Dinner",
        category=ExpenseCategory.meal,
        amount=Decimal("125.50"),
        description="Dinner with clients at Steakhouse",
    )
    
    expense3 = Expense(
        user_id=employee1.id,
        trip_id=trip2.id,
        name="Conference Registration",
        category=ExpenseCategory.entertainment,
        amount=Decimal("599.00"),
        description="Tech Summit 2024 registration fee",
    )

    expense4 = Expense(
        user_id=employee2.id,
        trip_id=trip3.id,
        name="Office Supplies",
        category=ExpenseCategory.supplies_incidentals,
        amount=Decimal("45.75"),
        description="Notebooks and pens for training",
    )

    expense5 = Expense(
        user_id=employee2.id,
        trip_id=trip3.id,
        name="Mileage to Airport",
        category=ExpenseCategory.mileage,
        amount=Decimal("32.50"),
        description="65 miles @ $0.50/mile",
    )
    
    db.session.add_all([expense1, expense2, expense3, expense4, expense5])
    db.session.commit()
    
    print("Creating expense images...")
    # Create sample expense images (using minimal placeholder data)
    image1 = ExpenseImage(
        expense_id=expense1.id,
        name="hotel_receipt.jpg",
        mime_type="image/jpeg",
        data=b"\x89PNG\r\n\x1a\n"  # Minimal PNG header as placeholder
    )
    
    image2 = ExpenseImage(
        expense_id=expense2.id,
        name="dinner_receipt.pdf",
        mime_type="application/pdf",
        data=b"%PDF-1.4"  # Minimal PDF header as placeholder
    )
    
    db.session.add_all([image1, image2])
    db.session.commit()
    
    # print("Creating trip comments...")
    # # Create trip comments
    # comment1 = TripComment(
    # trip_id=trip1.id,
    # text="All expenses look good. Approved.",
    # created_at=datetime.now() - timedelta(days=4)
    # )

    # comment2 = TripComment(
    # trip_id=trip3.id,
    # text="Please provide a receipt for the office supplies expense.",
    # created_at=datetime.now() - timedelta(days=7)
    # )

    # comment3 = TripComment(
    # trip_id=trip3.id,
    # text="Receipt attached. Please review.",
    # created_at=datetime.now() - timedelta(days=6)
    # )
    
    # db.session.add_all([comment1, comment2, comment3])
    db.session.commit()
    
    print("Creating line items...")
    # Create line items (payment records)
    line_item1 = LineItem(
        payee_id=employee1.id,
        amount=575.50,
        issued_at=datetime.now() - timedelta(days=3),
        check_number="CHK-1001"
    )
    
    line_item2 = LineItem(
        payee_id=employee2.id,
        amount=78.25,
        issued_at=datetime.now() - timedelta(days=1),
        check_number="CHK-1002"
    )
    
    db.session.add_all([line_item1, line_item2])
    db.session.commit()
    
    print("Database seeded successfully!")
    print(f"\nCreated:")
    print(f"  - {User.query.count()} users")
    print(f"  - {Trip.query.count()} trips")
    print(f"  - {Expense.query.count()} expenses")
    print(f"  - {ExpenseImage.query.count()} expense images")
    print(f"  - {TripComment.query.count()} comments")
    print(f"  - {LineItem.query.count()} line items")
    print("\nSample credentials:")
    print("  Employee: john.doe@company.com / password123")
    print("  Employee: jane.smith@company.com / password123")
    print("  Auditor: auditor@company.com / password123")
    print("  Payroll: payroll@company.com / password123")

if __name__ == "__main__":
    from app import create_app
    
    app = create_app()
    with app.app_context():
        seed_database()