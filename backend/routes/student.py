from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, User, Student, Drive, Application

student_bp = Blueprint('student', __name__)

def get_student_profile(user_id):
    return Student.query.filter_by(user_id=user_id).first()

@student_bp.route('/profile', methods=['GET'])
@jwt_required() 
def get_profile():
    claims = get_jwt()
    if claims.get('role') != 'student':
        return jsonify({"message": "Student privileges required"}), 403
        
    user_id = get_jwt_identity()
    student = get_student_profile(user_id)
    user = User.query.get(user_id)
    
    return jsonify({
        "username": user.username,
        "email": user.email,
        "roll_number": student.roll_number,
        "branch": student.branch,
        "cgpa": student.cgpa
    }), 200

@student_bp.route('/drives', methods=['GET'])
@jwt_required()
def active_drives():
    cached_drives = current_app.cache.get('active_drives')
    if cached_drives:
        return jsonify(cached_drives), 200
        
    drives = Drive.query.filter_by(status='Active').all()
    res = []
    for d in drives:
        res.append({
            "id": d.id,
            "company": d.company.name,
            "title": d.title,
            "description": d.description,
            "eligibility": d.eligibility,
            "deadline": d.deadline.strftime("%Y-%m-%d")
        })
        
    current_app.cache.set('active_drives', res, timeout=60)
    return jsonify(res), 200

@student_bp.route('/applications', methods=['GET', 'POST'])
@jwt_required()
def manage_applications():
    claims = get_jwt()
    if claims.get('role') != 'student':
        return jsonify({"message": "Student privileges required"}), 403
        
    user_id = get_jwt_identity()
    student = get_student_profile(user_id)
    
    if request.method == 'GET':
        apps = Application.query.filter_by(student_id=student.id).all()
        res = []
        for a in apps:
            res.append({
                "id": a.id,
                "drive_id": a.drive_id,
                "drive_title": a.drive.title,
                "company_name": a.drive.company.name,
                "status": a.status
            })
        return jsonify(res), 200
        
    elif request.method == 'POST':
        data = request.get_json()
        drive_id = data.get('drive_id')
        
        drive = Drive.query.get(drive_id)
        if drive:
            import re
            required_cgpa = None
            cgpa_match = re.search(r'(?i)(?:cgpa[^\d]*([0-9.]+))|(?:([0-9.]+)[^\d]*cgpa)', drive.eligibility)
            if cgpa_match:
                val1 = cgpa_match.group(1)
                val2 = cgpa_match.group(2)
                required_cgpa = float(val1 or val2)
            else:
                floats = re.findall(r'\b([0-9](\.[0-9]+)?|10(\.0+)?)\b', drive.eligibility)
                if floats:
                    required_cgpa = float(floats[-1][0])

            if required_cgpa is not None:
                if float(student.cgpa) < required_cgpa:
                    return jsonify({"message": f"Ineligible: Required CGPA is {required_cgpa}"}), 400

        existing = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()
        if existing:
            return jsonify({"message": "Already applied to this drive"}), 400
            
        new_app = Application(
            student_id=student.id,
            drive_id=drive_id,
            status='applied'
        )
        db.session.add(new_app)
        try:
            db.session.commit()
        except db.exc.IntegrityError:
            db.session.rollback()
            return jsonify({"message": "Already applied to this drive"}), 400
        return jsonify({"message": "Successfully applied to drive"}), 201

@student_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    claims = get_jwt()
    if claims.get('role') != 'student':
        return jsonify({"message": "Student privileges required"}), 403
        
    user_id = get_jwt_identity()
    student = get_student_profile(user_id)
    user = User.query.get(user_id)
    
    data = request.get_json()
    if 'username' in data:
        user.username = data['username']
    if 'email' in data:
        user.email = data['email']
    if 'roll_number' in data:
        student.roll_number = data['roll_number']
    if 'branch' in data:
        student.branch = data['branch']
    if 'cgpa' in data:
        student.cgpa = float(data['cgpa'])
    if 'resume_link' in data:
        student.resume_link = data['resume_link']
        
    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Error updating profile. Username/Email/Roll number might already be taken."}), 400
        
    return jsonify({"message": "Profile updated successfully"}), 200

@student_bp.route('/applications/export', methods=['POST'])
@jwt_required()
def export_csv():
    claims = get_jwt()
    if claims.get('role') != 'student':
        return jsonify({"message": "Student privileges required"}), 403
        
    user_id = get_jwt_identity()
    student = get_student_profile(user_id)
    
    from tasks import export_student_applications_csv
    try:
        task = export_student_applications_csv.delay(student.id)
        return jsonify({"message": "Export Task Queued!", "task_id": task.id}), 202
    except Exception as e:
        return jsonify({"message": f"Export failed: {str(e)}"}), 500
