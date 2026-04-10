from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models import db, User, Company, Drive, Application

company_bp = Blueprint('company', __name__)

def get_company_profile(user_id):
    return Company.query.filter_by(user_id=user_id).first()
 
@company_bp.route('/drives', methods=['GET', 'POST'])
@jwt_required()
def handle_drives():
    claims = get_jwt()
    if claims.get('role') != 'company':
        return jsonify({"message": "Company privileges required"}), 403
        
    user_id = get_jwt_identity()
    company = get_company_profile(user_id)
    
    if request.method == 'GET':
        drives = Drive.query.filter_by(company_id=company.id).all()
        res = []
        for d in drives:
            res.append({
                "id": d.id,
                "title": d.title,
                "deadline": d.deadline.strftime("%Y-%m-%d"),
                "status": d.status
            })
        return jsonify(res), 200
        
    elif request.method == 'POST':
        if company.approval_status != 'Approved':
            return jsonify({"message": "Company must be approved by admin to create drives"}), 403
            
        data = request.get_json()
        from datetime import datetime
        deadline_date = datetime.strptime(data['deadline'], "%Y-%m-%d")
        new_drive = Drive(
            company_id=company.id,
            title=data['title'],
            description=data['description'],
            eligibility=data['eligibility'],
            deadline=deadline_date,
            status='Pending'
        )
        db.session.add(new_drive)
        db.session.commit()
        return jsonify({"message": "Drive created successfully"}), 201

@company_bp.route('/applications/<int:drive_id>', methods=['GET'])
@jwt_required()
def get_applications(drive_id):
    claims = get_jwt()
    if claims.get('role') != 'company':
        return jsonify({"message": "Company privileges required"}), 403
        
    apps = Application.query.filter_by(drive_id=drive_id).all()
    res = []
    for a in apps:
        res.append({
            "id": a.id,
            "student_id": a.student.id,
            "student_name": a.student.user.username,
            "cgpa": a.student.cgpa,
            "status": a.status
        })
    return jsonify(res), 200

@company_bp.route('/application/<int:app_id>/status', methods=['PUT'])
@jwt_required()
def update_application_status(app_id):
    claims = get_jwt()
    if claims.get('role') != 'company':
        return jsonify({"message": "Company privileges required"}), 403
        
    data = request.get_json()
    application = Application.query.get_or_404(app_id)
    application.status = data.get('status')
    db.session.commit()
    return jsonify({"message": "Application status updated"}), 200

@company_bp.route('/applications/<int:drive_id>/export', methods=['POST'])
@jwt_required()
def export_csv(drive_id):
    claims = get_jwt()
    if claims.get('role') != 'company':
        return jsonify({"message": "Company privileges required"}), 403
        
    from tasks import export_applications_csv
    try:
        task = export_applications_csv.delay(drive_id, claims.get('sub'))
        return jsonify({"message": "Export Task Queued!", "task_id": task.id}), 202
    except Exception as e:
        return jsonify({"message": f"Export failed: {str(e)}"}), 500

