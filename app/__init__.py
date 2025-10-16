from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from celery import Celery
from .config import Config

db = SQLAlchemy()
celery = Celery(__name__, backend=None, broker=None)

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    # configure celery
    celery.conf.update(app.config)
    # ensure tasks run in flask app context
    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)
    celery.Task = ContextTask

    # register API blueprint if any
    from .api import api_blueprint
    app.register_blueprint(api_blueprint, url_prefix="/api")

    return app
