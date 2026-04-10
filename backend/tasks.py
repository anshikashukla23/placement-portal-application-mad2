from celery_worker import celery_app
from models import db, Application, Student, Drive, Company, User
from flask import render_template
from celery.schedules import crontab
import csv
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText 
from datetime import datetime, timedelta

SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
SENDER_EMAIL = 'kanshikashukia235@gmail.com'
SENDER_PASSWORD = 'oxdc lzid aqyh juxd' 

def send_email(to_email, subject, html_content):
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(html_content, 'html'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        server.quit()

        print(f"Email sent to {to_email}")
    except Exception as e:
        print("Email error:", e)

@celery_app.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):

    sender.add_periodic_task(crontab(minute=0, hour=18), daily_reminders.s(), name='daily-reminder')
    
    sender.add_periodic_task(crontab(day_of_month='1', hour=0, minute=0), monthly_report.s(), name='monthly-report')

@celery_app.task
def daily_reminders():
    print("Running Daily Reminder...")
    from app import create_app
    from flask import current_app
    app = current_app if current_app else create_app()
    with app.app_context():
        students = Student.query.all()
        drives = Drive.query.filter_by(status='Active').all()

        for student in students:
            if student.user.email:
                html = render_template(
                    "daily_reminder.html",
                    student_name=student.user.username,
                    active_drives=drives
                )

                send_email(
                    student.user.email,
                    "Daily Reminder - Placement Drives",
                    html
                )

    return "Done"

@celery_app.task
def monthly_report():
    print("Running Monthly Report...")
    from app import create_app
    from flask import current_app
    from models import db
    app = current_app if current_app else create_app()
    with app.app_context():
        now = datetime.utcnow()

        first_day_of_current_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        last_month = first_day_of_current_month - timedelta(days=1)
        first_day_of_last_month = last_month.replace(day=1)

        drives_conducted = Drive.query.filter(Drive.created_at >= first_day_of_last_month, Drive.created_at < first_day_of_current_month).count()
        students_applied = db.session.query(Application.student_id).filter(Application.applied_on >= first_day_of_last_month, Application.applied_on < first_day_of_current_month).distinct().count()
        students_selected = Application.query.filter(Application.status == 'selected', Application.applied_on >= first_day_of_last_month, Application.applied_on < first_day_of_current_month).count()

        html = render_template(
            "monthly_report.html",
            month_name=first_day_of_last_month.strftime('%B %Y'),
            drives_conducted=drives_conducted,
            students_applied=students_applied,
            students_selected=students_selected
        )

        admin = User.query.filter_by(role='admin').first()

        if admin and admin.email:
            send_email(admin.email, f"Monthly Report - {first_day_of_last_month.strftime('%B %Y')}", html)

    return "Report Sent"

@celery_app.task
def export_applications_csv(drive_id, user_id):
    print("Exporting CSV for drive:", drive_id)
    from app import create_app
    from flask import current_app
    app = current_app if current_app else create_app()
    with app.app_context():
        from sqlalchemy.orm import joinedload
        apps = Application.query.options(
            joinedload(Application.student).joinedload(Student.user)
        ).filter_by(drive_id=drive_id).all()

        filename = f"drive_{drive_id}_applications.csv"
        filepath = os.path.join(os.getcwd(), filename)

        with open(filepath, 'w', newline='') as file:
            writer = csv.writer(file)

            writer.writerow(['Name', 'Roll', 'Branch', 'CGPA', 'Status'])

            for a in apps:
                writer.writerow([
                    a.student.user.username,
                    a.student.roll_number,
                    a.student.branch,
                    a.student.cgpa,
                    a.status
                ])

        print("CSV Created:", filepath)

        user = User.query.get(user_id)

        if user and user.email:
            send_email(
                user.email,
                "CSV Export Completed",
                f"<p>Your export is ready: {filename}</p>"
            )

    return filepath

@celery_app.task
def export_student_applications_csv(student_id):
    print("Exporting Student CSV:", student_id)
    from app import create_app
    from flask import current_app
    app = current_app if current_app else create_app()
    with app.app_context():
        from sqlalchemy.orm import joinedload
        apps = Application.query.options(
            joinedload(Application.drive).joinedload(Drive.company)
        ).filter_by(student_id=student_id).all()

        filename = f"student_{student_id}_applications.csv"
        filepath = os.path.join(os.getcwd(), filename)

        with open(filepath, 'w', newline='') as file:
            writer = csv.writer(file)

            writer.writerow(['Drive', 'Company', 'Status', 'Date'])

            for a in apps:
                writer.writerow([
                    a.drive.title,
                    a.drive.company.name,
                    a.status,
                    a.applied_on
                ])

        student = Student.query.get(student_id)

        if student and student.user.email:
            send_email(
                student.user.email,
                "Export Done",
                f"<p>Your CSV is ready: {filename}</p>"
            )

    return filepath
