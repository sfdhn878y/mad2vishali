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

    user = GradeXUser.query.filter(db.func.lower(GradeXUser.email) ==email.strip().lower()).first()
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


# ==================================================
# Examiner Management Helper Functions
# ==================================================

def examiner_to_dict(user, profile):

    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'is_blocked': user.is_blocked,
        'phone': profile.phone if profile else '',
        'address': profile.address if profile else '',
        'department': profile.department if profile else '',
        'past_experience': profile.past_experience if profile else ''
    }


def validate_examiner(data, creating=False):

    if not isinstance(data, dict):
        return None, 'Invalid request'

    fields = [
        'name',
        'email',
        'phone',
        'address',
        'department',
        'past_experience'
    ]

    details = {}

    for field in fields:

        value = data.get(field, '')

        if not isinstance(value, str):
            return None, 'Invalid examiner details'

        details[field] = value.strip()

    details['email'] = details['email'].lower()

    required_fields = [
        'name',
        'email',
        'phone',
        'address',
        'department'
    ]

    for field in required_fields:

        if not details[field]:
            return None, 'Please fill all required fields'

    if len(details['name']) > 50:
        return None, 'Name cannot exceed 50 characters'

    if len(details['email']) > 100:
        return None, 'Email cannot exceed 100 characters'

    if '@' not in details['email']:
        return None, 'Enter a valid email address'

    if len(details['phone']) != 10 or not details['phone'].isdigit():
        return None, 'Enter a valid 10-digit phone number'

    if len(details['address']) > 250:
        return None, 'Address cannot exceed 250 characters'

    if len(details['department']) > 100:
        return None, 'Department cannot exceed 100 characters'

    password = data.get('password', '')

    if not isinstance(password, str):
        return None, 'Invalid password'

    if creating and not password.strip():
        return None, 'Password is required'

    if password and not password.strip():
        return None, 'Password cannot contain only spaces'

    if len(password) > 128:
        return None, 'Password cannot exceed 128 characters'

    details['password'] = password

    return details, None


# ==================================================
# 1. View All Examiners
# ==================================================

@app.get('/api/examiners')
@admin_required
def get_examiners():

    examiners = db.session.query(
        GradeXUser,
        GradeXStaffProfile
    ).outerjoin(
        GradeXStaffProfile,
        GradeXStaffProfile.user_id == GradeXUser.id
    ).filter(
        GradeXUser.role == 'examiner'
    ).order_by(
        GradeXUser.id.desc()
    ).all()

    return jsonify([
        examiner_to_dict(user, profile)
        for user, profile in examiners
    ]), 200


# ==================================================
# 2. Add Examiner
# ==================================================

@app.post('/api/examiners')
@admin_required
def add_examiner():

    data = request.get_json(silent=True)

    details, error = validate_examiner(
        data,
        creating=True
    )

    if error:
        return jsonify(message=error), 400

    existing_user = GradeXUser.query.filter(
        db.func.lower(GradeXUser.email) ==
        details['email']
    ).first()

    if existing_user:

        return jsonify(
            message='Email already registered'
        ), 409

    try:

        # Create examiner login account

        user = GradeXUser(
            name=details['name'],
            email=details['email'],
            password=generate_password_hash(
                details['password']
            ),
            role='examiner',
            is_blocked=False
        )

        db.session.add(user)

        db.session.flush()

        # Create examiner staff profile

        profile = GradeXStaffProfile(
            user_id=user.id,
            phone=details['phone'],
            address=details['address'],
            department=details['department'],
            past_experience=details['past_experience']
        )

        db.session.add(profile)

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to create examiner account'
        ), 409

    return jsonify(
        message='Examiner created successfully',
        examiner=examiner_to_dict(user, profile)
    ), 201


# ==================================================
# 3. Edit Examiner
# ==================================================

