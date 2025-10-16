import os

class Config:
	#wireone using your db password
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "mysql+pymysql://root:root123@localhost/dms_db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")

    # business constraints
    MAX_AGENT_HOURS = 10
    MAX_AGENT_KM = 100
    MINUTES_PER_KM = 5
