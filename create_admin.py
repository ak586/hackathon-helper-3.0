import sys
import argparse
from sqlalchemy.orm import Session
from backend.database.db import engine, SessionLocal
from backend.models.user import User, UserRole
from backend.utils.hashing import hash_password

def create_admin(email: str, username: str, password: str):
    db: Session = SessionLocal()
    try:
        # Check if user already exists
        existing_user = db.query(User).filter((User.email == email) | (User.username == username)).first()
        if existing_user:
            print(f"User with email {email} or username {username} already exists.")
            # Promote to admin if already exists
            existing_user.role = UserRole.ADMIN
            db.commit()
            print(f"Successfully promoted existing user {username} to ADMIN.")
            return

        admin_user = User(
            email=email,
            username=username,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True
        )
        db.add(admin_user)
        db.commit()
        print(f"Successfully created ADMIN user: {username}")
    except Exception as e:
        print(f"Error creating admin: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create an Admin user in the database.")
    parser.add_argument("--email", required=True, help="Admin email address")
    parser.add_argument("--username", required=True, help="Admin username")
    parser.add_argument("--password", required=True, help="Admin password")
    
    args = parser.parse_args()
    create_admin(args.email, args.username, args.password)
