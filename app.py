from flask import Flask
from backend.models import db

app = None

def initial_setup():
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///emp.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = "emp-development-secret"

    db.init_app(app)
    app.app_context().push()

    print("Examination Management Portal started!")

    return app


app = initial_setup()

from backend import controller

if __name__ == "__main__":
    app.run(debug=True)
