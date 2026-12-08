
from datetime import datetime

from flask import current_app as app, render_template
from flask import request, session, redirect, url_for

from backend.models import (
    Courses, Examination, Rubric, Bookings, Slots,
    Evaluations, db, Users
)


@app.route("/student")
def student_dashboard():

    if session.get("role") != "student":
        return redirect(url_for("home"))

    student_id = session.get("user_id")
    now = datetime.now()

    
    open_exams_count = Examination.query.filter(
        Examination.booking_start <= now,
        Examination.booking_end >= now,
        Examination.status.in_(["Upcoming", "Ongoing"])
    ).count()

    
    my_bookings_count = Bookings.query.filter_by(
        student_id=student_id,
        status="Booked"
    ).count()

    
    completed_count = Bookings.query.join(Slots).join(Examination).filter(
        Bookings.student_id == student_id,
        Bookings.status == "Booked",
        Examination.status == "Completed"
    ).count()

    
    results_count = Bookings.query.join(Evaluations).filter(
        Bookings.student_id == student_id,
        Bookings.status == "Booked"
    ).count()

    next_booking = (
    Bookings.query
    .join(Slots)
    .filter(
        Bookings.student_id == student_id,
        Bookings.status == "Booked",
        Slots.start_time >= now
    )
    .order_by(Slots.start_time.asc())
    .first()
)

    return render_template(
        "student/dashboard.html",
        open_exams_count=open_exams_count,
        my_bookings_count=my_bookings_count,
        completed_count=completed_count,
        results_count=results_count,
        next_booking=next_booking
    )
