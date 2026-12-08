from datetime import datetime

from flask import current_app as app, render_template
from flask import request, session, redirect, url_for
from backend.models import Courses, Examination, Rubric, db, Users


@app.route("/admin/examiners/pending", methods=["GET"])
def pending_examiners():
    if session.get("role") != "admin":
        return "Access denied", 403

    examiners = Users.query.filter_by(
        role="examiner",
        is_approved=False
    ).all()

    result = []

    for examiner in examiners:
        result.append(
            f"ID: {examiner.id}, "
            f"Name: {examiner.full_name}, "
            f"Email: {examiner.email}, "
            f"Department: {examiner.department}"
        )

    return "\n".join(result) if result else "No pending examiners", 200

@app.route("/admin/examiners/<int:examiner_id>/approve", methods=["POST"])
def approve_examiner(examiner_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    examiner = Users.query.get(examiner_id)

    if examiner is None or examiner.role != "examiner":
        return "Examiner not found", 404

    if examiner.is_approved:
        return "Examiner is already approved", 400

    examiner.is_approved = True
    examiner.is_active = True

    db.session.commit()

    return "Examiner approved successfully", 200


@app.route("/admin/examiners/<int:examiner_id>/status", methods=["PUT"])
def update_examiner_status(examiner_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    examiner = Users.query.get(examiner_id)

    if examiner is None or examiner.role != "examiner":
        return "Examiner not found", 404

    if not examiner.is_approved:
        return "Examiner is not approved yet", 400

    status = request.form.get("is_active")

    if status not in ["true", "false"]:
        return "is_active must be true or false", 400

    examiner.is_active = (status == "true")

    db.session.commit()

    return "Examiner status updated successfully", 200