@app.put('/api/examiners/<int:examiner_id>')
@admin_required
def update_examiner(examiner_id):

    user = GradeXUser.query.filter_by(
        id=examiner_id,
        role='examiner'
    ).first()

    if not user:

        return jsonify(
            message='Examiner not found'
        ), 404

    data = request.get_json(silent=True)

    details, error = validate_examiner(data)

    if error:
        return jsonify(message=error), 400

    existing_user = GradeXUser.query.filter(
        db.func.lower(GradeXUser.email) ==
        details['email'],
        GradeXUser.id != examiner_id
    ).first()

    if existing_user:

        return jsonify(
            message='Email already registered'
        ), 409

    profile = GradeXStaffProfile.query.filter_by(
        user_id=examiner_id
    ).first()

    try:

        user.name = details['name']
        user.email = details['email']

        # Update password only if a new password is provided

        if details['password']:

            user.password = generate_password_hash(
                details['password']
            )

        if not profile:

            profile = GradeXStaffProfile(
                user_id=examiner_id
            )

            db.session.add(profile)

        profile.phone = details['phone']
        profile.address = details['address']
        profile.department = details['department']
        profile.past_experience = details['past_experience']

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to update examiner'
        ), 409

    return jsonify(
        message='Examiner updated successfully',
        examiner=examiner_to_dict(user, profile)
    ), 200


# ==================================================
# 4. Block or Unblock Examiner
# ==================================================

@app.patch('/api/examiners/<int:examiner_id>/status')
@admin_required
def update_examiner_status(examiner_id):

    user = GradeXUser.query.filter_by(
        id=examiner_id,
        role='examiner'
    ).first()

    if not user:

        return jsonify(
            message='Examiner not found'
        ), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):

        return jsonify(
            message='Invalid request'
        ), 400

    is_blocked = data.get('is_blocked')

    if type(is_blocked) is not bool:

        return jsonify(
            message='Invalid examiner status'
        ), 400

    user.is_blocked = is_blocked

    db.session.commit()

    if user.is_blocked:

        message = 'Examiner blocked successfully'

    else:

        message = 'Examiner unblocked successfully'

    return jsonify(
        message=message,
        is_blocked=user.is_blocked
    ), 200


# ==================================================
# 5. Delete Examiner
# ==================================================

@app.delete('/api/examiners/<int:examiner_id>')
@admin_required
def delete_examiner(examiner_id):

    user = GradeXUser.query.filter_by(
        id=examiner_id,
        role='examiner'
    ).first()

    if not user:

        return jsonify(
            message='Examiner not found'
        ), 404

    # Check associated examination records

    existing_exam = GradeXExam.query.filter_by(
        examiner_id=examiner_id
    ).first()

    existing_slot = GradeXSlot.query.filter_by(
        examiner_id=examiner_id
    ).first()

    existing_booking = GradeXBooking.query.filter_by(
        assigned_examiner_id=examiner_id
    ).first()

    existing_evaluation = GradeXEvaluation.query.filter_by(
        examiner_id=examiner_id
    ).first()

    if (
        existing_exam or
        existing_slot or
        existing_booking or
        existing_evaluation
    ):

        return jsonify(
            message='Cannot delete examiner with associated records. Block the examiner instead.'
        ), 409

    try:

        db.session.delete(user)

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to delete examiner'
        ), 409

    return jsonify(
        message='Examiner deleted successfully'
    ), 200


# ==================================================
# Examination Management Helper Functions
# ==================================================

def exam_to_dict(exam):

    course = db.session.get(
        GradeXCourse,
        exam.course_id
    )

    examiner = db.session.get(
        GradeXUser,
        exam.examiner_id
    )

    return {
        'id': exam.id,
        'exam_name': exam.exam_name,
        'exam_description': exam.exam_description,
        'exam_type': exam.exam_type,
        'duration': exam.duration,
        'max_marks': exam.max_marks,

        'course_id': exam.course_id,
        'course_name': course.course_name if course else '',

        'examiner_id': exam.examiner_id,
        'examiner_name': examiner.name if examiner else '',

        'slot_create_start_date':
            exam.slot_create_start_date.isoformat(),

        'slot_create_end_date':
            exam.slot_create_end_date.isoformat(),

        'booking_start_time':
            exam.booking_start_time.isoformat(),

        'booking_end_time':
            exam.booking_end_time.isoformat(),

        'exam_start_date':
            exam.exam_start_date.isoformat(),

        'exam_end_date':
            exam.exam_end_date.isoformat(),

        'slot_open': exam.slot_open,
        'booking_open': exam.booking_open,
        'results_published': exam.results_published,
        'status': exam.status
    }


# ==================================================
# Examination Validation
# ==================================================

