from flask import request, jsonify
from . import auth_bp
from models import db, User, Student, Company
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from sqlalchemy.exc import IntegrityError 

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    role = data.get('role')
    
    user = User.query.filter_by(email=email, role=role).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Invalid email, role, or password"}), 401
        
    if not user.active:
        return jsonify({"message": "Account is inactive/pending approval"}), 403
        
    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    
    return jsonify({
        "message": "Login successful",
        "token": access_token,
        "role": user.role
    }), 200

@auth_bp.route('/register/student', methods=['POST'])
def register_student():
    data = request.get_json()
    
    if User.query.filter_by(username=data.get('username')).first() or User.query.filter_by(email=data.get('email')).first():
        return jsonify({"message": "Username or Email already exists"}), 400
        
    try:
        new_user = User(
            username=data['username'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role='student',
            active=True 
        )
        db.session.add(new_user)
        db.session.flush() 
        
        new_student = Student(
            user_id=new_user.id,
            roll_number=data['roll_number'],
            branch=data['branch'],
            cgpa=float(data['cgpa'])
        )
        db.session.add(new_student)
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        if 'student.roll_number' in str(e.orig).lower():
            return jsonify({"message": "Roll number already registered"}), 400
        return jsonify({"message": "Database error: Please check your details"}), 400
    except KeyError as e:
        db.session.rollback()
        return jsonify({"message": f"Missing required field: {str(e)}"}), 400
    except ValueError as e:
        db.session.rollback()
        return jsonify({"message": "Invalid data format (e.g., CGPA must be a number)"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An unexpected error occurred during registration"}), 500
        
    return jsonify({"message": "Student registered successfully"}), 201

@auth_bp.route('/register/company', methods=['POST'])
def register_company():
    data = request.get_json()
    
    if User.query.filter_by(username=data.get('username')).first() or User.query.filter_by(email=data.get('email')).first():
        return jsonify({"message": "Username or Email already exists"}), 400
        
    try:
        new_user = User(
            username=data['username'],
            email=data['email'],
            password_hash=generate_password_hash(data['password']),
            role='company',
            active=False 
        )
        db.session.add(new_user)
        db.session.flush()
        
        new_company = Company(
            user_id=new_user.id,
            name=data['name'],
            description=data.get('description', ''),
            website=data.get('website', ''),
            approval_status='Pending'
        )
        db.session.add(new_company)
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        return jsonify({"message": "Company details already exist or are invalid"}), 400
    except KeyError as e:
        db.session.rollback()
        return jsonify({"message": f"Missing required field: {str(e)}"}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "An unexpected error occurred during registration"}), 500
        
    return jsonify({"message": "Company registered successfully and is pending approval"}), 201

