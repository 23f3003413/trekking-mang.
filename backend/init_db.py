
from app import app, db
from models import User, Trek, Booking, StaffProfile


def auto_admin_creation():
    admin_email = "admin@gmail.com"

    existing_admin = User.query.filter_by(
        email=admin_email
    ).first()

    if not existing_admin:
        admin_user = User(
            name="Super Admin",
            email=admin_email,
            role="Admin",
            is_active=True
        )

        admin_user.set_password("admin123")

        db.session.add(admin_user)
        db.session.commit()

        print("Default Admin created successfully.")
    else:
        print("Admin already exists. Skipping creation.")


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        auto_admin_creation()
        print("Database initialization complete.")
