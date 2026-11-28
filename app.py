from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine
from datetime import datetime, timezone
import sqlite3
from flask_cors import CORS
from functools import wraps
from sqlalchemy.exc import IntegrityError
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)

from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta
import os

# Flask application
app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///gradex.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# JWT configuration
app.config['JWT_SECRET_KEY'] = os.environ['JWT_SECRET_KEY']
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=8)
app.config['JWT_TOKEN_LOCATION'] = ['headers']

# Initialize database
db = SQLAlchemy(app)

# Initialize JWT
jwt = JWTManager(app)

# Configure CORS
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    }
)

@event.listens_for(Engine, "connect")
def enable_foreign_keys(connection, connection_record):
    if isinstance(connection, sqlite3.Connection):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

def current_time():
    return datetime.now(timezone.utc).replace(tzinfo=None)

# 1. User Model

class GradeXUser(db.Model):
    __tablename__ = 'gradex_user'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_blocked = db.Column(db.Boolean, nullable=False, default=False)

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('student', 'examiner', 'admin')",
            name='valid_user_role'
        ),
    )


# 2. Student Profile Model

class GradeXUserProfile(db.Model):
    __tablename__ = 'gradex_user_profile'

    id = db.Column(db.Integer, primary_key=True)
    address = db.Column(db.String(250), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    past_experience = db.Column(db.Text, default='')

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id', ondelete='CASCADE'),
        nullable=False,
        unique=True
    )

# 3. Examiner Profile Model

class GradeXStaffProfile(db.Model):
    __tablename__ = 'gradex_staff_profile'

    id = db.Column(db.Integer, primary_key=True)
    address = db.Column(db.String(250), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    past_experience = db.Column(db.Text, default='')
    department = db.Column(db.String(100), nullable=False)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id', ondelete='CASCADE'),
        nullable=False,
        unique=True
    )


# 4. Course Model

class GradeXCourse(db.Model):
    __tablename__ = 'gradex_course'

    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(50), nullable=False, unique=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_description = db.Column(db.Text, nullable=False)
    course_duration = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Active')

    __table_args__ = (
        db.CheckConstraint(
            'course_duration > 0',
            name='positive_course_duration'
        ),
    )

# 5. Examination Model

class GradeXExam(db.Model):
    __tablename__ = 'gradex_exam'

    id = db.Column(db.Integer, primary_key=True)
    exam_name = db.Column(db.String(100), nullable=False)
    exam_description = db.Column(db.Text, nullable=False)
    exam_type = db.Column(db.String(50), nullable=False, default='Viva')
    duration = db.Column(db.Integer, nullable=False, default=30)
    max_marks = db.Column(db.Integer, nullable=False, default=100)

    slot_create_start_date = db.Column(db.DateTime, nullable=False)
    slot_create_end_date = db.Column(db.DateTime, nullable=False)

    booking_start_time = db.Column(db.DateTime, nullable=False)
    booking_end_time = db.Column(db.DateTime, nullable=False)

    exam_start_date = db.Column(db.Date, nullable=False)
    exam_end_date = db.Column(db.Date, nullable=False)

    course_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_course.id', ondelete='CASCADE'),
        nullable=False
    )

    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id'),
        nullable=False
    )

    slot_open = db.Column(db.Boolean, nullable=False, default=False)
    booking_open = db.Column(db.Boolean, nullable=False, default=False)
    results_published = db.Column(db.Boolean, nullable=False, default=False)
    status = db.Column(db.String(30), nullable=False, default='Draft')

    __table_args__ = (
        db.CheckConstraint('duration > 0', name='positive_exam_duration'),
        db.CheckConstraint('max_marks > 0', name='positive_max_marks'),
        db.CheckConstraint(
            'exam_end_date >= exam_start_date',
            name='valid_exam_dates'
        ),
        db.CheckConstraint(
            'booking_end_time > booking_start_time',
            name='valid_booking_window'
        ),
        db.CheckConstraint(
            'slot_create_end_date > slot_create_start_date',
            name='valid_slot_window'
        ),
    )


# 6. Question Model

class GradeXQuestion(db.Model):
    __tablename__ = 'gradex_question'

    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, default='')
    marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Integer, nullable=False, default=0)

    exam_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_exam.id', ondelete='CASCADE'),
        nullable=False
    )

    __table_args__ = (
        db.CheckConstraint('marks > 0', name='positive_question_marks'),
        db.CheckConstraint(
            'weightage >= 0 AND weightage <= 100',
            name='valid_weightage'
        ),
    )


# 7. Slot Model

class GradeXSlot(db.Model):
    __tablename__ = 'gradex_slot'

    id = db.Column(db.Integer, primary_key=True)
    slot_date = db.Column(db.Date, nullable=False)
    slot_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    meeting_link = db.Column(db.String(500), default='')
    status = db.Column(db.String(20), nullable=False, default='Available')

    exam_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_exam.id', ondelete='CASCADE'),
        nullable=False
    )

    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id'),
        nullable=False
    )

    __table_args__ = (
        db.CheckConstraint('capacity > 0', name='positive_slot_capacity'),
        db.CheckConstraint('end_time > slot_time', name='valid_slot_time'),
        db.UniqueConstraint(
            'examiner_id', 'slot_date', 'slot_time',
            name='unique_examiner_slot'
        ),
    )


