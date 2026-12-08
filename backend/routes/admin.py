from datetime import datetime

from flask import current_app as app, render_template
from flask import request, session, redirect, url_for
from backend.models import Courses, Examination, Rubric, db, Users


@app.route("/admin")
def admin_dashboard():

    if session.get("role") != "admin":
        return redirect(url_for("home"))

    return render_template("admin/dashboard.html")


@app.route("/admin/course" ,methods=["POST"])
def create_course():
    if session.get("role")!="admin":
        return "Access Denied",403

    code = request.form.get("code", "").strip().upper()
    course_name = request.form.get("course_name", "").strip()
    description = request.form.get("description", "").strip()

    if not code or not course_name:
        return "Course code and name are required", 400

    
    existing_code = Courses.query.filter_by(code=code).first()

    if existing_code:
        return "Course code already exists", 409

    
    existing_name = Courses.query.filter_by(course_name=course_name).first()

    if existing_name:
        return "Course name already exists", 409

    
    new_course = Courses(
        code=code,
        course_name=course_name,
        description=description
    )

    
    db.session.add(new_course)
    db.session.commit()

    return "Course created successfully", 201

@app.route("/admin/courses", methods=["GET"])
def view_courses():

    if session.get("role") != "admin":
        return "Access denied", 403

    courses = Courses.query.all()

    result = ""

    for course in courses:
        result += f"{course.id} | {course.code} | {course.course_name} | {course.status}\n"

    return result if result else "No courses found"

