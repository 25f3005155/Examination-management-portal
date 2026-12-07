import os
from flask import Flask
from backend.models import db
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)


app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///emp.dp"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")


db.init_app(app)


app.app_context().push()


from backend import controller


db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