# 8. Booking Model

class GradeXBooking(db.Model):
    __tablename__ = 'gradex_booking'

    id = db.Column(db.Integer, primary_key=True)

    slot_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_slot.id', ondelete='CASCADE'),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id'),
        nullable=False
    )

    booking_date = db.Column(
        db.DateTime,
        nullable=False,
        default=current_time
    )

    status = db.Column(db.String(20), nullable=False, default='Booked')

    assigned_examiner_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id'),
        nullable=True
    )

    __table_args__ = (
        db.UniqueConstraint(
            'slot_id', 'user_id',
            name='unique_student_slot'
        ),
    )

    # 9. Mark Model

class GradeXMark(db.Model):
    __tablename__ = 'gradex_mark'

    id = db.Column(db.Integer, primary_key=True)

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_booking.id', ondelete='CASCADE'),
        nullable=False
    )

    question_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_question.id', ondelete='CASCADE'),
        nullable=False
    )

    marks = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint(
            'booking_id', 'question_id',
            name='unique_question_mark'
        ),
        db.CheckConstraint('marks >= 0', name='non_negative_marks'),
    )


# 10. Evaluation Model

class GradeXEvaluation(db.Model):
    __tablename__ = 'gradex_evaluation'

    id = db.Column(db.Integer, primary_key=True)

    booking_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_booking.id', ondelete='CASCADE'),
        nullable=False,
        unique=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id'),
        nullable=False
    )

    examiner_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id'),
        nullable=False
    )

    total_marks = db.Column(db.Integer, nullable=False, default=0)
    remarks = db.Column(db.Text, default='')

    evaluation_date = db.Column(
        db.DateTime,
        nullable=False,
        default=current_time
    )

    status = db.Column(db.String(30), nullable=False, default='Submitted')

    __table_args__ = (
        db.CheckConstraint(
            'total_marks >= 0',
            name='non_negative_total_marks'
        ),
    )


# 11. Export Job Model

class GradeXExportJob(db.Model):
    __tablename__ = 'gradex_export_job'

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id', ondelete='CASCADE'),
        nullable=False
    )

    status = db.Column(db.String(20), nullable=False, default='pending')
    file_name = db.Column(db.String(200), default='')
    message = db.Column(db.String(300), default='')

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=current_time
    )


# 12. Alert Model

class GradeXAlert(db.Model):
    __tablename__ = 'gradex_alert'

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('gradex_user.id', ondelete='CASCADE'),
        nullable=False
    )

    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=current_time
    )


# Login API
@app.post('/api/login')
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(message='Invalid request'), 400

    email = data.get('email')
    password = data.get('password')
    if not isinstance(email, str) or not isinstance(password, str) or not email.strip() or not password:
        return jsonify(message='Email and password are required'), 400

    user = GradeXUser.query.filter_by(email=email.strip()).first()
    if not user or not check_password_hash(user.password, password):
        return jsonify(message='Invalid email or password'), 401
    if user.is_blocked:
        return jsonify(message='Account is blocked'), 403

    token = create_access_token(identity=str(user.id))
    return jsonify(message='Login successful', token=token, role=user.role), 200

# Admin Dashboard API
@app.get('/api/admin/dashboard')
@jwt_required()
def admin_dashboard():
    try:
        user_id = int(get_jwt_identity())
    except (TypeError, ValueError):
        return jsonify(message='Invalid user identity'), 401

    user = db.session.get(GradeXUser, user_id)
    if not user or user.is_blocked or user.role != 'admin':
        return jsonify(message='Admin access required'), 403

    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    return jsonify(
        total_courses=GradeXCourse.query.count(),
        total_examinations=GradeXExam.query.count(),
        total_students=GradeXUser.query.filter_by(role='student').count(),
        total_examiners=GradeXUser.query.filter_by(role='examiner').count(),
        total_slots=GradeXSlot.query.count(),
        total_bookings=GradeXBooking.query.count(),
        upcoming_examinations=GradeXExam.query.filter(GradeXExam.exam_start_date > today, GradeXExam.status != 'Completed').count(),
        ongoing_examinations=GradeXExam.query.filter(
            GradeXExam.exam_start_date <= today,
            GradeXExam.exam_end_date >= today,
            GradeXExam.status != 'Completed'
        ).count(),
        completed_examinations=GradeXExam.query.filter_by(status='Completed').count(),
        pending_evaluations=GradeXBooking.query.filter_by(status='Completed').filter(
            ~GradeXBooking.id.in_(db.select(GradeXEvaluation.booking_id))
        ).count()
    ), 200


# ==================================================
# Admin Authorization
# ==================================================

def admin_required(function):

    @wraps(function)
    @jwt_required()
    def wrapper(*args, **kwargs):

        try:
            user_id = int(get_jwt_identity())
        except (TypeError, ValueError):
            return jsonify(message='Invalid user identity'), 401

        user = db.session.get(GradeXUser, user_id)

        if not user or user.is_blocked or user.role != 'admin':

            return jsonify(
                message='Admin access required'
            ), 403

        return function(*args, **kwargs)

    return wrapper


