
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DB_DIR = os.path.join(BASE_DIR, 'database')
os.makedirs(DB_DIR, exist_ok=True)

REPORTS_DIR = os.path.join(BASE_DIR, 'reports', 'generated')
os.makedirs(REPORTS_DIR, exist_ok=True)


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'change-this-secret-key')

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///' + os.path.join(DB_DIR, 'testflow.db')
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    REPORTS_DIR = REPORTS_DIR