def validate_examination(data):

    if not isinstance(data, dict):

        return None, 'Invalid request'

    # Validate text fields

    exam_name = data.get('exam_name', '')
    exam_description = data.get('exam_description', '')
    exam_type = data.get('exam_type', 'Viva')

    if not all(isinstance(value, str) for value in [
        exam_name,
        exam_description,
        exam_type
    ]):

        return None, 'Invalid examination details'

    exam_name = exam_name.strip()
    exam_description = exam_description.strip()
    exam_type = exam_type.strip()

    if not exam_name or not exam_description or not exam_type:

        return None, 'Please fill all required fields'

    if len(exam_name) > 100:

        return None, 'Exam name cannot exceed 100 characters'

    if len(exam_type) > 50:

        return None, 'Invalid examination type'

    # Validate numerical fields

    duration = data.get('duration')
    max_marks = data.get('max_marks')
    course_id = data.get('course_id')
    examiner_id = data.get('examiner_id')

    if type(duration) is not int or duration <= 0:

        return None, 'Enter a valid examination duration'

    if type(max_marks) is not int or max_marks <= 0:

        return None, 'Enter valid maximum marks'

    if type(course_id) is not int or course_id <= 0:

        return None, 'Please select a course'

    if type(examiner_id) is not int or examiner_id <= 0:

        return None, 'Please select an examiner'

    # Validate selected course

    course = db.session.get(
        GradeXCourse,
        course_id
    )

    if not course:

        return None, 'Course not found'

    if course.status != 'Active':

        return None, 'Please select an active course'

    # Validate selected examiner

    examiner = GradeXUser.query.filter_by(
        id=examiner_id,
        role='examiner',
        is_blocked=False
    ).first()

    if not examiner:

        return None, 'Please select an active examiner'

    # Convert date and time values

    try:

        slot_create_start_date = datetime.fromisoformat(
            data['slot_create_start_date']
        )

        slot_create_end_date = datetime.fromisoformat(
            data['slot_create_end_date']
        )

        booking_start_time = datetime.fromisoformat(
            data['booking_start_time']
        )

        booking_end_time = datetime.fromisoformat(
            data['booking_end_time']
        )

        exam_start_date = datetime.strptime(
            data['exam_start_date'],
            '%Y-%m-%d'
        ).date()

        exam_end_date = datetime.strptime(
            data['exam_end_date'],
            '%Y-%m-%d'
        ).date()

    except (KeyError, ValueError, TypeError):

        return None, 'Enter valid examination dates and times'

    # Use local date and time values consistently

    date_times = [
        slot_create_start_date,
        slot_create_end_date,
        booking_start_time,
        booking_end_time
    ]

    if any(value.tzinfo is not None for value in date_times):

        return None, 'Please enter local dates and times'

    # Validate examination dates

    if exam_start_date > exam_end_date:

        return None, 'Exam end date cannot precede start date'

    # Validate slot creation window

    if slot_create_start_date >= slot_create_end_date:

        return None, 'Invalid slot creation window'

    # Validate booking window

    if booking_start_time >= booking_end_time:

        return None, 'Invalid booking window'

    # Slot creation must finish before booking begins

    if slot_create_end_date > booking_start_time:

        return None, 'Booking must begin after slot creation ends'

    # Booking must finish before examination begins

    exam_start_datetime = datetime.combine(
        exam_start_date,
        datetime.min.time()
    )

    if booking_end_time > exam_start_datetime:

        return None, 'Booking must close before the examination begins'

    return {

        'exam_name': exam_name,
        'exam_description': exam_description,
        'exam_type': exam_type,
        'duration': duration,
        'max_marks': max_marks,

        'course_id': course_id,
        'examiner_id': examiner_id,

        'slot_create_start_date': slot_create_start_date,
        'slot_create_end_date': slot_create_end_date,

        'booking_start_time': booking_start_time,
        'booking_end_time': booking_end_time,

        'exam_start_date': exam_start_date,
        'exam_end_date': exam_end_date

    }, None


# ==================================================
# 1. View All Examinations
# ==================================================

@app.get('/api/examinations')
@admin_required
def get_examinations():

    examinations = GradeXExam.query.order_by(
        GradeXExam.id.desc()
    ).all()

    return jsonify([
        exam_to_dict(exam)
        for exam in examinations
    ]), 200


