import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret")
    SQLALCHEMY_DATABASE_URI = os.environ.get("SQLALCHEMY_DATABASE_URI", "sqlite:///instance/app.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    API_BASE_URL = os.environ.get("API_BASE_URL", "")
    API_MEMBERSHIP_ENDPOINT = os.environ.get("API_MEMBERSHIP_ENDPOINT", "")
    API_ROOM_ENDPOINT = os.environ.get("API_ROOM_ENDPOINT", "")
