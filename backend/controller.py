
from flask import current_app as app, render_template,redirect,request,url_for,flash
from backend.models import db,Users


@app.route("/")
def home():
    return render_template("login.html")


@app.route("/register" , methods=["GET" ,"POST"])
def register():
    if request.method=="GET":
        return render_template("register.html")

    if request.method=="POST":
        username=request.form.get("username")
        full_name=request.form.get("ful_name")
        email=request.form.get("email")
        phone=request.form.get("phone")
        department=request.form.get("department")
        password=request.form.get("password")
        role=request.form.get("role")

        if not username or not full_name or not email or not password:
            return redirect(url_for("register"))

        if len(password) < 6:
            return redirect(url_for("register"))

        if role not in ["student", "examiner"]:
            return redirect(url_for("register"))

        existing_user = Users.query.filter_by(username=username).first()
        if existing_user:
            return redirect(url_for("register"))
        existing_mail = Users.query.filter_by(email=email).first()
        if existing_mail:
            return redirect(url_for("register"))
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

        return redirect(url_for("login"))

    return render_template("register.html")