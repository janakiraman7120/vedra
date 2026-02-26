from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity
from utils.decorators import role_required
from extensions import db
from models.course import Course
from models.enrollment import Enrollment

student_bp = Blueprint("student", __name__)


# -------------------------
# Student Dashboard
# -------------------------
@student_bp.route("/dashboard", methods=["GET"])
@role_required("student")
def student_dashboard():
    return jsonify({
        "message": "Welcome Student Dashboard"
    })


# -------------------------
# Get ALL Courses
# -------------------------
@student_bp.route("/courses", methods=["GET"])
@role_required("student")
def get_courses():
    courses = Course.query.all()

    result = []
    for course in courses:
        result.append({
            "id": course.id,
            "title": course.title,
            "description": course.description
        })

    return jsonify(result)


# -------------------------
# Enroll in Course
# -------------------------
@student_bp.route("/enroll/<int:course_id>", methods=["POST"])
@role_required("student")
def enroll_course(course_id):

    user_id = int(get_jwt_identity())

    existing = Enrollment.query.filter_by(
        user_id=user_id,
        course_id=course_id
    ).first()

    if existing:
        return jsonify({"msg": "Already enrolled"}), 400

    enrollment = Enrollment(
        user_id=user_id,
        course_id=course_id,
        progress=0
    )

    db.session.add(enrollment)
    db.session.commit()

    return jsonify({"msg": "Enrolled successfully"}), 201


# -------------------------
# Get My Enrolled Course IDs
# -------------------------
@student_bp.route("/my-enrollments", methods=["GET"])
@role_required("student")
def my_enrollments():

    user_id = int(get_jwt_identity())

    enrollments = Enrollment.query.filter_by(user_id=user_id).all()

    enrolled_course_ids = [e.course_id for e in enrollments]

    return jsonify(enrolled_course_ids)


# -------------------------
# Get My Enrolled Courses (Full Data)
# -------------------------
@student_bp.route("/my-courses", methods=["GET"])
@role_required("student")
def my_courses():

    user_id = int(get_jwt_identity())

    enrollments = Enrollment.query.filter_by(user_id=user_id).all()

    result = []

    for enrollment in enrollments:
        course = Course.query.get(enrollment.course_id)

        if course:
            result.append({
                "id": course.id,
                "title": course.title,
                "description": course.description,
                "progress": enrollment.progress
            })

    return jsonify(result)


# -------------------------
# Update Progress
# -------------------------
@student_bp.route("/update-progress/<int:course_id>", methods=["PUT"])
@role_required("student")
def update_progress(course_id):

    user_id = int(get_jwt_identity())

    enrollment = Enrollment.query.filter_by(
        user_id=user_id,
        course_id=course_id
    ).first()

    if not enrollment:
        return jsonify({"msg": "Not enrolled"}), 404

    data = request.json
    progress = data.get("progress")

    if progress is None or progress < 0 or progress > 100:
        return jsonify({"msg": "Invalid progress value"}), 400

    enrollment.progress = progress
    db.session.commit()

    return jsonify({"msg": "Progress updated"})