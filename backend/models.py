from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Users(db.model):
    id=db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_approved = db.Column(db.Boolean,default=False)
    is_active = db.Column(db.Boolean,default=True)
    phone = db.Column(db.String(20))
    department = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utc)

class Courses(db.model):
    id=db.Column(db.Integer , primary_key=True)
    code = db.Column(db.String(80), unique=True, nullable=False)
    course_name = db.Column(db.String(80),unique=True,nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(10) , default="Active")

    examinations = db.relationship("Examination" , back_populates="course")

class Examination(db.model):
    id = db.Column(db.Integer , primary_key=True)
    course_id = db.Column(db.Integer,db.ForeignKey("Courses.id") , nullable=False)
    title = db.Column(db.String(120), nullable=False)
    exam_type = db.Column(db.String(50))
    description = db.Column(db.Text)
    duration_minutes = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Float, nullable=False)

    slot_creation_start = db.Column(db.DateTime)
    slot_creation_end = db.Column(db.DateTime)

    booking_start = db.Column(db.DateTime)
    booking_end = db.Column(db.DateTime)

    cancellation_deadline = db.Column(db.DateTime)

    status = db.Column(db.String(20), default="Upcoming")

    course = db.relationship("Courses",back_populates="examinations")

class Rubric(db.model):
    id = db.Column(db.Integer,primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey("Examination.id"))
    