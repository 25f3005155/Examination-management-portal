
from flask import (
    current_app as app,
    render_template,
    redirect,
    request,
    url_for,
    session
)

from backend.models import db, Users


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email")
    password = request.form.get("password")

    if not email or not password:
        return render_template(
            "login.html",
            error="Please enter both email and password."
        )

    user = Users.query.filter_by(email=email).first()

    if user is None:
        return render_template(
            "login.html",
            error="No account found with this email."
        )

    if user.password != password:
        return render_template(
            "login.html",
            error="Incorrect password."
        )

    if not user.is_approved:
        return render_template(
            "login.html",
            error="Your account is awaiting admin approval."
        )

    if not user.is_active:
        return render_template(
            "login.html",
            error="Your account has been deactivated."
        )

    session["user_id"] = user.id
    session["role"] = user.role

    if user.role == "admin":
        return redirect(url_for("admin_dashboard"))

    elif user.role == "examiner":
        return redirect(url_for("examiner_dashboard"))

    else:
        return redirect(url_for("student_dashboard"))




@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    username = request.form.get("username")
    full_name = request.form.get("full_name")
    email = request.form.get("email")
    phone = request.form.get("phone")
    department = request.form.get("department")
    password = request.form.get("password")
    role = request.form.get("role")

    if not username or not full_name or not email or not password:
        return render_template(
            "register.html",
            error="Please fill in all required fields."
        )

    if len(password) < 6:
        return render_template(
            "register.html",
            error="Password must contain at least 6 characters."
        )

    if role not in ["student", "examiner"]:
        return render_template(
            "register.html",
            error="Please select a valid role."
        )

    existing_user = Users.query.filter_by(username=username).first()

    if existing_user:
        return render_template(
            "register.html",
            error="This username is already taken."
        )

    existing_mail = Users.query.filter_by(email=email).first()

    if existing_mail:
        return render_template(
            "register.html",
            error="An account with this email already exists."
        )

    new_user = Users(
        username=username,
        full_name=full_name,
        email=email,
        phone=phone,
        department=department,
        password=password,
        role=role,
        is_approved=(role == "student")
    )

    db.session.add(new_user)
    db.session.commit()

    if role == "examiner":
        return render_template(
            "login.html",
            success="Registration successful! Your account is waiting for Admin approval."
        )

    return render_template(
        "login.html",
        success="Registration successful! You can now log in."
    )


@app.route("/admin")
def admin_dashboard():

    if session.get("role") != "admin":
        return redirect(url_for("home"))

    return "Welcome Admin"


@app.route("/examiner")
def examiner_dashboard():

    if session.get("role") != "examiner":
        return redirect(url_for("home"))

    return "Welcome Examiner"


@app.route("/student")
def student_dashboard():

    if session.get("role") != "student":
        return redirect(url_for("home"))

    return "Welcome Student"
