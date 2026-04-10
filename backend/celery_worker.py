from celery import Celery
from app import create_app

app = create_app()

def make_celery(app):
    celery = Celery(
        app.import_name, 
        backend='redis://localhost:6379/1',  
        broker='redis://localhost:6379/2'
    )
    celery.conf.update(app.config)
    celery.conf.timezone = 'Asia/Kolkata'
    celery.conf.enable_utc = False
    
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask
    return celery

celery_app = make_celery(app)

import tasks
