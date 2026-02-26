from extensions import db

class Enrollment(db.Model):
    __tablename__ = "enrollments"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),   # must match __tablename__
        nullable=False
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id"),  # must match __tablename__
        nullable=False
    )

    progress = db.Column(db.Integer, default=0)

    user = db.relationship("User", backref="enrollments")
    course = db.relationship("Course", backref="enrollments")