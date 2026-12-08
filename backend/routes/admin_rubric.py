from datetime import datetime

from flask import current_app as app, render_template
from flask import request, session, redirect, url_for
from backend.models import Courses, Examination, Rubric, db, Users


@app.route("/admin/examinations/<int:exam_id>/rubrics", methods=["POST"])
def create_rubric(exam_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    exam = Examination.query.get(exam_id)

    if exam is None:
        return "Examination not found", 404

    criterion_name = request.form.get("criterion_name", "").strip()
    description = request.form.get("description", "").strip()
    max_marks = request.form.get("max_marks")
    weightage = request.form.get("weightage")

    if not criterion_name or not max_marks:
        return "Required fields are missing", 400

    try:
        max_marks = float(max_marks)
        weightage = float(weightage) if weightage else None

    except ValueError:
        return "Marks and weightage must be numeric", 400

    if max_marks <= 0:
        return "Maximum marks must be positive", 400

    if weightage is not None and weightage <= 0:
        return "Weightage must be positive", 400

    existing_rubrics = Rubric.query.filter_by(exam_id=exam_id).all()

    current_total = sum(rubric.max_marks for rubric in existing_rubrics)

    if current_total + max_marks > exam.max_marks:
        return "Rubric marks exceed examination maximum marks", 400

    new_rubric = Rubric(
        exam_id=exam_id,
        criterion_name=criterion_name,
        description=description,
        max_marks=max_marks,
        weightage=weightage
    )

    db.session.add(new_rubric)
    db.session.commit()

    return "Rubric created successfully", 201

@app.route("/admin/examinations/<int:exam_id>/rubrics", methods=["GET"])
def get_rubrics(exam_id):
    if session.get("role") != "admin":
        return "Access denied", 403

    exam = Examination.query.get(exam_id)

    if exam is None:
        return "Examination not found", 404

    rubrics = Rubric.query.filter_by(exam_id=exam_id).all()

    result = []

    for rubric in rubrics:
        result.append(
            f"ID: {rubric.id}, "
            f"Criterion: {rubric.criterion_name}, "
            f"Max Marks: {rubric.max_marks}, "
            f"Weightage: {rubric.weightage}, "
            f"Description: {rubric.description}"
        )

    return "\n".join(result) if result else "No rubrics found", 200

@app.route("/admin/rubrics/<int:rubric_id>", methods=["PUT"])
def update_rubric(rubric_id):
    if session.get("role") != "admin":
        return "Access denied", 403

    rubric = Rubric.query.get(rubric_id)

    if rubric is None:
        return "Rubric not found", 404

    criterion_name = request.form.get("criterion_name", "").strip()
    description = request.form.get("description", "").strip()
    max_marks = request.form.get("max_marks")
    weightage = request.form.get("weightage")

    if not criterion_name or not max_marks:
        return "Required fields are missing", 400

    try:
        max_marks = float(max_marks)
        weightage = float(weightage) if weightage else None
    except ValueError:
        return "Marks and weightage must be numeric", 400

    if max_marks <= 0:
        return "Maximum marks must be positive", 400

    if weightage is not None and weightage <= 0:
        return "Weightage must be positive", 400

    exam = Examination.query.get(rubric.exam_id)

    other_rubrics = Rubric.query.filter(
        Rubric.exam_id == rubric.exam_id,
        Rubric.id != rubric_id
    ).all()

    current_total = sum(r.max_marks for r in other_rubrics)

    if current_total + max_marks > exam.max_marks:
        return "Rubric marks exceed examination maximum marks", 400

    rubric.criterion_name = criterion_name
    rubric.description = description
    rubric.max_marks = max_marks
    rubric.weightage = weightage

    db.session.commit()

    return "Rubric updated successfully", 200

@app.route("/admin/rubrics/<int:rubric_id>", methods=["DELETE"])
def delete_rubric(rubric_id):
    if session.get("role") != "admin":
        return "Access denied", 403

    rubric = Rubric.query.get(rubric_id)

    if rubric is None:
        return "Rubric not found", 404

    if rubric.scores:
        return "Cannot delete a rubric that has been used for evaluation", 400

    db.session.delete(rubric)
    db.session.commit()

    return "Rubric deleted successfully", 200