import os
from flask import Flask,session
from backend.models import db
from dotenv import load_dotenv
from backend.models import Users

load_dotenv()
app = Flask(__name__)


app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///emp.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")


db.init_app(app)

@app.context_processor
def inject_user():
    user_id = session.get("user_id")

    logged_in_user = None

    if user_id:
        logged_in_user = db.session.get(Users, user_id)

    return {"logged_in_user": logged_in_user}


app.app_context().push()


from backend.routes import auth, admin, examiner, student


db.create_all()

def create_admin():

    admin = Users.query.filter_by(role="admin").first()

    if admin is None:

        admin_email = os.environ.get("ADMIN_EMAIL")
        admin_password = os.environ.get("ADMIN_PASSWORD")

        new_admin = Users(
            username="admin",
            full_name="System Admin",
            email=admin_email,
            password=admin_password,
            role="admin",
            is_approved=True,
            is_active=True
        )

        db.session.add(new_admin)
        db.session.commit()

create_admin()

if __name__ == "__main__":
    app.run(debug=True)