# ==================================================
# 2. Create Examination
# ==================================================

@app.post('/api/examinations')
@admin_required
def add_examination():

    data = request.get_json(silent=True)

    exam_data, error = validate_examination(data)

    if error:

        return jsonify(message=error), 400

    # Create examination with default permissions

    exam = GradeXExam(

        **exam_data,

        slot_open=False,
        booking_open=False,
        results_published=False,
        status='Draft'

    )

    db.session.add(exam)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to create examination'
        ), 409

    return jsonify(

        message='Examination created successfully',

        examination=exam_to_dict(exam)

    ), 201


# ==================================================
# 3. Update Examination
# ==================================================

@app.put('/api/examinations/<int:exam_id>')
@admin_required
def update_examination(exam_id):

    exam = db.session.get(
        GradeXExam,
        exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    if exam.results_published:

        return jsonify(
            message='Cannot edit examination after results are published'
        ), 409

    if exam.slot_open or exam.booking_open:

        return jsonify(
            message='Close slot creation and booking before editing'
        ), 409

    # Prevent changes after slots have been created

    existing_slot = GradeXSlot.query.filter_by(
        exam_id=exam_id
    ).first()

    if existing_slot:

        return jsonify(
            message='Cannot edit examination details after slots are created'
        ), 409

    data = request.get_json(silent=True)

    exam_data, error = validate_examination(data)

    if error:

        return jsonify(message=error), 400

    # Protect existing rubric marks

    existing_question = GradeXQuestion.query.filter_by(
        exam_id=exam_id
    ).first()

    if existing_question and exam.max_marks != exam_data['max_marks']:

        return jsonify(
            message='Cannot change maximum marks while rubric questions exist'
        ), 409

    # Update examination details

    for field, value in exam_data.items():

        setattr(exam, field, value)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to update examination'
        ), 409

    return jsonify(

        message='Examination updated successfully',

        examination=exam_to_dict(exam)

    ), 200


# ==================================================
# 4. Manage Examination Controls
# ==================================================

@app.patch('/api/examinations/<int:exam_id>/controls')
@admin_required
def update_examination_controls(exam_id):

    exam = db.session.get(
        GradeXExam,
        exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    if exam.results_published:

        return jsonify(
            message='Examination results are already published'
        ), 409

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:

        return jsonify(
            message='Invalid request'
        ), 400

    allowed_fields = [
        'slot_open',
        'booking_open'
    ]

    for field, value in data.items():

        if field not in allowed_fields:

            return jsonify(
                message='Invalid examination control'
            ), 400

        if type(value) is not bool:

            return jsonify(
                message='Control values must be true or false'
            ), 400

    slot_open = data.get(
        'slot_open',
        exam.slot_open
    )

    booking_open = data.get(
        'booking_open',
        exam.booking_open
    )

    # Local examination scheduling time

    now = datetime.now(
        timezone(timedelta(hours=5, minutes=30))
    ).replace(tzinfo=None)

    # Both operations cannot be open simultaneously

    if slot_open and booking_open:

        return jsonify(
            message='Close slot creation before opening booking'
        ), 409

    # Validate slot creation period

    if slot_open and not exam.slot_open:

        if not (
            exam.slot_create_start_date <= now
            < exam.slot_create_end_date
        ):

            return jsonify(
                message='Slot creation window is not currently active'
            ), 409

        course = db.session.get(
            GradeXCourse,
            exam.course_id
        )

        examiner = db.session.get(
            GradeXUser,
            exam.examiner_id
        )

        if not course or course.status != 'Active':

            return jsonify(
                message='Examination course is inactive'
            ), 409

        if not examiner or examiner.is_blocked:

            return jsonify(
                message='Assigned examiner is unavailable'
            ), 409

    # Validate booking period

    if booking_open and not exam.booking_open:
        total_marks, total_weightage = get_rubric_totals(exam.id)

        if total_marks != exam.max_marks:

            return jsonify(
                message='Complete rubric marks before opening booking'
            ), 409

        if total_weightage != 100:

            return jsonify(
                message='Rubric weightage must total 100% before opening booking'
            ), 409

        if not (
            exam.booking_start_time <= now
            < exam.booking_end_time
        ):

            return jsonify(
                message='Booking window is not currently active'
            ), 409

        course = db.session.get(
            GradeXCourse,
            exam.course_id
        )

        examiner = db.session.get(
            GradeXUser,
            exam.examiner_id
        )

        if not course or course.status != 'Active':

            return jsonify(
                message='Examination course is inactive'
            ), 409

        if not examiner or examiner.is_blocked:

            return jsonify(
                message='Assigned examiner is unavailable'
            ), 409

        available_slot = GradeXSlot.query.filter_by(
            exam_id=exam_id,
            status='Available'
        ).first()

        if not available_slot:

            return jsonify(
                message='Create available slots before opening booking'
            ), 409

    # Update permissions

    exam.slot_open = slot_open
    exam.booking_open = booking_open

    if slot_open or booking_open:

        exam.status = 'Active'

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to update examination controls'
        ), 409

    return jsonify(

        message='Examination controls updated successfully',

        examination=exam_to_dict(exam)

    ), 200


