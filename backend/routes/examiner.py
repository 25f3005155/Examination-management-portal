from datetime import datetime

from flask import current_app as app, render_template
from flask import request, session, redirect, url_for
from backend.models import Courses, Examination, Rubric, db, Users



@app.route("/examiner")
def examiner_dashboard():

    if session.get("role") != "examiner":
        return redirect(url_for("home"))

    return render_template("examiner/dashboard.html")