@app.route("/admin/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    course = Courses.query.get(course_id)

    if course is None:
        return "Course not found", 404

    code = request.form.get("code", "").strip().upper()
    course_name = request.form.get("course_name", "").strip()
    description = request.form.get("description", "").strip()
    status = request.form.get("status", "").strip()

    if not code or not course_name:
        return "Course code and name are required", 400

    if status not in ["Active", "Inactive"]:
        return "Invalid course status", 400

    existing_code = Courses.query.filter_by(code=code).first()

    if existing_code and existing_code.id != course.id:
        return "Course code already exists", 409

    existing_name = Courses.query.filter_by(
        course_name=course_name
    ).first()

    if existing_name and existing_name.id != course.id:
        return "Course name already exists", 409

    course.code = code
    course.course_name = course_name
    course.description = description
    course.status = status

    db.session.commit()

    return "Course updated successfully", 200

@app.route("/admin/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    course = Courses.query.get(course_id)

    if course is None:
        return "Course not found", 404

    if course.examinations:
        return "Cannot delete course because examinations exist", 400

    db.session.delete(course)
    db.session.commit()

    return "Course deleted successfully", 200


@app.route("/admin/examinations", methods=["POST"])
def create_examination():

    if session.get("role") != "admin":
        return "Access denied", 403

    course_id = request.form.get("course_id")
    title = request.form.get("title", "").strip()
    exam_type = request.form.get("exam_type", "").strip()
    description = request.form.get("description", "").strip()

    duration = request.form.get("duration_minutes")
    max_marks = request.form.get("max_marks")

    slot_start = request.form.get("slot_creation_start")
    slot_end = request.form.get("slot_creation_end")

    booking_start = request.form.get("booking_start")
    booking_end = request.form.get("booking_end")
    cancellation_deadline = request.form.get("cancellation_deadline")

    if not course_id or not title or not duration or not max_marks:
        return "Required fields are missing", 400

    try:
        course_id = int(course_id)
        duration = int(duration)
        max_marks = float(max_marks)

        slot_start = datetime.fromisoformat(slot_start)
        slot_end = datetime.fromisoformat(slot_end)

        booking_start = datetime.fromisoformat(booking_start)
        booking_end = datetime.fromisoformat(booking_end)

        cancellation_deadline = datetime.fromisoformat(cancellation_deadline)

    except (ValueError, TypeError):
        return "Invalid input format", 400

    if duration <= 0 or max_marks <= 0:
        return "Duration and maximum marks must be positive", 400

    course = Courses.query.get(course_id)

    if course is None:
        return "Course not found", 404

    if course.status != "Active":
        return "Cannot create examination for an inactive course", 400

    if slot_start >= slot_end:
        return "Invalid slot creation timeline", 400

    if booking_start >= booking_end:
        return "Invalid booking timeline", 400

    if not (slot_start <= booking_start <= booking_end):
        return "Booking must fall within the slot creation timeline", 400

    if cancellation_deadline > booking_end:
        return "Cancellation deadline cannot be after booking closes", 400

    new_exam = Examination(
        course_id=course_id,
        title=title,
        exam_type=exam_type,
        description=description,
        duration_minutes=duration,
        max_marks=max_marks,
        slot_creation_start=slot_start,
        slot_creation_end=slot_end,
        booking_start=booking_start,
        booking_end=booking_end,
        cancellation_deadline=cancellation_deadline
    )

    db.session.add(new_exam)
    db.session.commit()

    return "Examination created successfully", 201

@app.route("/admin/examinations", methods=["GET"])
def view_examinations():

    if session.get("role") != "admin":
        return "Access denied", 403

    examinations = Examination.query.all()

    result = ""

    for exam in examinations:
        result += (
            f"ID: {exam.id} | "
            f"Title: {exam.title} | "
            f"Course: {exam.course.course_name} | "
            f"Type: {exam.exam_type} | "
            f"Status: {exam.status}\n"
        )

    return result if result else "No examinations found"

@app.route("/admin/examinations/<int:exam_id>", methods=["PUT"])
def update_examination(exam_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    exam = Examination.query.get(exam_id)

    if exam is None:
        return "Examination not found", 404

    title = request.form.get("title", "").strip()
    exam_type = request.form.get("exam_type", "").strip()
    description = request.form.get("description", "").strip()

    duration = request.form.get("duration_minutes")
    max_marks = request.form.get("max_marks")
    status = request.form.get("status", "").strip()

    if not title or not duration or not max_marks:
        return "Required fields are missing", 400

    try:
        duration = int(duration)
        max_marks = float(max_marks)

        slot_start = datetime.fromisoformat(
            request.form.get("slot_creation_start")
        )
        slot_end = datetime.fromisoformat(
            request.form.get("slot_creation_end")
        )
        booking_start = datetime.fromisoformat(
            request.form.get("booking_start")
        )
        booking_end = datetime.fromisoformat(
            request.form.get("booking_end")
        )
        cancellation_deadline = datetime.fromisoformat(
            request.form.get("cancellation_deadline")
        )

    except (ValueError, TypeError):
        return "Invalid input format", 400

    if duration <= 0 or max_marks <= 0:
        return "Duration and maximum marks must be positive", 400

    if status not in ["Upcoming", "Ongoing", "Completed", "Cancelled"]:
        return "Invalid examination status", 400

    if slot_start >= slot_end or booking_start >= booking_end:
        return "Invalid examination timeline", 400

    if not (slot_start <= booking_start <= booking_end):
        return "Booking must fall within the slot creation timeline", 400

    if cancellation_deadline > booking_end:
        return "Invalid cancellation deadline", 400

    exam.title = title
    exam.exam_type = exam_type
    exam.description = description
    exam.duration_minutes = duration
    exam.max_marks = max_marks
    exam.slot_creation_start = slot_start
    exam.slot_creation_end = slot_end
    exam.booking_start = booking_start
    exam.booking_end = booking_end
    exam.cancellation_deadline = cancellation_deadline
    exam.status = status

    db.session.commit()

    return "Examination updated successfully", 200

@app.route("/admin/examinations/<int:exam_id>", methods=["DELETE"])
def delete_examination(exam_id):

    if session.get("role") != "admin":
        return "Access denied", 403

    exam = Examination.query.get(exam_id)

    if exam is None:
        return "Examination not found", 404

    if exam.status != "Upcoming":
        return "Only upcoming examinations can be deleted", 400

    for slot in exam.slots:
        db.session.delete(slot)

    for rubric in exam.rubrics:
        db.session.delete(rubric)

    db.session.delete(exam)
    db.session.commit()

    return "Examination deleted successfully", 200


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