# ==================================================
# 5. Delete Examination
# ==================================================

@app.delete('/api/examinations/<int:exam_id>')
@admin_required
def delete_examination(exam_id):

    exam = db.session.get(
        GradeXExam,
        exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    if exam.results_published:

        return jsonify(
            message='Cannot delete examination with published results'
        ), 409

    if exam.slot_open or exam.booking_open:

        return jsonify(
            message='Close examination controls before deleting'
        ), 409

    existing_slot = GradeXSlot.query.filter_by(
        exam_id=exam_id
    ).first()

    existing_question = GradeXQuestion.query.filter_by(
        exam_id=exam_id
    ).first()

    if existing_slot or existing_question:

        return jsonify(
            message='Cannot delete examination with associated slots or rubric questions'
        ), 409

    try:

        db.session.delete(exam)

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to delete examination'
        ), 409

    return jsonify(
        message='Examination deleted successfully'
    ), 200


# ==================================================
# Rubric Management Helper Functions
# ==================================================

def rubric_to_dict(question):

    return {
        'id': question.id,
        'question': question.question,
        'description': question.description,
        'marks': question.marks,
        'weightage': question.weightage,
        'exam_id': question.exam_id
    }


# ==================================================
# Validate Rubric Details
# ==================================================

def validate_rubric(data):

    if not isinstance(data, dict):

        return None, 'Invalid request'

    question = data.get('question', '')
    description = data.get('description', '')
    marks = data.get('marks')
    weightage = data.get('weightage', 0)

    # Validate question and description

    if not isinstance(question, str):

        return None, 'Invalid question'

    if not isinstance(description, str):

        return None, 'Invalid description'

    question = question.strip()
    description = description.strip()

    if not question:

        return None, 'Question is required'

    # Validate maximum marks

    if type(marks) is not int or marks <= 0:

        return None, 'Marks must be a positive integer'

    # Validate weightage

    if type(weightage) is not int:

        return None, 'Weightage must be an integer'

    if weightage < 0 or weightage > 100:

        return None, 'Weightage must be between 0 and 100'

    return {

        'question': question,
        'description': description,
        'marks': marks,
        'weightage': weightage

    }, None


# ==================================================
# Calculate Total Rubric Marks and Weightage
# ==================================================

def get_rubric_totals(exam_id, exclude_id=None):

    query = GradeXQuestion.query.filter_by(
        exam_id=exam_id
    )

    # Exclude current question during editing

    if exclude_id is not None:

        query = query.filter(
            GradeXQuestion.id != exclude_id
        )

    questions = query.all()

    total_marks = sum(
        question.marks
        for question in questions
    )

    total_weightage = sum(
        question.weightage
        for question in questions
    )

    return total_marks, total_weightage


# ==================================================
# Check Whether Rubric Can Be Modified
# ==================================================

def check_rubric_modification(exam):

    if exam.results_published:

        return 'Cannot modify rubric after results are published'

    if exam.status == 'Completed':

        return 'Cannot modify rubric of a completed examination'

    if exam.booking_open:

        return 'Close student booking before modifying the rubric'

    # Check existing bookings

    existing_booking = GradeXBooking.query.join(

        GradeXSlot,

        GradeXBooking.slot_id == GradeXSlot.id

    ).filter(

        GradeXSlot.exam_id == exam.id

    ).first()

    if existing_booking:

        return 'Cannot modify rubric after student bookings exist'

    # Protect previously awarded marks

    existing_mark = GradeXMark.query.join(

        GradeXQuestion,

        GradeXMark.question_id == GradeXQuestion.id

    ).filter(

        GradeXQuestion.exam_id == exam.id

    ).first()

    if existing_mark:

        return 'Cannot modify rubric after evaluation has started'

    return None


