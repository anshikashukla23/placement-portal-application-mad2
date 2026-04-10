from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from models import db 
from datetime import timedelta

import os

def create_app():
    app = Flask(__name__)

    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'instance', 'ppa.db')
    
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    app.config['JWT_SECRET_KEY'] = 'development-secret-key' 
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=12)
    
    db.init_app(app)
    CORS(app)
    jwt = JWTManager(app)
    
    from flask_caching import Cache
    app.config['CACHE_TYPE'] = 'SimpleCache'
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300
    cache = Cache(app)
    app.cache = cache 
    
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.company import company_bp
    from routes.student import student_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(company_bp, url_prefix='/api/company')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    
    @app.route('/', methods=['GET'])
    def home():
        return jsonify({"message": "Welcome to the Placement Portal API"})

    @app.route('/api/task_status/<task_id>', methods=['GET'])
    def task_status(task_id):
        from celery_worker import celery_app
        task = celery_app.AsyncResult(task_id)
        return jsonify({
            "task_id": task.id,
            "state": task.state,
            "result": str(task.info) if task.info else None
        }), 200
        
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
