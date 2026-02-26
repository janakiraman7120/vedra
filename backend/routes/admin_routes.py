from flask import Blueprint, jsonify, request
from utils.decorators import role_required
from extensions import db
from models.course import Course
from models.enrollment import Enrollment
from models.user import User

admin_bp = Blueprint("admin", __name__)


# -------------------------
# Admin Dashboard
# -------------------------
@admin_bp.route("/dashboard", methods=["GET"])
@role_required("admin")
def admin_dashboard():
    return jsonify({
        "message": "Welcome Admin Dashboard"
    })


# -------------------------
# Create Course
# -------------------------
@admin_bp.route("/courses", methods=["POST"])
@role_required("admin")
def create_course():
    data = request.json

    if not data.get("title"):
        return jsonify({"msg": "Title is required"}), 400

    course = Course(
        title=data["title"],
        description=data.get("description")
    )

    db.session.add(course)
    db.session.commit()

    return jsonify({
        "msg": "Course created",
        "course_id": course.id
    }), 201


# -------------------------
# Get Students Enrolled in Course
# -------------------------
@admin_bp.route("/course/<int:course_id>/students", methods=["GET"])
@role_required("admin")
def get_enrolled_students(course_id):

    enrollments = Enrollment.query.filter_by(course_id=course_id).all()

    result = []

    for enrollment in enrollments:
        student = User.query.get(enrollment.user_id)  # ✅ FIXED HERE

        if student:
            result.append({
                "id": student.id,
                "email": student.email
            })

    return jsonify(result)

@admin_bp.route("/all-courses", methods=["GET"])
def get_all_courses():
    courses = Course.query.all()

    result = []
    for c in courses:
        result.append({
            "id": c.id,
            "title": c.title,
            "description": c.description
        })

    return jsonify(result)