# ==================================================
# Course Helper Functions
# ==================================================

def course_to_dict(course):

    return {
        'id': course.id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'course_description': course.course_description,
        'course_duration': course.course_duration,
        'status': course.status
    }


def validate_course(data):

    if not isinstance(data, dict):
        return None, 'Invalid request'

    course_code = data.get('course_code', '')
    course_name = data.get('course_name', '')
    course_description = data.get('course_description', '')
    course_duration = data.get('course_duration')
    status = data.get('status', 'Active')

    # Validate text fields

    if not all(isinstance(value, str) for value in [
        course_code,
        course_name,
        course_description,
        status
    ]):
        return None, 'Invalid course details'

    course_code = course_code.strip().upper()
    course_name = course_name.strip()
    course_description = course_description.strip()

    if not course_code or not course_name or not course_description:

        return None, 'Please fill all required fields'

    if len(course_code) > 50:

        return None, 'Course code cannot exceed 50 characters'

    if len(course_name) > 100:

        return None, 'Course name cannot exceed 100 characters'

    # Validate duration

    if type(course_duration) is not int or course_duration < 1:

        return None, 'Enter a valid course duration'

    # Validate status

    if status not in ['Active', 'Inactive']:

        return None, 'Invalid course status'

    return {
        'course_code': course_code,
        'course_name': course_name,
        'course_description': course_description,
        'course_duration': course_duration,
        'status': status
    }, None


# ==================================================
# 1. View All Courses
# ==================================================

@app.get('/api/courses')
@admin_required
def get_courses():

    courses = GradeXCourse.query.order_by(
        GradeXCourse.id.desc()
    ).all()

    return jsonify([
        course_to_dict(course)
        for course in courses
    ]), 200


# ==================================================
# 2. Add Course
# ==================================================

@app.post('/api/courses')
@admin_required
def add_course():

    data = request.get_json(silent=True)

    course_data, error = validate_course(data)

    if error:

        return jsonify(message=error), 400

    # Check duplicate course code

    existing_course = GradeXCourse.query.filter(
        db.func.upper(GradeXCourse.course_code) ==
        course_data['course_code']
    ).first()

    if existing_course:

        return jsonify(
            message='Course code already exists'
        ), 409

    # Create course

    course = GradeXCourse(**course_data)

    db.session.add(course)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to save course'
        ), 409

    return jsonify(
        message='Course added successfully',
        course=course_to_dict(course)
    ), 201


# ==================================================
# 3. Edit Course
# ==================================================

@app.put('/api/courses/<int:course_id>')
@admin_required
def update_course(course_id):

    course = db.session.get(
        GradeXCourse,
        course_id
    )

    if not course:

        return jsonify(
            message='Course not found'
        ), 404

    data = request.get_json(silent=True)

    course_data, error = validate_course(data)

    if error:

        return jsonify(message=error), 400

    # Check duplicate course code

    existing_course = GradeXCourse.query.filter(
        db.func.upper(GradeXCourse.course_code) ==
        course_data['course_code'],
        GradeXCourse.id != course_id
    ).first()

    if existing_course:

        return jsonify(
            message='Course code already exists'
        ), 409

    # Update course details

    course.course_code = course_data['course_code']
    course.course_name = course_data['course_name']
    course.course_description = course_data['course_description']
    course.course_duration = course_data['course_duration']
    course.status = course_data['status']

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to update course'
        ), 409

    return jsonify(
        message='Course updated successfully',
        course=course_to_dict(course)
    ), 200


# ==================================================
# 4. Delete Course
# ==================================================

@app.delete('/api/courses/<int:course_id>')
@admin_required
def delete_course(course_id):

    course = db.session.get(
        GradeXCourse,
        course_id
    )

    if not course:

        return jsonify(
            message='Course not found'
        ), 404

    # Prevent deletion if examinations exist

    existing_exam = GradeXExam.query.filter_by(
        course_id=course_id
    ).first()

    if existing_exam:

        return jsonify(
            message='Cannot delete a course with associated examinations'
        ), 409

    # Delete course

    db.session.delete(course)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to delete course'
        ), 409

    return jsonify(
        message='Course deleted successfully'
    ), 200


# Database and Admin Initialization
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        old_user = GradeXUser.query.filter_by(email='admin@example.com').first()

        if not old_user:
            user = GradeXUser(
                name='admin',
                email='admin@example.com',
                password=generate_password_hash(os.environ['GRADEX_ADMIN_PASSWORD']),
                role='admin'
            )
            db.session.add(user)
            db.session.commit()
            print('Admin account created successfully!')
        elif old_user.role == 'admin' and str(old_user.password) == '1234':
            old_user.password = generate_password_hash(str(old_user.password))
            db.session.commit()
            print('Admin password updated successfully!')
        else:
            print('Admin account already exists!')

        print('GradeX database initialized successfully!')
        print('Total tables:', len(db.metadata.tables))

    app.run(debug=True)