# ==================================================
# 1. View Examination Rubric
# ==================================================

@app.get('/api/examinations/<int:exam_id>/rubrics')
@admin_required
def get_rubrics(exam_id):

    exam = db.session.get(
        GradeXExam,
        exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    questions = GradeXQuestion.query.filter_by(

        exam_id=exam_id

    ).order_by(

        GradeXQuestion.id.asc()

    ).all()

    total_marks = sum(
        question.marks
        for question in questions
    )

    total_weightage = sum(
        question.weightage
        for question in questions
    )

    modification_error = check_rubric_modification(exam)

    return jsonify({

        'exam_id': exam.id,

        'exam_name': exam.exam_name,

        'max_marks': exam.max_marks,

        'total_questions': len(questions),

        'total_marks': total_marks,

        'remaining_marks':
            exam.max_marks - total_marks,

        'total_weightage': total_weightage,

        'remaining_weightage':
            100 - total_weightage,

        'rubric_complete': (
            total_marks == exam.max_marks
            and total_weightage == 100
        ),

        'can_modify': modification_error is None,

        'modification_message': modification_error,

        'questions': [
            rubric_to_dict(question)
            for question in questions
        ]

    }), 200


# ==================================================
# 2. Add Rubric Question
# ==================================================

@app.post('/api/examinations/<int:exam_id>/rubrics')
@admin_required
def add_rubric(exam_id):

    exam = db.session.get(
        GradeXExam,
        exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    modification_error = check_rubric_modification(exam)

    if modification_error:

        return jsonify(
            message=modification_error
        ), 409

    data = request.get_json(silent=True)

    rubric_data, error = validate_rubric(data)

    if error:

        return jsonify(message=error), 400

    # Check duplicate question

    existing_question = GradeXQuestion.query.filter(

        GradeXQuestion.exam_id == exam_id,

        db.func.lower(GradeXQuestion.question) ==
        rubric_data['question'].lower()

    ).first()

    if existing_question:

        return jsonify(
            message='Question already exists in this examination'
        ), 409

    # Calculate current totals

    total_marks, total_weightage = get_rubric_totals(
        exam_id
    )

    # Prevent exceeding maximum marks

    if total_marks + rubric_data['marks'] > exam.max_marks:

        return jsonify(

            message='Total rubric marks cannot exceed examination maximum marks',

            remaining_marks=exam.max_marks - total_marks

        ), 400

    # Prevent exceeding 100% weightage

    if total_weightage + rubric_data['weightage'] > 100:

        return jsonify(

            message='Total rubric weightage cannot exceed 100%',

            remaining_weightage=100 - total_weightage

        ), 400

    # Create question

    question = GradeXQuestion(

        **rubric_data,

        exam_id=exam_id

    )

    db.session.add(question)

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to add rubric question'
        ), 409

    return jsonify(

        message='Rubric question added successfully',

        question=rubric_to_dict(question)

    ), 201


# ==================================================
# 3. Update Rubric Question
# ==================================================

@app.put('/api/rubrics/<int:question_id>')
@admin_required
def update_rubric(question_id):

    question = db.session.get(
        GradeXQuestion,
        question_id
    )

    if not question:

        return jsonify(
            message='Rubric question not found'
        ), 404

    exam = db.session.get(
        GradeXExam,
        question.exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    modification_error = check_rubric_modification(exam)

    if modification_error:

        return jsonify(
            message=modification_error
        ), 409

    data = request.get_json(silent=True)

    rubric_data, error = validate_rubric(data)

    if error:

        return jsonify(message=error), 400

    # Check duplicate question

    existing_question = GradeXQuestion.query.filter(

        GradeXQuestion.exam_id == exam.id,

        GradeXQuestion.id != question_id,

        db.func.lower(GradeXQuestion.question) ==
        rubric_data['question'].lower()

    ).first()

    if existing_question:

        return jsonify(
            message='Question already exists in this examination'
        ), 409

    # Calculate totals excluding current question

    total_marks, total_weightage = get_rubric_totals(

        exam.id,

        exclude_id=question_id

    )

    if total_marks + rubric_data['marks'] > exam.max_marks:

        return jsonify(

            message='Total rubric marks cannot exceed examination maximum marks',

            remaining_marks=exam.max_marks - total_marks

        ), 400

    if total_weightage + rubric_data['weightage'] > 100:

        return jsonify(

            message='Total rubric weightage cannot exceed 100%',

            remaining_weightage=100 - total_weightage

        ), 400

    # Update question details

    question.question = rubric_data['question']

    question.description = rubric_data['description']

    question.marks = rubric_data['marks']

    question.weightage = rubric_data['weightage']

    try:

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to update rubric question'
        ), 409

    return jsonify(

        message='Rubric question updated successfully',

        question=rubric_to_dict(question)

    ), 200


# ==================================================
# 4. Delete Rubric Question
# ==================================================

@app.delete('/api/rubrics/<int:question_id>')
@admin_required
def delete_rubric(question_id):

    question = db.session.get(
        GradeXQuestion,
        question_id
    )

    if not question:

        return jsonify(
            message='Rubric question not found'
        ), 404

    exam = db.session.get(
        GradeXExam,
        question.exam_id
    )

    if not exam:

        return jsonify(
            message='Examination not found'
        ), 404

    modification_error = check_rubric_modification(exam)

    if modification_error:

        return jsonify(
            message=modification_error
        ), 409

    try:

        db.session.delete(question)

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to delete rubric question'
        ), 409

    return jsonify(
        message='Rubric question deleted successfully'
    ), 200


