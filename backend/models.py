
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()

class Users(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    role = db.Column(db.String(20), nullable=False)

    is_approved = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)

    phone = db.Column(db.String(20))
    department = db.Column(db.String(100))

    created_at = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))

    created_slots = db.relationship("Slots",back_populates="examiner",foreign_keys="Slots.examiner_id")

    student_bookings = db.relationship("Bookings",back_populates="student",foreign_keys="Bookings.student_id")

    given_evaluations = db.relationship("Evaluations",back_populates="examiner",foreign_keys="Evaluations.examiner_id")


class Courses(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    code = db.Column(db.String(80), unique=True, nullable=False)
    course_name = db.Column(db.String(80), unique=True, nullable=False)

    description = db.Column(db.Text)
    status = db.Column(db.String(10), default="Active")

    examinations = db.relationship("Examination",back_populates="course")



class Examination(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    course_id = db.Column(db.Integer,db.ForeignKey("courses.id"),nullable=False)

    title = db.Column(db.String(120), nullable=False)
    exam_type = db.Column(db.String(50))
    description = db.Column(db.Text)

    duration_minutes = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Float, nullable=False)

    slot_creation_start = db.Column(db.DateTime(timezone=True))
    slot_creation_end = db.Column(db.DateTime(timezone=True))

    booking_start = db.Column(db.DateTime(timezone=True))
    booking_end = db.Column(db.DateTime(timezone=True))

    cancellation_deadline = db.Column(db.DateTime(timezone=True))

    status = db.Column(db.String(20), default="Upcoming")

    course = db.relationship("Courses",back_populates="examinations")

    slots = db.relationship("Slots",back_populates="examination")

    rubrics = db.relationship("Rubric",back_populates="examination")


class Rubric(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    exam_id = db.Column(db.Integer,db.ForeignKey("examination.id"),nullable=False)

    criterion_name = db.Column(db.String(100), nullable=False)
    max_marks = db.Column(db.Float, nullable=False)
    weightage = db.Column(db.Float)
    description = db.Column(db.Text)

    examination = db.relationship("Examination",back_populates="rubrics")

    scores = db.relationship("EvaluationScores",back_populates="rubric")


class Slots(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    exam_id = db.Column(db.Integer,db.ForeignKey("examination.id"),nullable=False)

    examiner_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)

    start_time = db.Column(db.DateTime(timezone=True),nullable=False)

    end_time = db.Column(db.DateTime(timezone=True),nullable=False)

    capacity = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), default="Open")

    examination = db.relationship("Examination",back_populates="slots")

    examiner = db.relationship("Users",back_populates="created_slots",foreign_keys=[examiner_id])

    bookings = db.relationship("Bookings",back_populates="slot")



class Bookings(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    slot_id = db.Column(db.Integer,db.ForeignKey("slots.id"),nullable=False)

    student_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)

    booked_at = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))

    status = db.Column(db.String(20), default="Booked")

    cancelled_at = db.Column(db.DateTime(timezone=True))

    slot = db.relationship("Slots",back_populates="bookings")

    student = db.relationship("Users",back_populates="student_bookings",foreign_keys=[student_id])

    evaluation = db.relationship("Evaluations",back_populates="booking",uselist=False)


class Evaluations(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    booking_id = db.Column(db.Integer,db.ForeignKey("bookings.id"),nullable=False,unique=True)

    examiner_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)

    total_marks = db.Column(db.Float, default=0)
    remarks = db.Column(db.Text)

    evaluated_at = db.Column(db.DateTime(timezone=True),default=lambda: datetime.now(timezone.utc))

    booking = db.relationship("Bookings",back_populates="evaluation")

    examiner = db.relationship("Users",back_populates="given_evaluations",foreign_keys=[examiner_id])

    scores = db.relationship("EvaluationScores",back_populates="evaluation",cascade="all, delete-orphan")



class EvaluationScores(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    evaluation_id = db.Column(db.Integer,db.ForeignKey("evaluations.id"),nullable=False)

    rubric_id = db.Column(db.Integer,db.ForeignKey("rubric.id"),nullable=False)

    marks_awarded = db.Column(db.Float, nullable=False)
    feedback = db.Column(db.Text)

    evaluation = db.relationship("Evaluations",back_populates="scores")

    rubric = db.relationship("Rubric",back_populates="scores")
