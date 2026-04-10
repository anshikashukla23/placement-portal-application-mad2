from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, User, Company, Student, Drive

admin_bp = Blueprint('admin', __name__) 

def admin_required():
    claims = get_jwt()
    if claims.get('role') != 'admin':
        return False
    return True

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
        
    cache = current_app.cache
    stats = cache.get('admin_stats')
    if stats is None:
        from models import Application
        total_students = Student.query.count()
        total_companies = Company.query.count()
        total_drives = Drive.query.count()
        total_applications = Application.query.count()
        
        stats = {
            "students": total_students,
            "companies": total_companies,
            "drives": total_drives,
            "applications": total_applications
        }
       
        cache.set('admin_stats', stats, timeout=1)
    
    return jsonify(stats), 200

@admin_bp.route('/applications', methods=['GET'])
@jwt_required()
def get_applications():
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    
    from models import Application
    apps = Application.query.all()
    res = []
    for a in apps:
        res.append({
            "id": a.id,
            "student_name": a.student.user.username,
            "roll_number": a.student.roll_number,
            "drive_title": a.drive.title,
            "company_name": a.drive.company.name,
            "status": a.status,
            "applied_on": a.applied_on.strftime("%Y-%m-%d")
        })
    return jsonify(res), 200

@admin_bp.route('/companies', methods=['GET'])
@jwt_required()
def get_companies():
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    
    companies = Company.query.all()
    res = []
    for c in companies:
        user = User.query.get(c.user_id)
        res.append({
            "id": c.id,
            "name": c.name,
            "website": c.website,
            "status": c.approval_status,
            "email": user.email,
            "hr_contact": user.username,
            "user_id": user.id
        })
    return jsonify(res), 200

@admin_bp.route('/company/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_company_status(id):
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
        
    data = request.get_json()
    new_status = data.get('status')
    
    company = Company.query.get_or_404(id)
    company.approval_status = new_status
   
    user = User.query.get(company.user_id)
    if new_status == 'Approved':
        user.active = True
    else:
        user.active = False
        
    db.session.commit()
    return jsonify({"message": "Company status updated"}), 200
@admin_bp.route('/drives', methods=['GET'])
@jwt_required()
def get_drives():
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    drives = Drive.query.all()
    res = []
    for d in drives:
        res.append({
            "id": d.id,
            "company": d.company.name,
            "title": d.title,
            "eligibility": d.eligibility,
            "deadline": d.deadline.strftime("%Y-%m-%d"),
            "status": d.status
        })
    return jsonify(res), 200

@admin_bp.route('/students', methods=['GET'])
@jwt_required()
def get_students():
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    students = Student.query.all()
    res = []
    for s in students:
        user = User.query.get(s.user_id)
        res.append({
            "id": s.id,
            "user_id": user.id,
            "name": user.username,
            "email": user.email,
            "roll_number": s.roll_number,
            "branch": s.branch,
            "cgpa": s.cgpa,
            "active": user.active
        })
    return jsonify(res), 200

@admin_bp.route('/drive/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_drive_status(id):
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    data = request.get_json()
    drive = Drive.query.get_or_404(id)
    drive.status = data.get('status')
    db.session.commit()
    return jsonify({"message": "Drive status updated"}), 200

@admin_bp.route('/user/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_user_status(id):
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    data = request.get_json()
    user = User.query.get_or_404(id)
    user.active = data.get('active', False)
    db.session.commit()
    return jsonify({"message": "User status updated"}), 200

@admin_bp.route('/company/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_company(id):
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    from models import Application, Drive
    company = Company.query.get_or_404(id)
    user = User.query.get(company.user_id)
    
    for drive in company.drives:
        Application.query.filter_by(drive_id=drive.id).delete()
    Drive.query.filter_by(company_id=company.id).delete()
    
    db.session.delete(company)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Company deleted"}), 200

@admin_bp.route('/student/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_student(id):
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    from models import Application
    student = Student.query.get_or_404(id)
    user = User.query.get(student.user_id)
    
    Application.query.filter_by(student_id=student.id).delete()
    
    db.session.delete(student)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Student deleted"}), 200

@admin_bp.route('/drive/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_drive(id):
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    from models import Application
    drive = Drive.query.get_or_404(id)
    
    Application.query.filter_by(drive_id=drive.id).delete()
    
    db.session.delete(drive)
    db.session.commit()
    return jsonify({"message": "Drive deleted"}), 200

@admin_bp.route('/search', methods=['GET'])
@jwt_required()
def search():
    if not admin_required():
        return jsonify({"message": "Admin privileges required"}), 403
    q = request.args.get('q', '')
    
    students = Student.query.join(User).filter(User.username.ilike(f'%{q}%') | Student.roll_number.ilike(f'%{q}%')).all()
    s_res = [{"id": s.user.id, "type": "student", "name": s.user.username, "identifier": s.roll_number, "active": s.user.active} for s in students]
    
    companies = Company.query.filter(Company.name.ilike(f'%{q}%')).all()
    c_res = [{"id": c.user.id, "type": "company", "name": c.name, "identifier": c.website, "active": c.user.active} for c in companies]
    
    return jsonify(s_res + c_res), 200
