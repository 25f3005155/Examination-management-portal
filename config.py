import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "emp-development-secret")

    SQLALCHEMY_DATABASE_URI = "sqlite:///emp.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False