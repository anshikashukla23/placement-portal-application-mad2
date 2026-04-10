from app import create_app
from models import db, User, Student, Company, Drive, Application
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

def seed_database():
    app = create_app()
    
    with app.app_context():
        print("Resetting database...")

        db.create_all()

        admin = User.query.filter_by(role='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@ppa.com',
                password_hash=generate_password_hash('admin123'),
                role='admin',
                active=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Admin created")
        else:
            print("Admin already exists")

        Application.query.delete()
        Drive.query.delete()
        Company.query.delete()
        Student.query.delete()
        User.query.filter(User.role != 'admin').delete()
        db.session.commit()

        print("Creating dummy data...")

        s1_user = User(
            username='johndoe',
            email='john@student.com',
            password_hash=generate_password_hash('password123'),
            role='student',
            active=True
        )
        db.session.add(s1_user)
        db.session.flush()

        s1 = Student(
            user_id=s1_user.id,
            roll_number='CS001',
            branch='CSE',
            cgpa=8.5,
            resume_link='resume_john.pdf'
        )
        db.session.add(s1)

        s2_user = User(
            username='janesmith',
            email='jane@student.com',
            password_hash=generate_password_hash('password123'),
            role='student',
            active=True
        )
        db.session.add(s2_user)
        db.session.flush()

        s2 = Student(
            user_id=s2_user.id,
            roll_number='ME001',
            branch='Mechanical',
            cgpa=6.2,
            resume_link='resume_jane.pdf'
        )
        db.session.add(s2)

        c1_user = User(
            username='googlehr',
            email='hr@google.com',
            password_hash=generate_password_hash('password123'),
            role='company',
            active=True
        )
        db.session.add(c1_user)
        db.session.flush()

        c1 = Company(
            user_id=c1_user.id,
            name='Google',
            description='Tech Company',
            website='https://google.com',
            approval_status='Approved'
        )
        db.session.add(c1)

        c2_user = User(
            username='startuphr',
            email='hr@startup.com',
            password_hash=generate_password_hash('password123'),
            role='company',
            active=False
        )
        db.session.add(c2_user)
        db.session.flush()

        c2 = Company(
            user_id=c2_user.id,
            name='StartupX',
            description='Startup',
            website='https://startup.com',
            approval_status='Pending'
        )
        db.session.add(c2)

        db.session.commit()

        d1 = Drive(
            company_id=c1.id,
            title='Software Engineer',
            description='Backend Developer',
            eligibility='CSE, CGPA >= 7.5',
            deadline=datetime.utcnow() + timedelta(days=7),
            status='Approved'
        )
        db.session.add(d1)

        db.session.commit()

        app1 = Application(
            student_id=s1.id,
            drive_id=d1.id,
            status='Applied'
        )
        db.session.add(app1)

        db.session.commit()

        print("✅ Dummy data inserted successfully!")

if __name__ == '__main__':
    seed_database()