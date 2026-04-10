from app import create_app
from models import db, User
from werkzeug.security import generate_password_hash

def init_database():
    app = create_app()
    
    with app.app_context():
        db.create_all()
        
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("Creating default admin user...")
            admin_user = User(
                username='admin',
                email='admin@ppa.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                active=True
            )
            db.session.add(admin_user)
            db.session.commit()
            print("Admin user created successfully: admin / admin123")
        else:
            print("Admin user already found in DB.") 
            
        print("Database Initialization Complete.")

if __name__ == '__main__':
    init_database()