# ==================================================
# Student Registration API
# ==================================================

@app.post('/api/register')
def register():

    data = request.get_json(silent=True)

    # Validate request

    if not isinstance(data, dict):

        return jsonify(
            message='Invalid request'
        ), 400

    # Retrieve registration details

    name = data.get('name', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    address = data.get('address', '')
    password = data.get('password', '')

    # Validate data types

    if not all(isinstance(value, str) for value in [
        name,
        email,
        phone,
        address,
        password
    ]):

        return jsonify(
            message='Invalid registration details'
        ), 400

    # Remove unnecessary spaces

    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()
    address = address.strip()

    # Validate required fields

    if not name or not email or not phone or not address or not password.strip():

        return jsonify(
            message='Please fill all required fields'
        ), 400

    # Validate name

    if len(name) > 50:

        return jsonify(
            message='Name cannot exceed 50 characters'
        ), 400

    # Validate email

    email_parts = email.split('@')

    if (
        len(email) > 100
        or len(email_parts) != 2
        or not email_parts[0]
        or not email_parts[1]
        or '.' not in email_parts[1]
        or any(character.isspace() for character in email)
    ):

        return jsonify(
            message='Enter a valid email address'
        ), 400

    # Validate phone number

    if (
        len(phone) != 10
        or not phone.isascii()
        or not phone.isdigit()
    ):

        return jsonify(
            message='Enter a valid 10-digit phone number'
        ), 400

    # Validate address

    if len(address) > 250:

        return jsonify(
            message='Address cannot exceed 250 characters'
        ), 400

    # Validate password length

    if len(password) > 128:

        return jsonify(
            message='Password cannot exceed 128 characters'
        ), 400

    # Check duplicate email across all roles

    existing_user = GradeXUser.query.filter(

        db.func.lower(GradeXUser.email) == email

    ).first()

    if existing_user:

        return jsonify(
            message='Email already registered'
        ), 409

    try:

        # Create student account

        user = GradeXUser(

            name=name,

            email=email,

            password=generate_password_hash(password),

            role='student',

            is_blocked=False

        )

        db.session.add(user)

        # Generate user ID before creating profile

        db.session.flush()

        # Create student profile

        profile = GradeXUserProfile(

            user_id=user.id,

            phone=phone,

            address=address,

            past_experience=''

        )

        db.session.add(profile)

        # Save both records permanently

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return jsonify(
            message='Unable to register student. Email may already exist.'
        ), 409

    return jsonify(

        message='Registration successful'

    ), 201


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
