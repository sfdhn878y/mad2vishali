from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event, text
from sqlalchemy.engine import Engine
from datetime import datetime, timezone, timedelta,date, time
import sqlite3
from flask_cors import CORS
from functools import wraps
from sqlalchemy.exc import IntegrityError, OperationalError
from flask_jwt_extended import (JWTManager,create_access_token,jwt_required,get_jwt_identity,get_jwt)
from werkzeug.security import generate_password_hash, check_password_hash
import os
import hmac
from urllib.parse import urlparse
from cache_config import (generate_cache_key, get_cached_data, set_cached_data, invalidate_cache, COURSE_CACHE_TTL, EXAM_CACHE_TTL, SLOT_CACHE_TTL, RUBRIC_CACHE_TTL)
from celery_config import celery_app
from flask import send_from_directory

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


# Track database modifications
@event.listens_for(db.session, 'before_flush')
def track_cache_changes(session, flush_context, instances):

    changed_objects = (
        list(session.new)
        + list(session.dirty)
        + list(session.deleted)
    )

    relevant_models = (
        GradeXCourse,
        GradeXExam,
        GradeXQuestion,
        GradeXSlot,
        GradeXUser
    )

    if any(
        isinstance(obj, relevant_models)
        for obj in changed_objects
    ):

        session.info['invalidate_gradex_cache'] = True


# Invalidate cache after successful database commit
@event.listens_for(db.session, 'after_commit')
def invalidate_after_commit(session):

    if session.info.pop(
        'invalidate_gradex_cache',
        False
    ):

        invalidate_cache('courses:*')
        invalidate_cache('examinations:*')
        invalidate_cache('rubrics:*')
        invalidate_cache('slots:*')


# Clear pending invalidation after rollback
@event.listens_for(db.session, 'after_rollback')
def clear_pending_cache_invalidation(session):

    session.info.pop(
        'invalidate_gradex_cache',
        None
    )


# Initialize JWT
jwt = JWTManager(app)

# Configure CORS
CORS(app,resources={r"/api/*": {"origins": ["http://localhost:5173","http://127.0.0.1:5173"]}})

@event.listens_for(Engine, "connect")
def enable_foreign_keys(connection, connection_record):
    if isinstance(connection, sqlite3.Connection):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

def current_time():
    return datetime.now(timezone.utc).replace(tzinfo=None)

# Redis Cache Helper
def get_or_load_cache(key, loader, ttl):

    cached_data = get_cached_data(key)

    if cached_data is not None:
        return cached_data

    data = loader()

    set_cached_data(key, data, ttl)

    return data

# 1. User Model
class GradeXUser(db.Model):
    __tablename__ = 'gradex_user'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_blocked = db.Column(db.Boolean, nullable=False, default=False)
    __table_args__ = (db.CheckConstraint("role IN ('student', 'examiner', 'admin')",name='valid_user_role'),)

# 2. Student Profile Model
class GradeXUserProfile(db.Model):
    __tablename__ = 'gradex_user_profile'
    id = db.Column(db.Integer, primary_key=True)
    address = db.Column(db.String(250), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    past_experience = db.Column(db.Text, default='')
    user_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id', ondelete='CASCADE'),nullable=False,unique=True)

# 3. Examiner Profile Model
class GradeXStaffProfile(db.Model):
    __tablename__ = 'gradex_staff_profile'
    id = db.Column(db.Integer, primary_key=True)
    address = db.Column(db.String(250), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    past_experience = db.Column(db.Text, default='')
    department = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id', ondelete='CASCADE'),nullable=False,unique=True)

# 4. Course Model
class GradeXCourse(db.Model):
    __tablename__ = 'gradex_course'
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(50), nullable=False, unique=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_description = db.Column(db.Text, nullable=False)
    course_duration = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Active')
    __table_args__ = (db.CheckConstraint('course_duration > 0',name='positive_course_duration'),)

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
    course_id = db.Column(db.Integer,db.ForeignKey('gradex_course.id', ondelete='CASCADE'),nullable=False)
    examiner_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id'),nullable=False)
    slot_open = db.Column(db.Boolean, nullable=False, default=False)
    booking_open = db.Column(db.Boolean, nullable=False, default=False)
    results_published = db.Column(db.Boolean, nullable=False, default=False)
    status = db.Column(db.String(30), nullable=False, default='Draft')
    __table_args__ = (
        db.CheckConstraint('duration > 0', name='positive_exam_duration'),
        db.CheckConstraint('max_marks > 0', name='positive_max_marks'),
        db.CheckConstraint('exam_end_date >= exam_start_date',name='valid_exam_dates'),
        db.CheckConstraint('booking_end_time > booking_start_time',name='valid_booking_window'),
        db.CheckConstraint('slot_create_end_date > slot_create_start_date',name='valid_slot_window'),)

# 6. Question Model
class GradeXQuestion(db.Model):
    __tablename__ = 'gradex_question'
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text, default='')
    marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Integer, nullable=False, default=0)
    exam_id = db.Column(db.Integer,db.ForeignKey('gradex_exam.id', ondelete='CASCADE'),nullable=False)
    __table_args__ = (
        db.CheckConstraint('marks > 0', name='positive_question_marks'),
        db.CheckConstraint('weightage >= 0 AND weightage <= 100',name='valid_weightage'),)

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
    exam_id = db.Column(db.Integer,db.ForeignKey('gradex_exam.id', ondelete='CASCADE'),nullable=False)
    examiner_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id'),nullable=False)
    __table_args__ = (
        db.CheckConstraint('capacity > 0', name='positive_slot_capacity'),
        db.CheckConstraint('end_time > slot_time', name='valid_slot_time'),
        db.UniqueConstraint('examiner_id', 'slot_date', 'slot_time',name='unique_examiner_slot'),)

# 8. Booking Model
class GradeXBooking(db.Model):
    __tablename__ = 'gradex_booking'
    id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer,db.ForeignKey('gradex_slot.id', ondelete='CASCADE'),nullable=False)
    user_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id'),nullable=False)
    booking_date = db.Column(db.DateTime,nullable=False,default=current_time)
    status = db.Column(db.String(20), nullable=False, default='Booked')
    assigned_examiner_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id'),nullable=True)
    __table_args__ = (db.UniqueConstraint('slot_id', 'user_id',name='unique_student_slot'),)

# 9. Mark Model
class GradeXMark(db.Model):
    __tablename__ = 'gradex_mark'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer,db.ForeignKey('gradex_booking.id', ondelete='CASCADE'),nullable=False)
    question_id = db.Column(db.Integer,db.ForeignKey('gradex_question.id', ondelete='CASCADE'),nullable=False)
    marks = db.Column(db.Integer, nullable=False)
    __table_args__ = (db.UniqueConstraint('booking_id', 'question_id',name='unique_question_mark'),
        db.CheckConstraint('marks >= 0', name='non_negative_marks'),)

# 10. Evaluation Model
class GradeXEvaluation(db.Model):
    __tablename__ = 'gradex_evaluation'
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer,db.ForeignKey('gradex_booking.id', ondelete='CASCADE'),nullable=False,unique=True)
    student_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id'),nullable=False)
    examiner_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id'),nullable=False)
    total_marks = db.Column(db.Integer, nullable=False, default=0)
    remarks = db.Column(db.Text, default='')
    evaluation_date = db.Column(db.DateTime,nullable=False,default=current_time)
    status = db.Column(db.String(30), nullable=False, default='Submitted')
    __table_args__ = (db.CheckConstraint('total_marks >= 0',name='non_negative_total_marks'),)

# 11. Export Job Model
class GradeXExportJob(db.Model):
    __tablename__ = 'gradex_export_job'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id', ondelete='CASCADE'),nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    file_name = db.Column(db.String(200), default='')
    message = db.Column(db.String(300), default='')
    created_at = db.Column(db.DateTime,nullable=False,default=current_time)

# 12. Alert Model
class GradeXAlert(db.Model):
    __tablename__ = 'gradex_alert'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('gradex_user.id', ondelete='CASCADE'),nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime,nullable=False,default=current_time)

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

# Admin Authorization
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

# Course Helper Functions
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
    if not all(isinstance(value, str) for value in [course_code,course_name,course_description,status]):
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

# 1. View All Courses

# 1. View All Courses
@app.get('/api/courses')
@admin_required
def get_courses():

    cache_key = generate_cache_key('courses', 'all')

    def load_courses():

        courses = GradeXCourse.query.order_by(
            GradeXCourse.id.desc()
        ).all()

        return [
            course_to_dict(course)
            for course in courses
        ]

    course_data = get_or_load_cache(
        cache_key,
        load_courses,
        COURSE_CACHE_TTL
    )

    return jsonify(course_data), 200


# 2. Add Course
@app.post('/api/courses')
@admin_required
def add_course():
    data = request.get_json(silent=True)
    course_data, error = validate_course(data)
    if error:
        return jsonify(message=error), 400
    # Check duplicate course code
    existing_course = GradeXCourse.query.filter(db.func.upper(GradeXCourse.course_code) ==course_data['course_code']).first()
    if existing_course:
        return jsonify(message='Course code already exists'), 409
    # Create course
    course = GradeXCourse(**course_data)
    db.session.add(course)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to save course'), 409
    return jsonify(message='Course added successfully',course=course_to_dict(course)), 201

# 3. Edit Course
@app.put('/api/courses/<int:course_id>')
@admin_required
def update_course(course_id):
    course = db.session.get(GradeXCourse,course_id)
    if not course:
        return jsonify(message='Course not found'), 404
    data = request.get_json(silent=True)
    course_data, error = validate_course(data)
    if error:
        return jsonify(message=error), 400
    # Check duplicate course code
    existing_course = GradeXCourse.query.filter(
        db.func.upper(GradeXCourse.course_code) ==course_data['course_code'],
        GradeXCourse.id != course_id).first()
    if existing_course:
        return jsonify(message='Course code already exists'), 409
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
        return jsonify(message='Unable to update course'), 409
    return jsonify(message='Course updated successfully',course=course_to_dict(course)), 200

# 4. Delete Course
@app.delete('/api/courses/<int:course_id>')
@admin_required
def delete_course(course_id):
    course = db.session.get(GradeXCourse,course_id)
    if not course:
        return jsonify(message='Course not found'), 404
    # Prevent deletion if examinations exist
    existing_exam = GradeXExam.query.filter_by(course_id=course_id).first()
    if existing_exam:
        return jsonify(message='Cannot delete a course with associated examinations'), 409
    # Delete course
    db.session.delete(course)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to delete course'), 409
    return jsonify(message='Course deleted successfully'), 200

# Examiner Management Helper Functions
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
    fields = ['name','email','phone','address','department','past_experience']
    details = {}
    for field in fields:
        value = data.get(field, '')
        if not isinstance(value, str):
            return None, 'Invalid examiner details'
        details[field] = value.strip()
    details['email'] = details['email'].lower()
    required_fields = ['name','email','phone','address','department']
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

# 1. View All Examiners
@app.get('/api/examiners')
@admin_required
def get_examiners():
    examiners = db.session.query(GradeXUser,GradeXStaffProfile).outerjoin(GradeXStaffProfile,GradeXStaffProfile.user_id == GradeXUser.id).filter(GradeXUser.role == 'examiner').order_by(GradeXUser.id.desc()).all()
    return jsonify([examiner_to_dict(user, profile)for user, profile in examiners]), 200

# 2. Add Examiner
@app.post('/api/examiners')
@admin_required
def add_examiner():
    data = request.get_json(silent=True)
    details, error = validate_examiner(data,creating=True)
    if error:
        return jsonify(message=error), 400
    existing_user = GradeXUser.query.filter(db.func.lower(GradeXUser.email) ==details['email']).first()
    if existing_user:
        return jsonify(message='Email already registered'), 409
    try:
        # Create examiner login account
        user = GradeXUser(
            name=details['name'],
            email=details['email'],
            password=generate_password_hash(details['password']),
            role='examiner',
            is_blocked=False)
        db.session.add(user)
        db.session.flush()
        # Create examiner staff profile
        profile = GradeXStaffProfile(
            user_id=user.id,
            phone=details['phone'],
            address=details['address'],
            department=details['department'],
            past_experience=details['past_experience'])
        db.session.add(profile)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to create examiner account'), 409
    return jsonify(message='Examiner created successfully',examiner=examiner_to_dict(user, profile)), 201

# 3. Edit Examiner
@app.put('/api/examiners/<int:examiner_id>')
@admin_required
def update_examiner(examiner_id):
    user = GradeXUser.query.filter_by(id=examiner_id,role='examiner').first()
    if not user:
        return jsonify(message='Examiner not found'), 404
    data = request.get_json(silent=True)
    details, error = validate_examiner(data)
    if error:
        return jsonify(message=error), 400
    existing_user = GradeXUser.query.filter(
        db.func.lower(GradeXUser.email) ==details['email'],
        GradeXUser.id != examiner_id).first()
    if existing_user:
        return jsonify(message='Email already registered'), 409
    profile = GradeXStaffProfile.query.filter_by(user_id=examiner_id).first()
    try:
        user.name = details['name']
        user.email = details['email']
        # Update password only if a new password is provided
        if details['password']:
            user.password = generate_password_hash(details['password'])
        if not profile:
            profile = GradeXStaffProfile(user_id=examiner_id)
            db.session.add(profile)
        profile.phone = details['phone']
        profile.address = details['address']
        profile.department = details['department']
        profile.past_experience = details['past_experience']
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update examiner'), 409
    return jsonify(message='Examiner updated successfully',examiner=examiner_to_dict(user, profile)), 200

# 4. Block or Unblock Examiner
@app.patch('/api/examiners/<int:examiner_id>/status')
@admin_required
def update_examiner_status(examiner_id):
    user = GradeXUser.query.filter_by(id=examiner_id,role='examiner').first()
    if not user:
        return jsonify(message='Examiner not found'), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(message='Invalid request'), 400
    is_blocked = data.get('is_blocked')
    if type(is_blocked) is not bool:
        return jsonify(message='Invalid examiner status'), 400
    user.is_blocked = is_blocked
    db.session.commit()
    if user.is_blocked:
        message = 'Examiner blocked successfully'
    else:
        message = 'Examiner unblocked successfully'
    return jsonify(message=message,is_blocked=user.is_blocked), 200

# 5. Delete Examiner
@app.delete('/api/examiners/<int:examiner_id>')
@admin_required
def delete_examiner(examiner_id):
    user = GradeXUser.query.filter_by(id=examiner_id,role='examiner').first()
    if not user:
        return jsonify(message='Examiner not found'), 404
    # Check associated examination records
    existing_exam = GradeXExam.query.filter_by(examiner_id=examiner_id).first()
    existing_slot = GradeXSlot.query.filter_by(examiner_id=examiner_id).first()
    existing_booking = GradeXBooking.query.filter_by(assigned_examiner_id=examiner_id).first()
    existing_evaluation = GradeXEvaluation.query.filter_by(examiner_id=examiner_id).first()
    if (existing_exam or existing_slot or existing_booking or existing_evaluation):
        return jsonify(message='Cannot delete examiner with associated records. Block the examiner instead.'), 409
    try:
        db.session.delete(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to delete examiner'), 409
    return jsonify(message='Examiner deleted successfully'), 200

# Examination Management Helper Functions
def exam_to_dict(exam):
    course = db.session.get(GradeXCourse,exam.course_id)
    examiner = db.session.get(GradeXUser,exam.examiner_id)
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

# Examination Validation
def validate_examination(data):
    if not isinstance(data, dict):
        return None, 'Invalid request'
    # Validate text fields
    exam_name = data.get('exam_name', '')
    exam_description = data.get('exam_description', '')
    exam_type = data.get('exam_type', 'Viva')
    if not all(isinstance(value, str) for value in [exam_name,exam_description,exam_type]):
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
    course = db.session.get(GradeXCourse,course_id)
    if not course:
        return None, 'Course not found'
    if course.status != 'Active':
        return None, 'Please select an active course'
    # Validate selected examiner
    examiner = GradeXUser.query.filter_by(id=examiner_id,role='examiner',is_blocked=False).first()
    if not examiner:
        return None, 'Please select an active examiner'
    # Convert date and time values
    try:
        slot_create_start_date = datetime.fromisoformat(data['slot_create_start_date'])
        slot_create_end_date = datetime.fromisoformat(data['slot_create_end_date'])
        booking_start_time = datetime.fromisoformat(data['booking_start_time'])
        booking_end_time = datetime.fromisoformat(data['booking_end_time'])
        exam_start_date = datetime.strptime(data['exam_start_date'],'%Y-%m-%d').date()
        exam_end_date = datetime.strptime(data['exam_end_date'],'%Y-%m-%d').date()
    except (KeyError, ValueError, TypeError):
        return None, 'Enter valid examination dates and times'
    # Use local date and time values consistently
    date_times = [slot_create_start_date,slot_create_end_date,booking_start_time,booking_end_time]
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
    
    # Booking must close on or before the examination start date
    if booking_end_time.date() > exam_start_date:
        return None, 'Booking must close on or before the examination start date'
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
        'exam_end_date': exam_end_date}, None

# 1. View All Examinations

# 1. View All Examinations
@app.get('/api/examinations')
@admin_required
def get_examinations():

    cache_key = generate_cache_key(
        'examinations',
        'all'
    )

    def load_examinations():

        examinations = GradeXExam.query.order_by(
            GradeXExam.id.desc()
        ).all()

        return [
            exam_to_dict(exam)
            for exam in examinations
        ]

    examination_data = get_or_load_cache(
        cache_key,
        load_examinations,
        EXAM_CACHE_TTL
    )

    return jsonify(examination_data), 200


# 2. Create Examination
@app.post('/api/examinations')
@admin_required
def add_examination():
    data = request.get_json(silent=True)
    exam_data, error = validate_examination(data)
    if error:
        return jsonify(message=error), 400
    # Create examination with default permissions
    exam = GradeXExam(**exam_data,slot_open=False,booking_open=False,results_published=False,status='Draft')
    db.session.add(exam)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to create examination'), 409
    return jsonify(message='Examination created successfully',examination=exam_to_dict(exam)), 201

# 3. Update Examination
@app.put('/api/examinations/<int:exam_id>')
@admin_required
def update_examination(exam_id):
    exam = db.session.get(GradeXExam,exam_id)
    if not exam:
        return jsonify(message='Examination not found'), 404
    if exam.results_published:
        return jsonify(message='Cannot edit examination after results are published'), 409
    if exam.slot_open or exam.booking_open:
        return jsonify(message='Close slot creation and booking before editing'), 409
    # Prevent changes after slots have been created
    existing_slot = GradeXSlot.query.filter_by(exam_id=exam_id).first()
    if existing_slot:
        return jsonify(message='Cannot edit examination details after slots are created'), 409
    data = request.get_json(silent=True)
    exam_data, error = validate_examination(data)
    if error:
        return jsonify(message=error), 400
    # Protect existing rubric marks
    existing_question = GradeXQuestion.query.filter_by(exam_id=exam_id).first()
    if existing_question and exam.max_marks != exam_data['max_marks']:
        return jsonify(message='Cannot change maximum marks while rubric questions exist'), 409
    # Update examination details
    for field, value in exam_data.items():
        setattr(exam, field, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update examination'), 409
    return jsonify(message='Examination updated successfully',examination=exam_to_dict(exam)), 200

# 4. Manage Examination Controls
@app.patch('/api/examinations/<int:exam_id>/controls')
@admin_required
def update_examination_controls(exam_id):
    exam = db.session.get(GradeXExam,exam_id)
    if not exam:
        return jsonify(message='Examination not found'), 404
    if exam.results_published:
        return jsonify(message='Examination results are already published'), 409
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify(message='Invalid request'), 400
    allowed_fields = ['slot_open','booking_open']
    for field, value in data.items():
        if field not in allowed_fields:
            return jsonify(message='Invalid examination control'), 400
        if type(value) is not bool:
            return jsonify(message='Control values must be true or false'), 400
    slot_open = data.get('slot_open',exam.slot_open)
    booking_open = data.get('booking_open',exam.booking_open)
    # Local examination scheduling time
    now = datetime.now(timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None)
    # Both operations cannot be open simultaneously
    if slot_open and booking_open:
        return jsonify(message='Close slot creation before opening booking'), 409
    # Validate slot creation period
    if slot_open and not exam.slot_open:
        if not (exam.slot_create_start_date <= now< exam.slot_create_end_date):
            return jsonify(message='Slot creation window is not currently active'), 409
        course = db.session.get(GradeXCourse,exam.course_id)
        examiner = db.session.get(GradeXUser,exam.examiner_id)
        if not course or course.status != 'Active':
            return jsonify(message='Examination course is inactive'), 409
        if not examiner or examiner.is_blocked:
            return jsonify(message='Assigned examiner is unavailable'), 409
    # Validate booking period
    if booking_open and not exam.booking_open:
        total_marks, total_weightage = get_rubric_totals(exam.id)
        if total_marks != exam.max_marks:
            return jsonify(message='Complete rubric marks before opening booking'), 409
        if total_weightage != 100:
            return jsonify(message='Rubric weightage must total 100% before opening booking'), 409
        if not (exam.booking_start_time <= now< exam.booking_end_time):
            return jsonify(message='Booking window is not currently active'), 409
        course = db.session.get(GradeXCourse,exam.course_id)
        examiner = db.session.get(GradeXUser,exam.examiner_id)
        if not course or course.status != 'Active':
            return jsonify(message='Examination course is inactive'), 409
        if not examiner or examiner.is_blocked:
            return jsonify(message='Assigned examiner is unavailable'), 409
        available_slot = GradeXSlot.query.filter_by(exam_id=exam_id,status='Available').first()
        if not available_slot:
            return jsonify(message='Create available slots before opening booking'), 409
    # Update permissions
    exam.slot_open = slot_open
    exam.booking_open = booking_open
    if slot_open or booking_open:
        exam.status = 'Active'
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update examination controls'), 409
    return jsonify(message='Examination controls updated successfully',examination=exam_to_dict(exam)), 200

# 5. Delete Examination
@app.delete('/api/examinations/<int:exam_id>')
@admin_required
def delete_examination(exam_id):
    exam = db.session.get(GradeXExam, exam_id)
    # Check whether the examination exists
    if not exam:
        return jsonify(message='Examination not found'), 404
    # Prevent deletion of published examinations
    if exam.results_published:
        return jsonify(message='Cannot delete examination with published results'), 409
    # Prevent deletion of completed examinations
    if exam.status.lower() == 'completed':
        return jsonify(message='Cannot delete a completed examination'), 409
    # Ensure examination controls are closed
    if exam.slot_open or exam.booking_open:
        return jsonify(message='Close examination controls before deleting'), 409
    # Check whether any student booking exists
    existing_booking = GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id).filter(GradeXSlot.exam_id == exam_id).first()
    if existing_booking:
        return jsonify(message='Cannot delete examination with student booking history'), 409
    # Protect marks associated with examination rubrics
    existing_mark = GradeXMark.query.join(GradeXQuestion,GradeXMark.question_id == GradeXQuestion.id).filter(GradeXQuestion.exam_id == exam_id).first()
    if existing_mark:
        return jsonify(message='Cannot delete examination with student marks'), 409
    # Delete examination and unused associated records
    try:
        db.session.delete(exam)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to delete examination'), 409
    return jsonify(message='Examination deleted successfully'), 200

# Rubric Management Helper Functions
def rubric_to_dict(question):
    return {
        'id': question.id,
        'question': question.question,
        'description': question.description,
        'marks': question.marks,
        'weightage': question.weightage,
        'exam_id': question.exam_id
    }


# Retrieve Cached Rubric Questions
def get_cached_rubric_questions(exam_id):

    cache_key = generate_cache_key(
        'rubrics',
        exam_id
    )

    def load_questions():

        questions = GradeXQuestion.query.filter_by(
            exam_id=exam_id
        ).order_by(
            GradeXQuestion.id.asc()
        ).all()

        return [
            rubric_to_dict(question)
            for question in questions
        ]

    return get_or_load_cache(
        cache_key,
        load_questions,
        RUBRIC_CACHE_TTL
    )

# Validate Rubric Details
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
        'weightage': weightage}, None

# Calculate Total Rubric Marks and Weightage
def get_rubric_totals(exam_id, exclude_id=None):
    query = GradeXQuestion.query.filter_by(exam_id=exam_id)
    # Exclude current question during editing
    if exclude_id is not None:
        query = query.filter(GradeXQuestion.id != exclude_id)
    questions = query.all()
    total_marks = sum(question.marks for question in questions)
    total_weightage = sum(question.weightage for question in questions)
    return total_marks, total_weightage

# Check Whether Rubric Can Be Modified
def check_rubric_modification(exam):
    if exam.results_published:
        return 'Cannot modify rubric after results are published'
    if exam.status == 'Completed':
        return 'Cannot modify rubric of a completed examination'
    if exam.booking_open:
        return 'Close student booking before modifying the rubric'
    # Check existing bookings
    existing_booking = GradeXBooking.query.join(
        GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id).filter(
        GradeXSlot.exam_id == exam.id).first()
    if existing_booking:
        return 'Cannot modify rubric after student bookings exist'
    # Protect previously awarded marks
    existing_mark = GradeXMark.query.join(
        GradeXQuestion,GradeXMark.question_id == GradeXQuestion.id).filter(GradeXQuestion.exam_id == exam.id).first()
    if existing_mark:
        return 'Cannot modify rubric after evaluation has started'
    return None

# 1. View Examination Rubric

# 1. View Examination Rubric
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

    # Retrieve rubric questions using Redis
    questions = get_cached_rubric_questions(
        exam_id
    )

    total_marks = sum(
        question['marks']
        for question in questions
    )

    total_weightage = sum(
        question['weightage']
        for question in questions
    )

    # Always check modification permission
    # using current database information
    modification_error = check_rubric_modification(
        exam
    )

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

        'can_modify':
            modification_error is None,

        'modification_message':
            modification_error,

        'questions': questions

    }), 200


# 2. Add Rubric Question
@app.post('/api/examinations/<int:exam_id>/rubrics')
@admin_required
def add_rubric(exam_id):
    exam = db.session.get(GradeXExam,exam_id)
    if not exam:
        return jsonify(message='Examination not found'), 404
    modification_error = check_rubric_modification(exam)
    if modification_error:
        return jsonify(message=modification_error), 409
    data = request.get_json(silent=True)
    rubric_data, error = validate_rubric(data)
    if error:
        return jsonify(message=error), 400
    # Check duplicate question
    existing_question = GradeXQuestion.query.filter(
        GradeXQuestion.exam_id == exam_id,
        db.func.lower(GradeXQuestion.question) ==
        rubric_data['question'].lower()).first()
    if existing_question:
        return jsonify(
            message='Question already exists in this examination'), 409
    # Calculate current totals
    total_marks, total_weightage = get_rubric_totals(exam_id)
    # Prevent exceeding maximum marks
    if total_marks + rubric_data['marks'] > exam.max_marks:
        return jsonify(
            message='Total rubric marks cannot exceed examination maximum marks',remaining_marks=exam.max_marks - total_marks), 400
    # Prevent exceeding 100% weightage
    if total_weightage + rubric_data['weightage'] > 100:
        return jsonify(message='Total rubric weightage cannot exceed 100%',remaining_weightage=100 - total_weightage), 400
    # Create question
    question = GradeXQuestion(**rubric_data,exam_id=exam_id)
    db.session.add(question)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to add rubric question'), 409
    return jsonify(message='Rubric question added successfully',question=rubric_to_dict(question)), 201

# 3. Update Rubric Question
@app.put('/api/rubrics/<int:question_id>')
@admin_required
def update_rubric(question_id):
    question = db.session.get(GradeXQuestion,question_id)
    if not question:
        return jsonify(message='Rubric question not found'), 404
    exam = db.session.get(GradeXExam,question.exam_id)
    if not exam:
        return jsonify(message='Examination not found'), 404
    modification_error = check_rubric_modification(exam)
    if modification_error:
        return jsonify(message=modification_error), 409
    data = request.get_json(silent=True)
    rubric_data, error = validate_rubric(data)
    if error:
        return jsonify(message=error), 400
    # Check duplicate question
    existing_question = GradeXQuestion.query.filter(
        GradeXQuestion.exam_id == exam.id,
        GradeXQuestion.id != question_id,
        db.func.lower(GradeXQuestion.question) ==rubric_data['question'].lower()).first()
    if existing_question:
        return jsonify(message='Question already exists in this examination'), 409
   # Calculate totals excluding current question
    total_marks, total_weightage = get_rubric_totals(exam.id,exclude_id=question_id)
    if total_marks + rubric_data['marks'] > exam.max_marks:
        return jsonify(message='Total rubric marks cannot exceed examination maximum marks',remaining_marks=exam.max_marks - total_marks), 400
    if total_weightage + rubric_data['weightage'] > 100:
        return jsonify(
            message='Total rubric weightage cannot exceed 100%',remaining_weightage=100 - total_weightage), 400
    # Update question details
    question.question = rubric_data['question']
    question.description = rubric_data['description']
    question.marks = rubric_data['marks']
    question.weightage = rubric_data['weightage']
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update rubric question'), 409
    return jsonify(message='Rubric question updated successfully',question=rubric_to_dict(question)), 200

# 4. Delete Rubric Question
@app.delete('/api/rubrics/<int:question_id>')
@admin_required
def delete_rubric(question_id):
    question = db.session.get(GradeXQuestion,question_id)
    if not question:
        return jsonify(message='Rubric question not found'), 404
    exam = db.session.get(GradeXExam,question.exam_id)
    if not exam:
        return jsonify(message='Examination not found'), 404
    modification_error = check_rubric_modification(exam)
    if modification_error:
        return jsonify(message=modification_error), 409
    try:
        db.session.delete(question)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to delete rubric question'), 409
    return jsonify(message='Rubric question deleted successfully'), 200

# Student Registration API
@app.post('/api/register')
def register():
    data = request.get_json(silent=True)
    # Validate request
    if not isinstance(data, dict):
       return jsonify(message='Invalid request'), 400
    # Retrieve registration details
    name = data.get('name', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    address = data.get('address', '')
    password = data.get('password', '')
    # Validate data types
    if not all(isinstance(value, str) for value in [name,email,phone,address,password]):
        return jsonify(message='Invalid registration details'), 400
    # Remove unnecessary spaces
    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()
    address = address.strip()
    # Validate required fields
    if not name or not email or not phone or not address or not password.strip():
        return jsonify(message='Please fill all required fields'), 400
    # Validate name
    if len(name) > 50:
        return jsonify(message='Name cannot exceed 50 characters'), 400
    # Validate email
    email_parts = email.split('@')
    if (len(email) > 100 or len(email_parts) != 2 or not email_parts[0] or not email_parts[1] or '.' not in email_parts[1] or any(character.isspace() for character in email)):
        return jsonify(message='Enter a valid email address'), 400
    # Validate phone number
    if (len(phone) != 10 or not phone.isascii() or not phone.isdigit()):
        return jsonify(message='Enter a valid 10-digit phone number'), 400
    # Validate address
    if len(address) > 250:
        return jsonify(message='Address cannot exceed 250 characters'), 400
    # Validate password length
    if len(password) > 128:
        return jsonify(message='Password cannot exceed 128 characters'), 400
    # Check duplicate email across all roles
    existing_user = GradeXUser.query.filter(db.func.lower(GradeXUser.email) == email).first()
    if existing_user:
        return jsonify(message='Email already registered'), 409
    try:
        # Create student account
        user = GradeXUser(name=name, email=email, password=generate_password_hash(password), role='student', is_blocked=False)
        db.session.add(user)
        # Generate user ID before creating profile
        db.session.flush()
        # Create student profile
        profile = GradeXUserProfile(user_id=user.id, phone=phone, address=address, past_experience='')
        db.session.add(profile)
        # Save both records permanently
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to register student. Email may already exist.'), 409
    return jsonify(message='Registration successful'), 201

# Student Management Helper Function
def student_to_dict(user, profile):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'is_blocked': user.is_blocked,
        'phone': profile.phone if profile else '',
        'address': profile.address if profile else '',
        'past_experience': profile.past_experience if profile else ''}

# Validate Student Details
def validate_student(data):
    if not isinstance(data, dict):
        return None, 'Invalid request'
    name = data.get('name', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    address = data.get('address', '')
    past_experience = data.get('past_experience', '')
    # Validate data types
    if not all(isinstance(value, str) for value in [name, email, phone, address, past_experience]):
        return None, 'Invalid student details'
    # Remove unnecessary spaces
    name = name.strip()
    email = email.strip().lower()
    phone = phone.strip()
    address = address.strip()
    past_experience = past_experience.strip()
    # Validate required fields
    if not name or not email or not phone or not address:
        return None, 'Please fill all required fields'
    # Validate name
    if len(name) > 50:
        return None, 'Name cannot exceed 50 characters'
    # Validate email
    email_parts = email.split('@')
    if (len(email) > 100 or len(email_parts) != 2 or not email_parts[0] or not email_parts[1] or '.' not in email_parts[1] or any(character.isspace() for character in email)):
        return None, 'Enter a valid email address'
    # Validate phone number
    if (len(phone) != 10 or not phone.isascii() or not phone.isdigit()):
        return None, 'Enter a valid 10-digit phone number'
    # Validate address
    if len(address) > 250:
        return None, 'Address cannot exceed 250 characters'
    return {
        'name': name,
        'email': email,
        'phone': phone,
        'address': address,
        'past_experience': past_experience}, None

# 1. View All Registered Students
@app.get('/api/students')
@admin_required
def get_students():
    students = db.session.query(GradeXUser,GradeXUserProfile).outerjoin(GradeXUserProfile,GradeXUser.id == GradeXUserProfile.user_id).filter(GradeXUser.role == 'student').order_by(GradeXUser.id.desc()).all()
    return jsonify([student_to_dict(user, profile)for user, profile in students]), 200

# 2. Update Student Details
@app.put('/api/students/<int:student_id>')
@admin_required
def update_student(student_id):
    student = db.session.get(GradeXUser,student_id)
   # Check student account
    if not student or student.role != 'student':
        return jsonify(message='Student not found'), 404
    # Retrieve request details
    data = request.get_json(silent=True)
    student_data, error = validate_student(data)
    if error:
        return jsonify(message=error), 400
    # Check duplicate email
    existing_user = GradeXUser.query.filter(db.func.lower(GradeXUser.email) ==student_data['email'],GradeXUser.id != student_id).first()
    if existing_user:
        return jsonify(message='Email already registered'), 409
    # Update user details
    student.name = student_data['name']
    student.email = student_data['email']
    # Retrieve student profile
    profile = GradeXUserProfile.query.filter_by(user_id=student_id).first()
    # Create profile if missing
    if not profile:
        profile = GradeXUserProfile(user_id=student_id)
        db.session.add(profile)
    # Update profile details
    profile.phone = student_data['phone']
    profile.address = student_data['address']
    profile.past_experience = student_data['past_experience']
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update student details'), 409
    return jsonify(message='Student updated successfully',student=student_to_dict(student, profile)), 200

# 3. Block or Unblock Student
@app.patch('/api/students/<int:student_id>/status')
@admin_required
def update_student_status(student_id):
    student = db.session.get(GradeXUser,student_id)
    if not student or student.role != 'student':
        return jsonify(message='Student not found'), 404
    data = request.get_json(silent=True)
    if (not isinstance(data, dict) or type(data.get('is_blocked')) is not bool):
        return jsonify(message='Invalid account status'), 400
    # Update student account status
    student.is_blocked = data['is_blocked']
    db.session.commit()
    if student.is_blocked:
        message = 'Student blocked successfully'
    else:
        message = 'Student unblocked successfully'
    return jsonify(message=message,is_blocked=student.is_blocked), 200

# 4. Delete Student
@app.delete('/api/students/<int:student_id>')
@admin_required
def delete_student(student_id):
    student = db.session.get(GradeXUser,student_id)
    if not student or student.role != 'student':
        return jsonify(message='Student not found'), 404
    # Check existing bookings
    existing_booking = GradeXBooking.query.filter_by(user_id=student_id).first()
    # Check existing evaluations
    existing_evaluation = GradeXEvaluation.query.filter_by(student_id=student_id).first()
    # Check existing export jobs
    existing_export = GradeXExportJob.query.filter_by(user_id=student_id).first()
    # Protect associated records
    if (existing_booking or existing_evaluation or existing_export):
        return jsonify(message='Cannot delete student with associated records. Block the student instead.'), 409
    try:
        db.session.delete(student)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to delete student'), 409
    return jsonify(message='Student deleted successfully'), 200
# Examiner Authorization Decorator
def examiner_required(function):
    @wraps(function)
    @jwt_required()
    def wrapper(*args, **kwargs):
        try:
            user_id = int(get_jwt_identity())
        except (TypeError, ValueError):
            return jsonify(message='Invalid user identity'), 401
        user = db.session.get(GradeXUser,user_id)
        if not user or user.role != 'examiner':
            return jsonify(message='Examiner access required'), 403
        if user.is_blocked:
            return jsonify(message='Account is blocked'), 403
        return function(*args, **kwargs)
    return wrapper
 
 # Examiner Dashboard API
@app.get('/api/examiner/dashboard')
@examiner_required
def examiner_dashboard():
    # Retrieve logged-in examiner ID
    examiner_id = int(get_jwt_identity())
    # Retrieve examiner account
    examiner = db.session.get(GradeXUser,examiner_id)
    # Retrieve examiner profile
    profile = GradeXStaffProfile.query.filter_by(user_id=examiner_id).first()
    # Current Indian date
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    # 1. Total Assigned Examinations
    total_examinations = GradeXExam.query.filter_by(examiner_id=examiner_id).count()
    # 2. Total Created Slots
    total_slots = GradeXSlot.query.filter_by(examiner_id=examiner_id).count()
    # Examiner Booking Query
    examiner_bookings = GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id).filter(db.or_(GradeXBooking.assigned_examiner_id ==examiner_id,db.and_(GradeXBooking.assigned_examiner_id.is_(None),GradeXSlot.examiner_id == examiner_id)))
    # 3. Total Booked Students
    total_booked_students = examiner_bookings.filter(GradeXBooking.status.in_(['Booked','Completed'])).with_entities(GradeXBooking.user_id).distinct().count()
    # 4. Pending Evaluations
    pending_evaluations = examiner_bookings.filter(GradeXBooking.status == 'Completed',~GradeXBooking.id.in_(db.select(GradeXEvaluation.booking_id))).count()
    # 5. Upcoming Examinations
    upcoming_examinations = GradeXExam.query.filter(GradeXExam.examiner_id == examiner_id,GradeXExam.exam_start_date > today,GradeXExam.status == 'Active').count()
    # 6. Completed Evaluations
    completed_evaluations = GradeXEvaluation.query.filter_by(examiner_id=examiner_id,status='Submitted').count()
    # 7. Ongoing Examinations
    ongoing_examinations = GradeXExam.query.filter(GradeXExam.examiner_id == examiner_id,GradeXExam.exam_start_date <= today,GradeXExam.exam_end_date >= today,GradeXExam.status == 'Active').count()
    # 8. Completed Examinations
    completed_examinations = GradeXExam.query.filter_by(examiner_id=examiner_id,status='Completed').count()
    # 9. Upcoming Examination Details
    upcoming_exam_records = GradeXExam.query.filter(GradeXExam.examiner_id == examiner_id,GradeXExam.exam_start_date > today,GradeXExam.status == 'Active').order_by(GradeXExam.exam_start_date.asc(),GradeXExam.id.asc()).limit(5).all()
    upcoming_exam_details = []
    for exam in upcoming_exam_records:
        course = db.session.get(GradeXCourse,exam.course_id)
        upcoming_exam_details.append({
            'id': exam.id,
            'exam_name': exam.exam_name,
            'course_name': course.course_name if course else '',
            'exam_type': exam.exam_type,
            'exam_start_date': exam.exam_start_date.isoformat(),
            'exam_end_date': exam.exam_end_date.isoformat(),
            'duration': exam.duration,
            'max_marks': exam.max_marks,
            'slot_open': exam.slot_open,
            'booking_open': exam.booking_open,
            'status': exam.status})
    # 10. Return Dashboard Information
    return jsonify(
        examiner={
            'id': examiner.id,
            'name': examiner.name,
            'email': examiner.email,
            'department': profile.department if profile else '',
            'phone': profile.phone if profile else '',
            'address': profile.address if profile else '',
            'past_experience': profile.past_experience if profile else ''},
        total_examinations=total_examinations,
        total_slots=total_slots,
        total_booked_students=total_booked_students,
        pending_evaluations=pending_evaluations,
        upcoming_examinations=upcoming_examinations,
        ongoing_examinations=ongoing_examinations,
        completed_examinations=completed_examinations,
        completed_evaluations=completed_evaluations,
        upcoming_exam_details=upcoming_exam_details), 200
# Examiner Assigned Examination Helper Functions
def get_assigned_examination(exam_id, examiner_id):
    return GradeXExam.query.filter_by(id=exam_id,examiner_id=examiner_id).first()
# Check Slot Creation Permission
def check_slot_creation_permission(exam):
    current_datetime = datetime.now(timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None)
   # Check examination status
    if exam.status == 'Completed':
        return False, 'Examination has been completed'
    # Check result publication
    if exam.results_published:
        return False, 'Examination results have been published'
    # Check course status
    course = db.session.get(GradeXCourse,exam.course_id)
    if not course or course.status != 'Active':
        return False, 'Associated course is inactive'
    # Check administrator permission
    if not exam.slot_open:
        return False, 'Slot creation is closed by administrator'
    # Check booking status
    if exam.booking_open:
        return False, 'Student booking is currently open'
    # Check slot creation start time
    if current_datetime < exam.slot_create_start_date:
        return False, 'Slot creation period has not started'
    # Check slot creation end time
    if current_datetime >= exam.slot_create_end_date:
        return False, 'Slot creation period has ended'
    # Check booking start time
    if current_datetime >= exam.booking_start_time:
        return False, 'Student booking period has started'
    return True, 'Slot creation is allowed'

# Convert Assigned Examination into Dictionary
def examiner_exam_to_dict(exam, examiner_id):
    # Retrieve course information
    course = db.session.get(GradeXCourse,exam.course_id)
    # Retrieve examination information
    exam_data = exam_to_dict(exam)
    # Retrieve examiner's examination slots
    slots = GradeXSlot.query.filter_by(exam_id=exam.id,examiner_id=examiner_id).all()
    # Calculate slot statistics
    total_slots = len(slots)
    available_slots = sum(1 for slot in slots if slot.status == 'Available')
    full_slots = sum(1 for slot in slots if slot.status == 'Full')
    total_capacity = sum(
        slot.capacity for slot in slots
        if slot.status in ['Available', 'Full'])
    # Retrieve examination bookings
    bookings = GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id).filter(GradeXSlot.exam_id == exam.id,db.or_(GradeXBooking.assigned_examiner_id ==examiner_id,db.and_(GradeXBooking.assigned_examiner_id.is_(None),GradeXSlot.examiner_id == examiner_id)))
   # Calculate booking statistics
    total_bookings = bookings.filter(GradeXBooking.status.in_(['Booked','Completed'])).count()
    completed_bookings = bookings.filter(GradeXBooking.status == 'Completed').count()
    cancelled_bookings = bookings.filter(GradeXBooking.status == 'Cancelled').count()
    # Calculate pending evaluations
    pending_evaluations = bookings.filter(GradeXBooking.status == 'Completed',~GradeXBooking.id.in_(db.select(GradeXEvaluation.booking_id))).count()
    # Retrieve examination rubric statistics
    total_questions = GradeXQuestion.query.filter_by(exam_id=exam.id).count()
    total_marks, total_weightage = get_rubric_totals(exam.id)
    # Check whether examiner can create slots
    can_create_slots, slot_creation_message = (check_slot_creation_permission(exam))
    # Add examiner-specific examination details
    exam_data.update({
        'course_code': course.course_code if course else '',
        'course_status': course.status if course else '',
        'total_slots': total_slots,
        'available_slots': available_slots,
        'full_slots': full_slots,
        'total_capacity': total_capacity,
        'total_bookings': total_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'pending_evaluations': pending_evaluations,
        'total_questions': total_questions,
        'total_rubric_marks': total_marks,
        'total_rubric_weightage': total_weightage,
        'rubric_complete': (total_marks == exam.max_marks and total_weightage == 100),
        'can_create_slots': can_create_slots,
        'slot_creation_message': slot_creation_message})
    return exam_data

# Get All Assigned Examinations
@app.get('/api/examiner/examinations')
@examiner_required
def get_assigned_examinations():
    examiner_id = int(get_jwt_identity())
    examinations = GradeXExam.query.filter_by(examiner_id=examiner_id).order_by(GradeXExam.exam_start_date.asc(),GradeXExam.id.asc()).all()
    return jsonify([examiner_exam_to_dict(exam, examiner_id) for exam in examinations]), 200

# Get Individual Assigned Examination
@app.get('/api/examiner/examinations/<int:exam_id>')
@examiner_required
def get_assigned_examination_details(exam_id):
    examiner_id = int(get_jwt_identity())
    exam = get_assigned_examination(exam_id,examiner_id)
    if not exam:
        return jsonify(message='Assigned examination not found'), 404
    return jsonify(examiner_exam_to_dict(exam, examiner_id)), 200

# Get Assigned Examination Rubrics

@app.get('/api/examiner/examinations/<int:exam_id>/rubrics')
@examiner_required
def get_examiner_examination_rubrics(exam_id):

    examiner_id = int(get_jwt_identity())

    exam = get_assigned_examination(
        exam_id,
        examiner_id
    )

    if not exam:
        return jsonify(
            message='Assigned examination not found'
        ), 404

    questions = get_cached_rubric_questions(
        exam.id
    )

    total_marks = sum(
        question['marks']
        for question in questions
    )

    total_weightage = sum(
        question['weightage']
        for question in questions
    )

    return jsonify(

        exam_id=exam.id,

        exam_name=exam.exam_name,

        max_marks=exam.max_marks,

        total_questions=len(questions),

        total_marks=total_marks,

        total_weightage=total_weightage,

        rubric_complete=(
            total_marks == exam.max_marks
            and total_weightage == 100
        ),

        questions=questions

    ), 200


# Examiner Slot Management Helper Functions
def slot_to_dict(slot):
    exam = db.session.get(GradeXExam, slot.exam_id)
    examiner = db.session.get(GradeXUser,slot.examiner_id)
    course = (db.session.get(GradeXCourse, exam.course_id) if exam else None)
    # Count bookings occupying the slot
    booked_count = GradeXBooking.query.filter(
        GradeXBooking.slot_id == slot.id,
        GradeXBooking.status.in_(['Booked','Completed'])).count()
    # Check whether any booking history exists
    has_bookings = GradeXBooking.query.filter_by(slot_id=slot.id).first() is not None
    # Check slot modification permission
    can_modify = False
    modification_message = 'Examination not found'
    if exam:
        can_modify, modification_message = (check_slot_creation_permission(exam))
    if has_bookings:
        can_modify = False
        modification_message = ('Slot has associated booking records')
    return {
        'id': slot.id,
        'exam_id': slot.exam_id,
        'exam_name': exam.exam_name if exam else '',
        'course_name': course.course_name if course else '',
        'examiner_id': slot.examiner_id,
        'examiner_name': examiner.name if examiner else '',
        'slot_date': slot.slot_date.isoformat(),
        'slot_time': slot.slot_time.isoformat(),
        'end_time': slot.end_time.isoformat(),
        'capacity': slot.capacity,
        'booked_count': booked_count,
        'available_seats': max(slot.capacity - booked_count,0),
        'meeting_link': slot.meeting_link,
        'status': slot.status,
        'can_modify': can_modify,
        'modification_message': modification_message
    }

# Validate Slot Details
def validate_slot(data, exam):
    if not isinstance(data, dict):
        return None, 'Invalid request data'
    slot_date_value = data.get('slot_date')
    slot_time_value = data.get('slot_time')
    end_time_value = data.get('end_time')
    capacity = data.get('capacity')
    meeting_link = data.get('meeting_link', '')
   # Validate date and time input types
    if not all(isinstance(value, str)
        for value in [slot_date_value, slot_time_value, end_time_value]):
        return None, 'Slot date and times are required'
    # Convert strings into Python date and time objects
    try:
        slot_date = date.fromisoformat(slot_date_value)
        slot_time = time.fromisoformat(slot_time_value)
        end_time = time.fromisoformat(end_time_value)
    except ValueError:
        return None, 'Invalid slot date or time format'
    # Reject timezone-aware input
    if (slot_time.tzinfo is not None or end_time.tzinfo is not None):
        return None, 'Enter slot times in IST'
    # Use minute-level scheduling
    if (slot_time.second != 0 or slot_time.microsecond != 0 or end_time.second != 0 or end_time.microsecond != 0):
        return None, 'Slot times must use whole minutes'
    # Validate examination date range
    if not (exam.exam_start_date <= slot_date<= exam.exam_end_date):
        return None, ('Slot date must be within the examination period')
    # Validate slot starting and ending times
    if end_time <= slot_time:
        return None, ('End time must be later than start time')
    # Convert date and time into datetime objects
    start_datetime = datetime.combine(slot_date,slot_time)
    end_datetime = datetime.combine(slot_date,end_time)
    # Ensure examination slot starts after the booking period
    if start_datetime < exam.booking_end_time:
        return None, 'Slot must start after the student booking period ends'
    # Calculate slot duration
    slot_duration = (end_datetime - start_datetime).total_seconds() / 60
    if slot_duration != exam.duration:
        return None, (f'Slot duration must be {exam.duration} minutes')
    # Prevent creation of past slots
    current_datetime = datetime.now(timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None)
    if start_datetime <= current_datetime:
        return None, 'Slot must be scheduled in the future'
    # Validate capacity
    if type(capacity) is not int or capacity <= 0:
        return None, 'Capacity must be a positive integer'
    # Validate meeting link
    if not isinstance(meeting_link, str):
        return None, 'Invalid meeting link'
    meeting_link = meeting_link.strip()
    if len(meeting_link) > 500:
        return None, 'Meeting link is too long'
    if meeting_link:
        try:
            parsed_link = urlparse(meeting_link)
            valid_link = (parsed_link.scheme in ['http', 'https'] and bool(parsed_link.hostname) and not any(character.isspace() for character in meeting_link))
        except ValueError:
            valid_link = False
        if not valid_link:
            return None, 'Enter a valid HTTP or HTTPS meeting link'
    # Return validated data
    return {
        'slot_date': slot_date,
        'slot_time': slot_time,
        'end_time': end_time,
        'capacity': capacity,
        'meeting_link': meeting_link}, None

# Check Overlapping Examiner Slots
def check_slot_overlap(examiner_id, slot_date, slot_time, end_time, exclude_slot_id=None):
    query = GradeXSlot.query.filter(GradeXSlot.examiner_id == examiner_id,GradeXSlot.slot_date == slot_date,GradeXSlot.slot_time < end_time,GradeXSlot.end_time > slot_time)
    # Exclude current slot during editing
    if exclude_slot_id is not None:
        query = query.filter(GradeXSlot.id != exclude_slot_id)
    return query.first()


# Retrieve Cached Slot Schedule
def get_cached_slot_schedule(exam_id=None, examiner_id=None):

    cache_key = generate_cache_key(
        'slots',
        'schedule',
        exam_id if exam_id is not None else 'all',
        examiner_id if examiner_id is not None else 'all'
    )

    def load_schedule():

        query = GradeXSlot.query

        if exam_id is not None:
            query = query.filter_by(exam_id=exam_id)

        if examiner_id is not None:
            query = query.filter_by(examiner_id=examiner_id)

        slots = query.order_by(
            GradeXSlot.slot_date.asc(),
            GradeXSlot.slot_time.asc(),
            GradeXSlot.id.asc()
        ).all()

        return [
            {
                'id': slot.id,
                'exam_id': slot.exam_id,
                'examiner_id': slot.examiner_id,
                'slot_date': slot.slot_date.isoformat(),
                'slot_time': slot.slot_time.isoformat(),
                'end_time': slot.end_time.isoformat(),
                'capacity': slot.capacity
            }
            for slot in slots
        ]

    return get_or_load_cache(
        cache_key,
        load_schedule,
        SLOT_CACHE_TTL
    )


# Retrieve Live Slot Records
def get_live_slots_from_schedule(
    schedule,
    exam_id=None,
    examiner_id=None
):

    slot_ids = [item['id'] for item in schedule]

    if not slot_ids:
        return []

    query = GradeXSlot.query.filter(
        GradeXSlot.id.in_(slot_ids)
    )

    if exam_id is not None:
        query = query.filter_by(exam_id=exam_id)

    if examiner_id is not None:
        query = query.filter_by(examiner_id=examiner_id)

    return query.order_by(
        GradeXSlot.slot_date.asc(),
        GradeXSlot.slot_time.asc(),
        GradeXSlot.id.asc()
    ).all()


# Get All Examiner Slots

# Get All Examiner Slots
@app.get('/api/examiner/slots')
@examiner_required
def get_examiner_slots():

    examiner_id = int(get_jwt_identity())

    schedule = get_cached_slot_schedule(
        examiner_id=examiner_id
    )

    slots = get_live_slots_from_schedule(
        schedule,
        examiner_id=examiner_id
    )

    return jsonify([
        slot_to_dict(slot)
        for slot in slots
    ]), 200


# Get Slots for an Assigned Examination

# Get Slots for an Assigned Examination
@app.get('/api/examiner/examinations/<int:exam_id>/slots')
@examiner_required
def get_examination_slots(exam_id):

    examiner_id = int(get_jwt_identity())

    exam = get_assigned_examination(
        exam_id,
        examiner_id
    )

    if not exam:
        return jsonify(
            message='Assigned examination not found'
        ), 404

    schedule = get_cached_slot_schedule(
        exam_id=exam_id,
        examiner_id=examiner_id
    )

    slots = get_live_slots_from_schedule(
        schedule,
        exam_id=exam_id,
        examiner_id=examiner_id
    )

    can_create_slots, permission_message = (
        check_slot_creation_permission(exam)
    )

    return jsonify(

        exam_id=exam.id,

        exam_name=exam.exam_name,

        duration=exam.duration,

        exam_start_date=exam.exam_start_date.isoformat(),

        exam_end_date=exam.exam_end_date.isoformat(),

        can_create_slots=can_create_slots,

        slot_creation_message=permission_message,

        total_slots=len(slots),

        slots=[
            slot_to_dict(slot)
            for slot in slots
        ]

    ), 200


# Create Examination Slot
@app.post('/api/examiner/examinations/<int:exam_id>/slots')
@examiner_required
def create_examiner_slot(exam_id):
    examiner_id = int(get_jwt_identity())
    exam = get_assigned_examination(exam_id,examiner_id)
    if not exam:
        return jsonify(message='Assigned examination not found'), 404
    # Check slot creation permission
    allowed, permission_message = (check_slot_creation_permission(exam))
    if not allowed:
        return jsonify(message=permission_message), 409
    # Validate submitted data
    data = request.get_json(silent=True)
    validated_data, error = validate_slot(data,exam)
    if error:
        return jsonify(message=error), 400
    # Check overlapping slots
    overlapping_slot = check_slot_overlap(examiner_id,validated_data['slot_date'],validated_data['slot_time'],validated_data['end_time'])
    if overlapping_slot:
        return jsonify(message='Slot overlaps with an existing examiner slot'), 409
    # Create new slot
    slot = GradeXSlot(exam_id=exam.id, examiner_id=examiner_id, status='Available', **validated_data)
    try:
        db.session.add(slot)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to create slot due to conflicting data'), 409
    return jsonify(
         message='Slot created successfully',slot=slot_to_dict(slot)), 201

# Update Examination Slot
@app.put('/api/examiner/slots/<int:slot_id>')
@examiner_required
def update_examiner_slot(slot_id):
    examiner_id = int(get_jwt_identity())
    slot = GradeXSlot.query.filter_by(id=slot_id,examiner_id=examiner_id).first()
    if not slot:
        return jsonify(message='Slot not found'), 404
    exam = get_assigned_examination(slot.exam_id,examiner_id)
    if not exam:
        return jsonify(message='Assigned examination not found'), 404
    # Check slot modification permission
    allowed, permission_message = (check_slot_creation_permission(exam))
    if not allowed:
        return jsonify(message=permission_message), 409
    # Prevent modification of booked slots
    existing_booking = GradeXBooking.query.filter_by(slot_id=slot.id).first()
    if existing_booking:
        return jsonify(message='Cannot modify a slot with booking records'), 409
    # Validate updated data
    data = request.get_json(silent=True)
    validated_data, error = validate_slot(data,exam)
    if error:
        return jsonify(message=error), 400
    # Check overlap excluding current slot
    overlapping_slot = check_slot_overlap(examiner_id,validated_data['slot_date'],validated_data['slot_time'],validated_data['end_time'],exclude_slot_id=slot.id)
    if overlapping_slot:
        return jsonify(message='Slot overlaps with an existing examiner slot'), 409
    # Update slot details
    slot.slot_date = validated_data['slot_date']
    slot.slot_time = validated_data['slot_time']
    slot.end_time = validated_data['end_time']
    slot.capacity = validated_data['capacity']
    slot.meeting_link = validated_data['meeting_link']
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update slot due to conflicting data'), 409
    return jsonify(message='Slot updated successfully',slot=slot_to_dict(slot)), 200

# Delete Examination Slot
@app.delete('/api/examiner/slots/<int:slot_id>')
@examiner_required
def delete_examiner_slot(slot_id):
    examiner_id = int(get_jwt_identity())
    slot = GradeXSlot.query.filter_by(id=slot_id,examiner_id=examiner_id).first()
    if not slot:
        return jsonify(message='Slot not found'), 404
    exam = get_assigned_examination(slot.exam_id,examiner_id)
    if not exam:
        return jsonify(message='Assigned examination not found'), 404
    # Check slot deletion permission
    allowed, permission_message = (check_slot_creation_permission(exam))
    if not allowed:
        return jsonify(message=permission_message), 409
    # Preserve booking history
    existing_booking = GradeXBooking.query.filter_by(slot_id=slot.id).first()
    if existing_booking:
       return jsonify(message='Cannot delete a slot with booking records'), 409
    try:
        db.session.delete(slot)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to delete slot'), 409
    return jsonify(message='Slot deleted successfully'), 200

# Examiner Booked Students Helper Functions
def get_examiner_booking_query(examiner_id):
    return GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id).filter(db.or_(GradeXBooking.assigned_examiner_id ==examiner_id,db.and_(GradeXBooking.assigned_examiner_id.is_(None),GradeXSlot.examiner_id == examiner_id)))
# Retrieve Individual Examiner Booking
def get_examiner_booking(booking_id, examiner_id):
    return get_examiner_booking_query(examiner_id).filter(GradeXBooking.id == booking_id).first()
# Check Examination Completion Permission
def check_booking_completion_permission(booking):
    if booking.status == 'Cancelled':
        return False, 'Booking has been cancelled'
    if booking.status == 'Completed':
        return False, 'Examination is already completed'
    if booking.status != 'Booked':
        return False, 'Invalid booking status'
    slot = db.session.get(GradeXSlot,booking.slot_id)
    if not slot:
        return False, 'Examination slot not found'
    exam = db.session.get(GradeXExam,slot.exam_id)
    if not exam:
        return False, 'Examination not found'
    if exam.results_published:
        return False, 'Examination results have been published'
    if exam.status != 'Active':
        return False, 'Examination is not active'
    # Current Indian Standard Time
    current_datetime = datetime.now(
        timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None)
    # Calculate scheduled examination ending time
    slot_end_datetime = datetime.combine(slot.slot_date,slot.end_time)
    # Prevent premature completion
    if current_datetime < slot_end_datetime:
        return False, 'Scheduled examination has not ended'
    return True, 'Examination can be marked as completed'

# Convert Booking into Dictionary
def examiner_booking_to_dict(booking):
    student = db.session.get(GradeXUser, booking.user_id)
    profile = GradeXUserProfile.query.filter_by(user_id=booking.user_id).first()
    slot = db.session.get(GradeXSlot,booking.slot_id)
    exam = (db.session.get(GradeXExam, slot.exam_id)if slot else None)
    course = (db.session.get(GradeXCourse, exam.course_id) if exam else None)
    # Identify the effective assigned examiner
    effective_examiner_id = (booking.assigned_examiner_id if booking.assigned_examiner_id is not None else slot.examiner_id if slot else None)
    examiner = (db.session.get(GradeXUser, effective_examiner_id) if effective_examiner_id is not None else None)
    # Retrieve evaluation details
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
    # Determine evaluation status
    if evaluation and evaluation.status == 'Submitted':
        evaluation_status = 'Evaluated'
    elif booking.status == 'Completed':
        evaluation_status = 'Pending'
    else:
        evaluation_status = 'Not Applicable'
    # Check completion permission
    can_complete, completion_message = (check_booking_completion_permission(booking))
    return {
        'id': booking.id,
        'student_id': booking.user_id,
        'student_name': student.name if student else '',
        'student_email': student.email if student else '',
        'student_phone': profile.phone if profile else '',
        'student_is_blocked': (student.is_blocked if student else False),
        'exam_id': exam.id if exam else None,
        'exam_name': exam.exam_name if exam else '',
        'exam_type': exam.exam_type if exam else '',
        'exam_status': exam.status if exam else '',
        'course_id': course.id if course else None,
        'course_code': course.course_code if course else '',
        'course_name': course.course_name if course else '',
        'max_marks': exam.max_marks if exam else 0,
        'slot_id': booking.slot_id,
        'slot_date': (slot.slot_date.isoformat() if slot else None),
        'slot_time': (slot.slot_time.isoformat() if slot else None),
        'end_time': (slot.end_time.isoformat() if slot else None),
        'meeting_link': slot.meeting_link if slot else '',
        'examiner_id': effective_examiner_id,
        'examiner_name': examiner.name if examiner else '',
        'booking_date': (booking.booking_date.isoformat() if booking.booking_date else None),
        'booking_status': booking.status,
        'evaluation_status': evaluation_status,
        'evaluation_id': (evaluation.id if evaluation else None),
        'total_marks': (evaluation.total_marks if evaluation else None),
        'results_published': (exam.results_published if exam else False),
        'can_complete': can_complete,
        'completion_message': completion_message}

# Get All Booked Students
@app.get('/api/examiner/bookings')
@examiner_required
def get_examiner_bookings():
    examiner_id = int(get_jwt_identity())
    # Optional filter parameters
    exam_id = request.args.get('exam_id')
    slot_id = request.args.get('slot_id')
    booking_status = request.args.get('status')
    # Validate filter parameters
    try:
        if exam_id is not None:
            exam_id = int(exam_id)
            if exam_id <= 0:
                raise ValueError
        if slot_id is not None:
            slot_id = int(slot_id)
            if slot_id <= 0:
                raise ValueError
    except ValueError:
        return jsonify(message='Invalid examination or slot ID'), 400
    if booking_status is not None:
        if booking_status not in ['Booked', 'Completed', 'Cancelled']:
            return jsonify(message='Invalid booking status'), 400
   # Retrieve examiner-specific bookings
    query = get_examiner_booking_query(examiner_id)
    # Apply examination filter
    if exam_id is not None:
        query = query.filter(GradeXSlot.exam_id == exam_id)
    # Apply slot filter
    if slot_id is not None:
        query = query.filter(GradeXBooking.slot_id == slot_id)
    # Apply booking status filter
    if booking_status is not None:
        query = query.filter(GradeXBooking.status == booking_status)
    # Sort bookings by examination schedule
    bookings = query.order_by(GradeXSlot.slot_date.asc(),GradeXSlot.slot_time.asc(),GradeXBooking.id.asc()).all()
    return jsonify([examiner_booking_to_dict(booking) for booking in bookings]), 200

# Get Individual Booking Details
@app.get('/api/examiner/bookings/<int:booking_id>')
@examiner_required
def get_examiner_booking_details(booking_id):
    examiner_id = int(get_jwt_identity())
    booking = get_examiner_booking(booking_id, examiner_id)
    if not booking:
        return jsonify(message='Booking not found'), 404
    return jsonify(examiner_booking_to_dict(booking)), 200

# Mark Student Examination as Completed
@app.patch('/api/examiner/bookings/<int:booking_id>/complete')
@examiner_required
def complete_examiner_booking(booking_id):
    examiner_id = int(get_jwt_identity())
    booking = get_examiner_booking(booking_id,examiner_id)
    if not booking:
        return jsonify(message='Booking not found'), 404
    # Validate examination completion permission
    allowed, completion_message = (check_booking_completion_permission(booking))
    if not allowed:
        return jsonify(message=completion_message), 409
    # Update booking status
    booking.status = 'Completed'
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to complete examination booking'), 409
    return jsonify(message='Student examination marked as completed',booking=examiner_booking_to_dict(booking)), 200

# Examiner Evaluation Management Helper Functions
def check_evaluation_permission(booking):
    if booking.status != 'Completed':
        return False, ('Student examination must be completed before evaluation')
    slot = db.session.get(GradeXSlot, booking.slot_id)
    if not slot:
        return False, 'Examination slot not found'
    exam = db.session.get(GradeXExam, slot.exam_id)
    if not exam:
        return False, 'Examination not found'
    if exam.results_published:
        return False, ('Results have been published. Evaluation is locked.')
    if exam.status not in ['Active', 'Completed']:
        return False, 'Examination is not eligible for evaluation'
    questions = GradeXQuestion.query.filter_by(exam_id=exam.id).all()
    if not questions:
        return False, 'Examination rubric is not available'
    total_marks = sum(question.marks for question in questions)
    total_weightage = sum(question.weightage for question in questions)
    if (total_marks != exam.max_marks or total_weightage != 100):
        return False, 'Examination rubric is incomplete'
    return True, 'Evaluation is allowed'

# Convert Evaluation into Dictionary
def evaluation_to_dict(evaluation):
    if not evaluation:
        return None
    examiner = db.session.get(GradeXUser,evaluation.examiner_id)
    return {
        'id': evaluation.id,
        'booking_id': evaluation.booking_id,
        'student_id': evaluation.student_id,
        'examiner_id': evaluation.examiner_id,
        'examiner_name': (examiner.name if examiner else ''),
        'total_marks': evaluation.total_marks,
        'remarks': evaluation.remarks,
        'evaluation_date': (evaluation.evaluation_date.isoformat() if evaluation.evaluation_date else None),
        'status': evaluation.status}

# Prepare Evaluation Form Data
def get_evaluation_form_data(booking):
    slot = db.session.get(GradeXSlot,booking.slot_id)
    exam = db.session.get(GradeXExam,slot.exam_id)
    questions = GradeXQuestion.query.filter_by(exam_id=exam.id).order_by(GradeXQuestion.id.asc()).all()
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
    existing_marks = GradeXMark.query.filter_by(booking_id=booking.id).all()
    # Map question IDs to awarded marks
    marks_map = {
        mark.question_id: mark.marks for mark in existing_marks}
    question_details = []
    for question in questions:
        question_details.append({
            'question_id': question.id,
            'question': question.question,
            'description': question.description,
            'max_marks': question.marks,
            'weightage': question.weightage,
            'awarded_marks': marks_map.get(question.id,None)})
    can_evaluate, evaluation_message = (check_evaluation_permission(booking))
    return {
        'booking': examiner_booking_to_dict(booking),
        'exam_id': exam.id,
        'exam_name': exam.exam_name,
        'max_marks': exam.max_marks,
        'total_questions': len(questions),
        'questions': question_details,
        'evaluation': evaluation_to_dict(evaluation),
        'can_evaluate': can_evaluate,
        'evaluation_message': evaluation_message,
        'results_published': exam.results_published}

# Validate Submitted Evaluation
def validate_evaluation(data, exam):
    if not isinstance(data, dict):
        return None, 'Invalid request data'
    submitted_marks = data.get('marks')
    remarks = data.get('remarks', '')
    # Validate marks list
    if not isinstance(submitted_marks, list):
        return None, 'Marks must be provided as a list'
    # Validate examiner remarks
    if not isinstance(remarks, str):
        return None, 'Invalid examiner remarks'
    remarks = remarks.strip()
    if len(remarks) > 2000:
        return None, 'Remarks cannot exceed 2000 characters'
    # Retrieve examination rubric
    questions = GradeXQuestion.query.filter_by(exam_id=exam.id).all()
    if not questions:
        return None, 'Examination rubric is not available'
    question_map = {question.id: question for question in questions}
    # Every question must be evaluated
    if len(submitted_marks) != len(questions):
        return None, 'Marks must be entered for every rubric question'
    validated_marks = []
    evaluated_question_ids = set()
    total_marks = 0
    for item in submitted_marks:
        if not isinstance(item, dict):
            return None, 'Invalid question marks data'
        question_id = item.get('question_id')
        awarded_marks = item.get('marks')
        # Validate question ID
        if type(question_id) is not int:
            return None, 'Invalid question ID'
        # Ensure question belongs to examination
        if question_id not in question_map:
            return None, ('Question does not belong to this examination')
        # Prevent duplicate questions
        if question_id in evaluated_question_ids:
            return None, 'Duplicate rubric question detected'
        # Validate awarded marks
        if type(awarded_marks) is not int:
            return None, 'Awarded marks must be integers'
        question = question_map[question_id]
        if awarded_marks < 0:
            return None, 'Awarded marks cannot be negative'
        if awarded_marks > question.marks:
            return None, (f'Marks for question {question_id} ' f'cannot exceed {question.marks}')
        evaluated_question_ids.add(question_id)
        validated_marks.append({'question_id': question_id,'marks': awarded_marks})
        total_marks += awarded_marks
    # Verify every rubric question was evaluated
    if evaluated_question_ids != set(question_map.keys()):
        return None, 'All rubric questions must be evaluated'
    # Validate final total
    if total_marks > exam.max_marks:
        return None, ('Total marks exceed examination maximum marks')
    return {'marks': validated_marks,'total_marks': total_marks,'remarks': remarks}, None

# Get Examiner Evaluation List
@app.get('/api/examiner/evaluations')
@examiner_required
def get_examiner_evaluations():
    examiner_id = int(get_jwt_identity())
    status = request.args.get('status')
    if status is not None:
        if status not in ['Pending', 'Evaluated']:
            return jsonify(message='Invalid evaluation status'), 400
    # Only completed bookings can be evaluated
    bookings = get_examiner_booking_query(examiner_id).filter(GradeXBooking.status == 'Completed').order_by(GradeXSlot.slot_date.desc(),GradeXSlot.slot_time.desc(),GradeXBooking.id.desc()).all()
    evaluations = []
    for booking in bookings:
        booking_data = examiner_booking_to_dict(booking)
        can_evaluate, evaluation_message = (check_evaluation_permission(booking))
        booking_data.update({'can_evaluate': can_evaluate,'evaluation_message': evaluation_message})
        if (status is not None and booking_data['evaluation_status'] != status):
            continue
        evaluations.append(booking_data)
    return jsonify(evaluations), 200

# Get Individual Evaluation Form
@app.get('/api/examiner/evaluations/<int:booking_id>')
@examiner_required
def get_examiner_evaluation_details(booking_id):
    examiner_id = int(get_jwt_identity())
    booking = get_examiner_booking(booking_id,examiner_id)
    if not booking:
        return jsonify(message='Booking not found'), 404
    if booking.status != 'Completed':
        return jsonify(message='Student examination is not completed'), 409
    return jsonify(get_evaluation_form_data(booking)), 200

# Submit New Student Evaluation
@app.post('/api/examiner/evaluations/<int:booking_id>')
@examiner_required
def submit_examiner_evaluation(booking_id):
    examiner_id = int(get_jwt_identity())
    booking = get_examiner_booking(booking_id,examiner_id)
    if not booking:
        return jsonify(message='Booking not found'), 404
    # Check evaluation permission
    allowed, permission_message = (check_evaluation_permission(booking))
    if not allowed:
        return jsonify(message=permission_message), 409
    # Prevent duplicate evaluations
    existing_evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
    if existing_evaluation:
        return jsonify(message='Evaluation already exists. Use update instead.'), 409
    # Retrieve examination
    slot = db.session.get(GradeXSlot,booking.slot_id)
    exam = db.session.get(GradeXExam,slot.exam_id)
    # Validate submitted marks
    data = request.get_json(silent=True)
    validated_data, error = validate_evaluation(data, exam)
    if error:
        return jsonify(message=error), 400
    try:
        # Store individual rubric marks
        for item in validated_data['marks']:
            mark = GradeXMark(booking_id=booking.id, question_id=item['question_id'], marks=item['marks'])
            db.session.add(mark)
        # Store evaluation summary
        evaluation = GradeXEvaluation(
            booking_id=booking.id,
            student_id=booking.user_id,
            examiner_id=examiner_id,
            total_marks=validated_data['total_marks'],
            remarks=validated_data['remarks'],
            status='Submitted')
        db.session.add(evaluation)
        # Save all records together
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to submit evaluation due to conflicting data'), 409
    return jsonify(message='Student evaluation submitted successfully',evaluation=evaluation_to_dict(evaluation)), 201

# Update Existing Student Evaluation
@app.put('/api/examiner/evaluations/<int:booking_id>')
@examiner_required
def update_examiner_evaluation(booking_id):
    examiner_id = int(get_jwt_identity())
    booking = get_examiner_booking(booking_id,examiner_id)
    if not booking:
        return jsonify(message='Booking not found'), 404
    # Check evaluation permission
    allowed, permission_message = (check_evaluation_permission(booking))
    if not allowed:
        return jsonify(message=permission_message), 409
    # Retrieve existing evaluation
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
    if not evaluation:
        return jsonify(message='Evaluation not found'), 404
    # Only the submitting examiner may edit it
    if evaluation.examiner_id != examiner_id:
        return jsonify(message='Evaluation belongs to another examiner'), 403
    slot = db.session.get(GradeXSlot,booking.slot_id)
    exam = db.session.get(GradeXExam,slot.exam_id)
    # Validate updated marks
    data = request.get_json(silent=True)
    validated_data, error = validate_evaluation(data,exam)
    if error:
        return jsonify(message=error), 400
    # Retrieve existing question marks
    existing_marks = GradeXMark.query.filter_by(booking_id=booking.id).all()
    marks_map = {mark.question_id: mark for mark in existing_marks}
    try:
        # Update individual marks
        for item in validated_data['marks']:
            existing_mark = marks_map.get(item['question_id'])
            if existing_mark:
                existing_mark.marks = item['marks']
            else:
                new_mark = GradeXMark(booking_id=booking.id,question_id=item['question_id'],marks=item['marks'])
                db.session.add(new_mark)
        # Update evaluation summary
        evaluation.total_marks = (validated_data['total_marks'])
        evaluation.remarks = (validated_data['remarks'])
        evaluation.evaluation_date = current_time()
        evaluation.status = 'Submitted'
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update evaluation'), 409
    return jsonify(message='Student evaluation updated successfully',evaluation=evaluation_to_dict(evaluation)), 200

# Examiner Examination History Helper Functions
def get_examiner_history_query(examiner_id):
    return get_examiner_booking_query(examiner_id).filter(GradeXBooking.status.in_(['Completed', 'Cancelled']))
# Convert Historical Booking into Dictionary
def examiner_history_to_dict(booking):
    history_data = examiner_booking_to_dict(booking)
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
    max_marks = history_data['max_marks']
    percentage = None
    if (evaluation and evaluation.status == 'Submitted' and max_marks > 0):
        percentage = round(evaluation.total_marks / max_marks * 100,2)
    history_data.update({
        'remarks': (evaluation.remarks if evaluation else ''),
        'evaluation_date': (evaluation.evaluation_date.isoformat() if evaluation and evaluation.evaluation_date else None),
        'percentage': percentage})
    return history_data

# Get Examiner Examination History
@app.get('/api/examiner/history')
@examiner_required
def get_examiner_history():
    examiner_id = int(get_jwt_identity())
    # Optional filters
    exam_id = request.args.get('exam_id')
    status = request.args.get('status')
    evaluation_status = request.args.get('evaluation_status')
    # Validate examination ID
    if exam_id is not None:
        try:
            exam_id = int(exam_id)
            if exam_id <= 0:
                raise ValueError
        except ValueError:
            return jsonify(message='Invalid examination ID'), 400
    # Validate booking status
    if status is not None:
        if status not in ['Completed','Cancelled']:
            return jsonify(message='Invalid history booking status'), 400
   # Validate evaluation status
    if evaluation_status is not None:
        if evaluation_status not in ['Pending','Evaluated', 'Not Applicable']:
            return jsonify(message='Invalid evaluation status'), 400
    # Retrieve historical records
    query = get_examiner_history_query(examiner_id)
    # Apply examination filter
    if exam_id is not None:
        query = query.filter(GradeXSlot.exam_id == exam_id)
    # Apply booking status filter
    if status is not None:
        query = query.filter(GradeXBooking.status == status)
    # Retrieve latest records first
    bookings = query.order_by(GradeXSlot.slot_date.desc(), GradeXSlot.slot_time.desc(), GradeXBooking.id.desc()).all()
    history = []
    for booking in bookings:
        record = examiner_history_to_dict(booking)
        # Apply evaluation status filter
        if (evaluation_status is not None and record['evaluation_status'] != evaluation_status):
            continue
        history.append(record)
    return jsonify(history), 200

# Get Examiner Historical Statistics
@app.get('/api/examiner/history/statistics')
@examiner_required
def get_examiner_history_statistics():
    examiner_id = int(get_jwt_identity())
    bookings = get_examiner_history_query(examiner_id).all()
    total_records = len(bookings)
    completed_bookings = 0
    cancelled_bookings = 0
    evaluated_bookings = 0
    pending_evaluations = 0
    published_results = 0
    unpublished_results = 0
    conducted_examinations = set()
    completed_student_ids = set()
    percentages = []
    for booking in bookings:
        if booking.status == 'Cancelled':
            cancelled_bookings += 1
            continue
        if booking.status != 'Completed':
            continue
        completed_bookings += 1
        completed_student_ids.add(booking.user_id)
        slot = db.session.get(GradeXSlot, booking.slot_id)
        exam = (db.session.get(GradeXExam, slot.exam_id) if slot else None)
        if exam:
            conducted_examinations.add(exam.id)
        evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
        if (evaluation and evaluation.status == 'Submitted'):
            evaluated_bookings += 1
            if exam and exam.results_published:
                published_results += 1
            else:
                unpublished_results += 1
            if exam and exam.max_marks > 0:
                percentage = (evaluation.total_marks /exam.max_marks * 100)
                percentages.append(percentage)
        else:
            pending_evaluations += 1
    # Calculate normalized performance statistics
    average_percentage = (round(sum(percentages) / len(percentages), 2) if percentages else None)
    highest_percentage = (round(max(percentages), 2) if percentages else None)
    lowest_percentage = (round(min(percentages), 2) if percentages else None)
    return jsonify({
        'total_records': total_records,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'evaluated_bookings': evaluated_bookings,
        'pending_evaluations': pending_evaluations,
        'published_results': published_results,
        'unpublished_results': unpublished_results,
        'conducted_examinations': len(conducted_examinations),
        'unique_completed_students': len(completed_student_ids),
        'average_percentage': average_percentage,
        'highest_percentage': highest_percentage,
        'lowest_percentage': lowest_percentage}), 200

# Get Individual Historical Booking Details
@app.get('/api/examiner/history/<int:booking_id>')
@examiner_required
def get_examiner_history_details(booking_id):
    examiner_id = int(get_jwt_identity())
    booking = get_examiner_booking(booking_id,examiner_id)
    if not booking:
        return jsonify(message='Historical booking not found'), 404
    # Only completed or cancelled records belong to history
    if booking.status not in ['Completed', 'Cancelled']:
        return jsonify(message='Booking is not a historical record'), 409
    history_data = examiner_history_to_dict(booking)
    evaluation_details = None
    # Retrieve detailed rubric marks for completed bookings
    if booking.status == 'Completed':
        evaluation_details = get_evaluation_form_data(booking)
        # History is strictly read-only
        evaluation_details['can_evaluate'] = False
        evaluation_details['evaluation_message'] = ('Historical records are read-only')
    return jsonify({'booking': history_data, 'evaluation_details': evaluation_details, 'read_only': True}), 200

# Examiner Profile Management Helper Functions
def examiner_profile_to_dict(user, profile):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'is_blocked': user.is_blocked,
        'department': profile.department,
        'phone': profile.phone or '',
        'address': profile.address or '',
        'past_experience': profile.past_experience or ''
    }

# Validate Examiner Profile Information
def validate_examiner_profile(data):
    if not isinstance(data, dict):
        return None, 'Invalid request data'
    allowed_fields = {'name', 'phone', 'address', 'past_experience'}
    # Prevent modification of administrator-controlled fields
    if set(data.keys()) - allowed_fields:
        return None, 'Request contains fields that cannot be modified'
    name = data.get('name')
    phone = data.get('phone')
    address = data.get('address')
    past_experience = data.get('past_experience', '')
    # Validate field types
    if not all(
        isinstance(value, str)
        for value in [name, phone, address, past_experience]):
        return None, 'Profile fields must contain valid text'
    # Remove unnecessary whitespace
    name = name.strip()
    phone = phone.strip()
    address = address.strip()
    past_experience = past_experience.strip()
    # Validate name
    if not name:
        return None, 'Full name is required'
    if len(name) > 50:
        return None, 'Name cannot exceed 50 characters'
    # Validate phone number
    if (len(phone) != 10 or not phone.isascii() or not phone.isdigit()):
        return None, 'Phone number must contain exactly 10 digits'
    # Validate address
    if not address:
        return None, 'Address is required'
    if len(address) > 250:
        return None, 'Address cannot exceed 250 characters'
    # Validate professional experience
    if len(past_experience) > 2000:
        return None, 'Past experience cannot exceed 2000 characters'
    return {'name': name, 'phone': phone, 'address': address, 'past_experience': past_experience}, None

# Get Examiner Profile
@app.get('/api/examiner/profile')
@examiner_required
def get_examiner_profile():
    examiner_id = int(get_jwt_identity())
    user = db.session.get(GradeXUser,examiner_id)
    profile = GradeXStaffProfile.query.filter_by(user_id=examiner_id).first()
    if not user or not profile:
        return jsonify(message='Examiner profile not found'), 404
    return jsonify(examiner_profile_to_dict(user, profile)), 200

# Update Examiner Profile
@app.put('/api/examiner/profile')
@examiner_required
def update_examiner_profile():
    examiner_id = int(get_jwt_identity())
    user = db.session.get(GradeXUser, examiner_id)
    profile = GradeXStaffProfile.query.filter_by(user_id=examiner_id).first()
    if not user or not profile:
        return jsonify(message='Examiner profile not found'), 404
    data = request.get_json(silent=True)
    validated_data, error = validate_examiner_profile(data)
    if error:
        return jsonify(message=error), 400
    # Update user information
    user.name = validated_data['name']
   # Update staff profile information
    profile.phone = validated_data['phone']
    profile.address = validated_data['address']
    profile.past_experience = validated_data['past_experience']
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to update examiner profile'), 409
    return jsonify({'message': 'Profile updated successfully','profile': examiner_profile_to_dict(user, profile)}), 200

# Change Examiner Password
@app.put('/api/examiner/profile/password')
@examiner_required
def change_examiner_password():
    examiner_id = int(get_jwt_identity())
    user = db.session.get(GradeXUser,examiner_id)
    if not user:
        return jsonify(message='Examiner account not found'), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(message='Invalid request data'), 400
    allowed_fields = {'current_password', 'new_password', 'confirm_password'}
    if set(data.keys()) - allowed_fields:
        return jsonify(message='Invalid password request fields'), 400
    current_password = data.get('current_password')
    new_password = data.get('new_password')
    confirm_password = data.get('confirm_password')
    # Validate password field types
    if not all(isinstance(value, str) for value in [current_password, new_password, confirm_password]):
        return jsonify(message='All password fields are required'), 400
   # Validate empty passwords
    if (not current_password.strip() or not new_password.strip() or not confirm_password.strip()):
        return jsonify(message='All password fields are required'), 400
    # Validate password length
    if any(len(value) > 128 for value in [current_password,new_password,confirm_password]):
        return jsonify(message='Password cannot exceed 128 characters'), 400
    # Verify current password
    if not check_password_hash(user.password,current_password):
        return jsonify(message='Current password is incorrect'), 400
    # Verify password confirmation
    if new_password != confirm_password:
        return jsonify(message='New password and confirmation do not match'), 400
    # Prevent reusing the current password
    if check_password_hash(user.password,new_password):
        return jsonify(message='New password must differ from the current password'), 400
    # Hash and save the new password
    user.password = generate_password_hash(new_password)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Unable to change password'), 409
    return jsonify({'message': 'Password changed successfully. Please log in again.'}), 200

# Student Authorization Decorator
def student_required(function):
    @wraps(function)
    @jwt_required()
    def wrapper(*args, **kwargs):
        try:
            student_id = int(get_jwt_identity())
        except (ValueError, TypeError):
            return jsonify(message='Invalid student identity'), 401
        user = db.session.get(GradeXUser,student_id)
        if (not user or user.role != 'student' or user.is_blocked):
            return jsonify(message='Student access required'), 403
        return function(*args, **kwargs)
    return wrapper

# Student Profile Serialization
def student_profile_to_dict(user, profile):
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'role': user.role,
        'is_blocked': user.is_blocked,
        'phone': (profile.phone or '' if profile else ''),
        'address': (profile.address or '' if profile else ''),
        'past_experience': (profile.past_experience or '' if profile else '')}

# Get Current Indian Standard Time
def student_current_ist():
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).replace(tzinfo=None)
# Get Student Available Examinations
def get_student_available_exam_query():
    now = student_current_ist()
    return (GradeXExam.query.join(GradeXCourse,GradeXExam.course_id == GradeXCourse.id)
        .join(GradeXUser,GradeXExam.examiner_id == GradeXUser.id)
        .filter(
            GradeXExam.status == 'Active',
            GradeXExam.booking_open.is_(True),
            GradeXExam.results_published.is_(False),
            GradeXExam.booking_start_time <= now,
            GradeXExam.booking_end_time > now,
            GradeXExam.exam_end_date >= now.date(),
            GradeXCourse.status == 'Active',
            GradeXUser.role == 'examiner',
            GradeXUser.is_blocked.is_(False)))
# Get Student Active Examination IDs
def get_student_booked_exam_ids(student_id):
    bookings = (db.session.query(GradeXSlot.exam_id).join(GradeXBooking,GradeXBooking.slot_id == GradeXSlot.id).filter(GradeXBooking.user_id == student_id,GradeXBooking.status.in_(['Booked','Completed'])).distinct().all())
    return {exam_id for (exam_id,) in bookings}
# Get Available Slots for Student
def get_student_bookable_slots(exam_id):
    now = student_current_ist()
    slots = GradeXSlot.query.filter_by(exam_id=exam_id,status='Available').order_by(GradeXSlot.slot_date,GradeXSlot.slot_time).all()
    available_slots = []
    for slot in slots:
        # Exclude past examination slots
        slot_start = datetime.combine(slot.slot_date,slot.slot_time)
        if slot_start <= now:
            continue
        # Verify assigned examiner account
        examiner = db.session.get(GradeXUser,slot.examiner_id)
        if (not examiner or examiner.role != 'examiner' or examiner.is_blocked):
            continue
        # Count occupied seats
        booked_count = GradeXBooking.query.filter(GradeXBooking.slot_id == slot.id,GradeXBooking.status.in_(['Booked', 'Completed'])).count()
        if booked_count < slot.capacity:
            available_slots.append(slot)
    return available_slots

# Serialize Student Dashboard Booking
def student_dashboard_booking_to_dict(booking):
    slot = db.session.get(GradeXSlot, booking.slot_id)
    exam = (db.session.get(GradeXExam,slot.exam_id) if slot else None)
    course = (db.session.get(GradeXCourse,exam.course_id)if exam else None)
    # Use reassigned examiner when available
    examiner_id = (booking.assigned_examiner_id if booking.assigned_examiner_id is not None else slot.examiner_id if slot else None)
    examiner = (db.session.get(GradeXUser, examiner_id)if examiner_id is not None else None)
    return {
        'id': booking.id,
        'exam_id': exam.id if exam else None,
        'exam_name': exam.exam_name if exam else '',
        'exam_type': exam.exam_type if exam else '',
        'course_name': course.course_name if course else '',
        'course_code': course.course_code if course else '',
        'slot_id': slot.id if slot else None,
        'slot_date': (slot.slot_date.isoformat() if slot else None),
        'slot_time': (slot.slot_time.isoformat() if slot else None),
        'end_time': (slot.end_time.isoformat() if slot else None),
        'examiner_name': examiner.name if examiner else '',
        'meeting_link': (slot.meeting_link if slot and booking.status == 'Booked' else ''),
        'booking_status': booking.status,
        'booking_date': (booking.booking_date.isoformat() if booking.booking_date else None),
        'results_published': (exam.results_published if exam else False)}
# Serialize Student Notification
def student_alert_to_dict(alert):
    return {
        'id': alert.id,
        'message': alert.message,
        'is_read': alert.is_read,
        'created_at': (alert.created_at.isoformat() if alert.created_at else None)}

# Student Dashboard API
@app.get('/api/student/dashboard')
@student_required
def get_student_dashboard():
    student_id = int(get_jwt_identity())
    now = student_current_ist()
    # Retrieve student account
    student = db.session.get(GradeXUser, student_id)
    profile = GradeXUserProfile.query.filter_by(user_id=student_id).first()
    # Retrieve all student bookings
    bookings = GradeXBooking.query.filter_by(user_id=student_id).all()
    total_bookings = len(bookings)
    active_bookings = 0
    completed_bookings = 0
    cancelled_bookings = 0
    upcoming_bookings = 0
    ongoing_bookings = 0
    awaiting_completion = 0
    published_results = 0
    pending_evaluations = 0
    unpublished_evaluations = 0
    upcoming_booking_details = []
    recent_result_details = []
    # Calculate Student Booking Statistics
    for booking in bookings:
        if booking.status == 'Cancelled':
            cancelled_bookings += 1
            continue
        slot = db.session.get(GradeXSlot, booking.slot_id)
        if not slot:
            continue
        exam = db.session.get(GradeXExam, slot.exam_id)
        if not exam:
            continue
        slot_start = datetime.combine(slot.slot_date,slot.slot_time)
        slot_end = datetime.combine(slot.slot_date,slot.end_time)
        # Active booking statistics
        if booking.status == 'Booked':
            active_bookings += 1
            if slot_start > now:
                upcoming_bookings += 1
                upcoming_booking_details.append(student_dashboard_booking_to_dict(booking))
            elif slot_start <= now < slot_end:
                ongoing_bookings += 1
            else:
                awaiting_completion += 1
        # Completed booking statistics
        elif booking.status == 'Completed':
            completed_bookings += 1
            evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id, status='Submitted').first()
            if not evaluation:
                pending_evaluations += 1
                continue
            # Never expose marks before publication
            if exam.results_published:
                published_results += 1
                percentage = (round(evaluation.total_marks /exam.max_marks * 100,2) if exam.max_marks > 0 else None)
                recent_result_details.append({
                    'booking_id': booking.id,
                    'exam_id': exam.id,
                    'exam_name': exam.exam_name,
                    'exam_date': slot.slot_date.isoformat(),
                    'total_marks': evaluation.total_marks,
                    'max_marks': exam.max_marks,
                    'percentage': percentage,
                    'evaluation_date': (evaluation.evaluation_date.isoformat() if evaluation.evaluation_date else None)})
            else:
                unpublished_evaluations += 1
   # Retrieve Available Examinations
    examinations = get_student_available_exam_query().all()
    booked_exam_ids = get_student_booked_exam_ids(student_id)
    available_examinations = 0
    available_slots = 0
    available_exam_details = []
    for exam in examinations:
        # Prevent showing already booked examinations
      # as new booking opportunities
        if exam.id in booked_exam_ids:
            continue
        slots = get_student_bookable_slots(exam.id)
        if not slots:
            continue
        available_examinations += 1
        available_slots += len(slots)
        course = db.session.get(GradeXCourse,exam.course_id)
        available_exam_details.append({
            'id': exam.id,
            'exam_name': exam.exam_name,
            'exam_type': exam.exam_type,
            'course_name': course.course_name if course else '',
            'course_code': course.course_code if course else '',
            'duration': exam.duration,
            'max_marks': exam.max_marks,
            'available_slots': len(slots),
            'booking_end_time': exam.booking_end_time.isoformat(),
            'exam_start_date': exam.exam_start_date.isoformat(),
            'exam_end_date': exam.exam_end_date.isoformat()})
    # Sort Dashboard Records
    upcoming_booking_details.sort(key=lambda booking: (booking['slot_date'], booking['slot_time']))
    available_exam_details.sort(key=lambda exam: exam['booking_end_time'])
    recent_result_details.sort(key=lambda result: (result['evaluation_date'] or ''),reverse=True)
    # Retrieve Student Notifications
    unread_notifications = GradeXAlert.query.filter_by(user_id=student_id, is_read=False).count()
    recent_alerts = GradeXAlert.query.filter_by(user_id=student_id).order_by(GradeXAlert.created_at.desc(), GradeXAlert.id.desc()).limit(5).all()
    recent_notifications = [student_alert_to_dict(alert) for alert in recent_alerts]
    # Return Student Dashboard Response
    return jsonify({
        'student': student_profile_to_dict(student, profile),
        'available_examinations': available_examinations,
        'available_slots': available_slots,
        'total_bookings': total_bookings,
        'active_bookings': active_bookings,
        'upcoming_bookings': upcoming_bookings,
        'ongoing_bookings': ongoing_bookings,
        'awaiting_completion': awaiting_completion,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'published_results': published_results,
        'pending_evaluations': pending_evaluations,
        'unpublished_evaluations': unpublished_evaluations,
        'unread_notifications': unread_notifications,
        'upcoming_booking_details': upcoming_booking_details[:5],
        'available_exam_details': available_exam_details[:5],
        'recent_result_details': recent_result_details[:5],
        'recent_notifications': recent_notifications}), 200

# Student Available Examinations
# Get examinations visible to students
def get_student_visible_exam_query():
    return (GradeXExam.query.join(GradeXCourse,GradeXExam.course_id == GradeXCourse.id)
        .join(GradeXUser,GradeXExam.examiner_id == GradeXUser.id)
        .filter(GradeXExam.status == 'Active',GradeXExam.results_published.is_(False),GradeXCourse.status == 'Active',GradeXUser.role == 'examiner',GradeXUser.is_blocked.is_(False)))
# Retrieve Existing Student Examination Booking
def get_student_exam_booking(student_id, exam_id):
    return (GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id)
        .filter(GradeXBooking.user_id == student_id,GradeXSlot.exam_id == exam_id,GradeXBooking.status.in_(['Booked','Completed'])).order_by(GradeXBooking.id.desc()).first())
# Calculate Available Seats
def get_slot_available_seats(slot):
    occupied_seats = GradeXBooking.query.filter(GradeXBooking.slot_id == slot.id,GradeXBooking.status.in_(['Booked', 'Completed'])).count()
    return max(slot.capacity - occupied_seats,0)
# Check Student Examination Booking Eligibility
def check_student_exam_eligibility(exam, student_id):
    now = student_current_ist()
    # Check existing booking
    existing_booking = get_student_exam_booking(student_id, exam.id)
    if existing_booking:
        if existing_booking.status == 'Completed':
            return (False, 'Completed', 'You have already completed this examination.')
        return (False, 'Already Booked', 'You have already booked this examination.')
    # Check examination status
    if exam.status != 'Active':
        return (False, 'Unavailable', 'This examination is not currently active.')
    # Check result publication
    if exam.results_published:
        return (False, 'Unavailable', 'Results have already been published.')
   # Check course status
    course = db.session.get(GradeXCourse, exam.course_id)
    if not course or course.status != 'Active':
        return (False, 'Unavailable', 'The associated course is not active.')
    # Check examiner account
    examiner = db.session.get(GradeXUser, exam.examiner_id)
    if (not examiner or examiner.role != 'examiner' or examiner.is_blocked):
        return (False, 'Unavailable', 'The assigned examiner is unavailable.')
    # Check examination period
    if now.date() > exam.exam_end_date:
        return (False, 'Booking Closed', 'The examination period has ended.')
    # Check booking start time
    if now < exam.booking_start_time:
        return (False, 'Not Yet Open', 'The booking period has not started.')
    # Check booking deadline
    if now >= exam.booking_end_time:
        return (False, 'Booking Closed', 'The booking deadline has passed.')
    # Check administrator booking control
    if not exam.booking_open:
        return (False, 'Booking Closed', 'Booking is currently closed by the administrator.')
    # Check rubric completeness
    questions = GradeXQuestion.query.filter_by(exam_id=exam.id).all()
    total_marks = sum(question.marks for question in questions)
    total_weightage = sum(question.weightage for question in questions)
    if (not questions or total_marks != exam.max_marks or total_weightage != 100):
        return (False, 'Unavailable', 'The examination configuration is incomplete.')
    # Check available slots
    available_slots = get_student_bookable_slots(exam.id)
    if not available_slots:
        return (False, 'No Available Slots', 'No bookable slots are currently available.')
    # All conditions satisfied
    return (True, 'Booking Open', 'You are eligible to book this examination.')
# Serialize Student Examination Information
def student_exam_to_dict(exam, student_id):
    course = db.session.get(GradeXCourse, exam.course_id)
    examiner = db.session.get(GradeXUser, exam.examiner_id)
    existing_booking = get_student_exam_booking(student_id, exam.id)
    can_book, booking_status, booking_message = (check_student_exam_eligibility(exam, student_id))
    # Retrieve total examination slots
    total_slots = GradeXSlot.query.filter_by(exam_id=exam.id).count()
    # Retrieve available future slots
    available_slots = get_student_bookable_slots(exam.id)
    # Calculate remaining seat capacity
    available_seats = sum(get_slot_available_seats(slot) for slot in available_slots)
    return {
        'id': exam.id,
        'exam_name': exam.exam_name,
        'exam_description': exam.exam_description,
        'exam_type': exam.exam_type,
        'duration': exam.duration,
        'max_marks': exam.max_marks,
        'course_id': exam.course_id,
        'course_code': (course.course_code if course else ''),
        'course_name': (course.course_name if course else ''),
        'examiner_id': exam.examiner_id,
        'examiner_name': (examiner.name if examiner else ''),
        'booking_start_time': (exam.booking_start_time.isoformat()),
        'booking_end_time': (exam.booking_end_time.isoformat()),
        'exam_start_date': (exam.exam_start_date.isoformat()),
        'exam_end_date': (exam.exam_end_date.isoformat()),
        'status': exam.status,
        'booking_open': exam.booking_open,
        'total_slots': total_slots,
        'available_slots': len(available_slots),
        'available_seats': available_seats,
        'already_booked': existing_booking is not None,
        'existing_booking_id': (existing_booking.id if existing_booking else None),
        'existing_booking_status': (existing_booking.status if existing_booking else None),
        'can_book': can_book,
        'booking_status': booking_status,
        'booking_message': booking_message}

# Student Available Examinations API
@app.get('/api/student/examinations')
@student_required
def get_student_examinations():
    student_id = int(get_jwt_identity())
    # Retrieve optional search and filter parameters
    search = request.args.get('search', '').strip()
    course_id = request.args.get('course_id', '').strip()
    exam_type = request.args.get('exam_type','').strip()
    booking_status = request.args.get('booking_status', '').strip()
    # Validate booking status filter
    valid_booking_statuses = ['Booking Open','Not Yet Open','Booking Closed','Already Booked','Completed','No Available Slots','Unavailable']
    if (booking_status and booking_status not in valid_booking_statuses):
        return jsonify(message='Invalid booking status filter'), 400
    # Base examination query
    query = get_student_visible_exam_query()
    # Search by examination or course
    if search:
        search_pattern = f'%{search}%'
        query = query.filter(
            db.or_(GradeXExam.exam_name.ilike(search_pattern),GradeXExam.exam_description.ilike(search_pattern),
                GradeXCourse.course_name.ilike(search_pattern),GradeXCourse.course_code.ilike(search_pattern)))
    # Filter by course
    if course_id:
        try:
            course_id = int(course_id)
            if course_id <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return jsonify(message='Invalid course ID'), 400
        query = query.filter(GradeXExam.course_id == course_id)
   # Filter by examination type
    if exam_type:
        query = query.filter(db.func.lower(GradeXExam.exam_type)== exam_type.lower())
    # Retrieve matching examinations
    examinations = query.order_by(GradeXExam.booking_end_time, GradeXExam.id).all()
    # Serialize examination information
    records = [student_exam_to_dict(exam, student_id) for exam in examinations]
    # Filter dynamically calculated booking status
    if booking_status:
        records = [record for record in records if record['booking_status'] == booking_status]
   # Display bookable examinations first
    records.sort(key=lambda record: (not record['can_book'], record['booking_end_time'], record['id']))
    return jsonify(records), 200

# Student Examination Filter Options API
@app.get('/api/student/examinations/filters')
@student_required
def get_student_examination_filters():
    examinations = (get_student_visible_exam_query().all())
    courses = {}
    exam_types = set()
    for exam in examinations:
        course = db.session.get(GradeXCourse, exam.course_id)
        if course:
            courses[course.id] = {
                'id': course.id,
                'course_code': course.course_code,
                'course_name': course.course_name}
        if exam.exam_type:
            exam_types.add(exam.exam_type)
    course_options = sorted(courses.values(), key=lambda course: course['course_name'].lower())
    examination_types = sorted(exam_types, key=str.lower)
    return jsonify({
        'courses': course_options,
        'exam_types': examination_types,
        'booking_statuses': ['Booking Open', 'Not Yet Open', 'Booking Closed', 'Already Booked','Completed', 'No Available Slots', 'Unavailable']}), 200

# Student Examination Details and Available Slots
# Retrieve examination visible to students
def get_student_visible_examination(exam_id):
    return (get_student_visible_exam_query().filter(GradeXExam.id == exam_id).first())
# Student Slot Booking Eligibility
def check_student_slot_eligibility(slot, exam, student_id, exam_eligibility=None):
    now = student_current_ist()
    # Verify slot belongs to the examination
    if slot.exam_id != exam.id:
        return (False, 'Unavailable', 'Invalid examination slot.')
    # Verify examination date
    if not (exam.exam_start_date <= slot.slot_date<= exam.exam_end_date):
        return (False, 'Unavailable', 'Slot is outside the examination period.')
    # Check whether slot has already started
    slot_start = datetime.combine(slot.slot_date, slot.slot_time)
    if slot_start <= now:
        return (False, 'Expired', 'This examination slot has already started.')
    # Verify examiner account
    examiner = db.session.get(GradeXUser, slot.examiner_id)
    if (not examiner or examiner.role != 'examiner' or examiner.is_blocked):
        return (False, 'Unavailable', 'The assigned examiner is unavailable.')
    # Check remaining seat capacity
    available_seats = get_slot_available_seats(slot)
    if available_seats <= 0:
        return (False, 'Full', 'All seats in this slot have been booked.')
    # Check slot status
    if slot.status != 'Available':
        return (False, 'Unavailable', 'This slot is not currently available.')
    # Check student examination eligibility
    if exam_eligibility is None:
        exam_eligibility = (check_student_exam_eligibility(exam, student_id))
    can_book_exam, booking_status, booking_message = (exam_eligibility)
    if not can_book_exam:
        return (False, 'Available', booking_message)
    # All booking conditions satisfied
    return (True, 'Available', 'You can book this examination slot.')
# Serialize Student Examination Slot
def student_slot_to_dict(slot, exam, student_id, exam_eligibility=None):
    examiner = db.session.get(GradeXUser, slot.examiner_id)
    available_seats = get_slot_available_seats(slot)
    occupied_seats = slot.capacity - available_seats
    can_book, slot_status, booking_message = (check_student_slot_eligibility(slot, exam, student_id, exam_eligibility))
    # Check whether student already booked this slot
    existing_booking = GradeXBooking.query.filter(GradeXBooking.slot_id == slot.id,GradeXBooking.user_id == student_id,GradeXBooking.status.in_(['Booked', 'Completed'])).first()
    return {
        'id': slot.id,
        'exam_id': slot.exam_id,
        'exam_name': exam.exam_name,
        'examiner_id': slot.examiner_id,
        'examiner_name': (examiner.name if examiner else ''),
        'slot_date': slot.slot_date.isoformat(),
        'slot_time': slot.slot_time.isoformat(),
        'end_time': slot.end_time.isoformat(),
        'duration': exam.duration,
        'capacity': slot.capacity,
        'booked_count': occupied_seats,
        'available_seats': available_seats,
        'status': slot_status,
        'can_book': can_book,
        'booking_message': booking_message,
        'is_my_booking': existing_booking is not None,
        'existing_booking_id': (existing_booking.id if existing_booking else None),
        'existing_booking_status': (existing_booking.status if existing_booking else None)}

# Retrieve Student Examination Details
@app.get('/api/student/examinations/<int:exam_id>')
@student_required
def get_student_examination_details(exam_id):
    student_id = int(get_jwt_identity())
    exam = get_student_visible_examination(exam_id)
    if not exam:
        return jsonify(message='Examination not found or unavailable'), 404
    # Retrieve existing examination information
    examination = student_exam_to_dict(exam, student_id)
    # Retrieve course information
    course = db.session.get(GradeXCourse,exam.course_id)
    # Retrieve examiner information
    examiner = db.session.get(GradeXUser,exam.examiner_id)
    examiner_profile = (GradeXStaffProfile.query.filter_by(user_id=exam.examiner_id).first())
    # Retrieve evaluation rubric
    questions = GradeXQuestion.query.filter_by(exam_id=exam.id).order_by(GradeXQuestion.id).all()
    # Display marks distribution without revealing
   # actual examination questions
    rubric = [{'criterion_number': index, 'marks': question.marks, 'weightage': question.weightage}for index, question in enumerate(questions, start=1)]
    total_rubric_marks = sum(question.marks for question in questions)
    total_rubric_weightage = sum(question.weightage for question in questions)
    rubric_complete = (bool(questions) and total_rubric_marks == exam.max_marks and total_rubric_weightage == 100)
    # Retrieve student-specific existing booking
    existing_booking = get_student_exam_booking(student_id, exam.id)
    existing_booking_details = (student_dashboard_booking_to_dict(existing_booking)if existing_booking else None)
    return jsonify({
        'examination': examination,
        'course': {
            'id': course.id if course else None,
            'course_code': (course.course_code if course else ''),
            'course_name': (course.course_name if course else ''),
            'course_description': (course.course_description if course else ''),
            'course_duration': (course.course_duration if course else None)},
        'examiner': {
            'id': examiner.id if examiner else None,
            'name': examiner.name if examiner else '',
            'department': (examiner_profile.department if examiner_profile else '')},
        'instructions': exam.exam_description or '',
        'rubric': rubric,
        'total_rubric_questions': len(questions),
        'total_rubric_marks': total_rubric_marks,
        'total_rubric_weightage': total_rubric_weightage,
        'rubric_complete': rubric_complete,
        'existing_booking': existing_booking_details}), 200

# Retrieve Student Examination Slots

# Retrieve Student Examination Slots
@app.get('/api/student/examinations/<int:exam_id>/slots')
@student_required
def get_student_examination_slots(exam_id):

    student_id = int(get_jwt_identity())

    exam = get_student_visible_examination(exam_id)

    if not exam:
        return jsonify(
            message='Examination not found or unavailable'
        ), 404

    # Retrieve optional filters
    slot_date = request.args.get(
        'slot_date', ''
    ).strip()

    status = request.args.get(
        'status', ''
    ).strip()

    valid_statuses = [
        'Available',
        'Full',
        'Expired',
        'Unavailable'
    ]

    if status and status not in valid_statuses:
        return jsonify(
            message='Invalid slot status filter'
        ), 400

    selected_date = None

    if slot_date:
        try:
            selected_date = date.fromisoformat(slot_date)

        except (ValueError, TypeError):
            return jsonify(
                message='Invalid slot date'
            ), 400

    # Retrieve cached schedule
    schedule = get_cached_slot_schedule(
        exam_id=exam.id
    )

    # Retrieve date filter options
    available_dates = sorted({
        item['slot_date']
        for item in schedule
    })

    # Retrieve current slot records
    slots = get_live_slots_from_schedule(
        schedule,
        exam_id=exam.id
    )

    # Apply date filter using current records
    if selected_date is not None:

        slots = [
            slot for slot in slots
            if slot.slot_date == selected_date
        ]

    # Always calculate current booking eligibility
    exam_eligibility = check_student_exam_eligibility(
        exam,
        student_id
    )

    can_book_exam, booking_status, booking_message = (
        exam_eligibility
    )

    # Serialize using current database information
    records = [
        student_slot_to_dict(
            slot,
            exam,
            student_id,
            exam_eligibility
        )
        for slot in slots
    ]

    # Calculate current slot statistics
    total_slots = len(records)

    available_slots = sum(
        1 for slot in records
        if slot['status'] == 'Available'
    )

    bookable_slots = sum(
        1 for slot in records
        if slot['can_book']
    )

    full_slots = sum(
        1 for slot in records
        if slot['status'] == 'Full'
    )

    expired_slots = sum(
        1 for slot in records
        if slot['status'] == 'Expired'
    )

    unavailable_slots = sum(
        1 for slot in records
        if slot['status'] == 'Unavailable'
    )

    total_available_seats = sum(
        slot['available_seats']
        for slot in records
        if slot['status'] == 'Available'
    )

    # Apply dynamic status filter
    if status:

        records = [
            slot for slot in records
            if slot['status'] == status
        ]

    return jsonify({

        'exam_id': exam.id,

        'exam_name': exam.exam_name,

        'duration': exam.duration,

        'exam_start_date':
            exam.exam_start_date.isoformat(),

        'exam_end_date':
            exam.exam_end_date.isoformat(),

        'booking_start_time':
            exam.booking_start_time.isoformat(),

        'booking_end_time':
            exam.booking_end_time.isoformat(),

        'can_book_exam': can_book_exam,

        'booking_status': booking_status,

        'booking_message': booking_message,

        'total_slots': total_slots,

        'available_slots': available_slots,

        'bookable_slots': bookable_slots,

        'full_slots': full_slots,

        'expired_slots': expired_slots,

        'unavailable_slots': unavailable_slots,

        'total_available_seats':
            total_available_seats,

        'available_dates': available_dates,

        'matching_slots': len(records),

        'slots': records

    }), 200


# Student Booking Management
# Start SQLite Write Transaction
def begin_booking_transaction():
    # End any read transaction created during
    # authentication before acquiring the write lock
    db.session.rollback()
    db.session.execute(text('BEGIN IMMEDIATE'))
# Retrieve Student-Owned Booking
def get_student_owned_booking(booking_id, student_id):
    return GradeXBooking.query.filter_by(id=booking_id, user_id=student_id).first()
# Update Slot Capacity Status
def update_slot_capacity_status(slot):
    # Ensure pending booking changes are included
    # in the occupied seat calculation
    db.session.flush()
    # Preserve Administrative Closure
    if slot.status == 'Closed':
        return 
    booked_count = GradeXBooking.query.filter(GradeXBooking.slot_id == slot.id, GradeXBooking.status.in_(['Booked', 'Completed'])).count()
    if booked_count >= slot.capacity:
        slot.status = 'Full'
    else:
        slot.status = 'Available'
# Create Student Notification
def create_student_booking_alert(student_id, message):
    alert = GradeXAlert(user_id=student_id, message=message, is_read=False)
    db.session.add(alert)
    return alert
# Check Booking Cancellation Permission
def check_student_cancellation_permission(booking):
    now = student_current_ist()
    if booking.status == 'Cancelled':
        return (False, 'This booking has already been cancelled.')
    if booking.status == 'Completed':
        return (False, 'Completed examinations cannot be cancelled.')
    if booking.status != 'Booked':
        return (False, 'This booking cannot be cancelled.')
    slot = db.session.get(GradeXSlot, booking.slot_id)
    if not slot:
        return (False, 'Examination slot is unavailable.')
    exam = db.session.get(GradeXExam, slot.exam_id)
    if not exam:
        return (False, 'Examination is unavailable.')
    if exam.results_published:
        return (False, 'Published examinations cannot be cancelled.')
    if exam.status == 'Completed':
        return (False, 'This examination has been completed.')
    if now >= exam.booking_end_time:
        return (False, 'The booking cancellation deadline has passed.')
    slot_start = datetime.combine(slot.slot_date, slot.slot_time)
    if now >= slot_start:
        return (False, 'The examination slot has already started.')
    existing_evaluation = (GradeXEvaluation.query.filter_by(booking_id=booking.id).first())
    if existing_evaluation:
        return (False, 'Evaluated bookings cannot be cancelled.')
    return (True, 'You can cancel this booking.')
# Calculate Student Booking Schedule Status
def get_student_booking_schedule_status(booking, slot):
    if booking.status == 'Cancelled':
        return 'Cancelled'
    if booking.status == 'Completed':
        return 'Completed'
    if booking.status != 'Booked' or not slot:
        return 'Unavailable'
    now = student_current_ist()
    slot_start = datetime.combine(slot.slot_date, slot.slot_time)
    slot_end = datetime.combine(slot.slot_date, slot.end_time)
    if now < slot_start:
        return 'Upcoming'
    if now < slot_end:
        return 'Ongoing'
    return 'Awaiting Completion'
# Serialize Student Booking Information
def student_booking_to_dict(booking):
    slot = db.session.get(GradeXSlot, booking.slot_id)
    exam = (db.session.get(GradeXExam, slot.exam_id)if slot else None)
    course = (db.session.get(GradeXCourse, exam.course_id)if exam else None)
    examiner_id = (booking.assigned_examiner_id or (slot.examiner_id if slot else None))
    examiner = (db.session.get(GradeXUser, examiner_id)if examiner_id else None)
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
    can_cancel, cancellation_message = (check_student_cancellation_permission(booking))
    schedule_status = (get_student_booking_schedule_status(booking,slot))
    results_published = bool(exam and exam.results_published)
    # Determine evaluation status without revealing
   # unpublished marks or examiner remarks
    if booking.status != 'Completed':
        evaluation_status = 'Not Applicable'
    elif not evaluation or evaluation.status != 'Submitted':
        evaluation_status = 'Pending Evaluation'
    elif results_published:
        evaluation_status = 'Published'
    else:
        evaluation_status = 'Awaiting Publication'
    # Meeting links are available only for
    # the student's own active booking
    meeting_link = ''
    if slot and booking.status == 'Booked':
        meeting_link = slot.meeting_link or ''
    return {
        'id': booking.id,
        'student_id': booking.user_id,
        'exam_id': exam.id if exam else None,
        'exam_name': exam.exam_name if exam else '',
        'exam_type': exam.exam_type if exam else '',
        'exam_description': (exam.exam_description if exam else ''),
        'course_id': course.id if course else None,
        'course_code': (course.course_code if course else ''),
        'course_name': (course.course_name if course else ''),
        'duration': exam.duration if exam else None,
        'max_marks': exam.max_marks if exam else None,
        'examiner_id': examiner_id,
        'examiner_name': (examiner.name if examiner else ''),
        'slot_id': booking.slot_id,
        'slot_date': (slot.slot_date.isoformat() if slot else None),
        'slot_time': (slot.slot_time.isoformat() if slot else None),
        'end_time': (slot.end_time.isoformat() if slot else None),
        'booking_date': (booking.booking_date.isoformat()),
        'booking_deadline': (exam.booking_end_time.isoformat() if exam else None),
        'booking_status': booking.status,
        'schedule_status': schedule_status,
        'evaluation_status': evaluation_status,
        'results_published': results_published,
        'meeting_link': meeting_link,
        'can_cancel': can_cancel,
        'cancellation_message': cancellation_message}

# Create Student Examination Booking
@app.post('/api/student/bookings')
@student_required
def create_student_booking():
    student_id = int(get_jwt_identity())
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(message='Invalid request'), 400
    slot_id = data.get('slot_id')
    if type(slot_id) is not int or slot_id <= 0:
        return jsonify(message='Valid slot ID is required'), 400
    try:
        # Acquire SQLite write lock before checking
        # duplicate bookings and remaining capacity
        begin_booking_transaction()
        # Recheck student account inside transaction
        student = db.session.get(GradeXUser, student_id)
        if (not student or student.role != 'student' or student.is_blocked):
            db.session.rollback()
            return jsonify(message='Student account is unavailable'), 403
        # Retrieve selected examination slot
        slot = db.session.get(GradeXSlot,slot_id)
        if not slot:
            db.session.rollback()
            return jsonify(message='Examination slot not found'), 404
        # Retrieve examination
        exam = get_student_visible_examination(slot.exam_id)
        if not exam:
            db.session.rollback()
            return jsonify(message='Examination is unavailable'), 404
        # Check examination-level booking eligibility
        exam_eligibility = (check_student_exam_eligibility(exam, student_id))
        can_book_exam, booking_status, booking_message = (exam_eligibility)
        if not can_book_exam:
            db.session.rollback()
            return jsonify(message=booking_message, booking_status=booking_status), 409
        # Check individual slot eligibility
        can_book_slot, slot_status, slot_message = (check_student_slot_eligibility(slot, exam, student_id, exam_eligibility))
        if not can_book_slot:
            db.session.rollback()
            return jsonify(message=slot_message, slot_status=slot_status), 409
        # Check whether this student previously
        # cancelled a booking for the same slot
        previous_booking = (GradeXBooking.query.filter_by(slot_id=slot.id,user_id=student_id).first())
        rebooked = False
        if previous_booking:
            if previous_booking.status != 'Cancelled':
                db.session.rollback()
                return jsonify(message='A booking already exists for this slot'), 409
            # Reuse cancelled booking because the
           # database has a unique slot-user constraint
            booking = previous_booking
            booking.status = 'Booked'
            booking.booking_date = current_time()
            booking.assigned_examiner_id = (slot.examiner_id)
            rebooked = True
        else:
            booking = GradeXBooking(slot_id=slot.id,user_id=student_id,booking_date=current_time(),status='Booked',assigned_examiner_id=slot.examiner_id)
            db.session.add(booking)
        # Save pending changes within transaction
        db.session.flush()
        # Update slot availability
        update_slot_capacity_status(slot)
        # Generate confirmation notification
        notification_message = (f'Booking confirmed for {exam.exam_name} ' f'on {slot.slot_date.strftime("%d/%m/%Y")} ' f'at {slot.slot_time.strftime("%H:%M")} IST. ' f'Booking ID: {booking.id}.')
        create_student_booking_alert(student_id, notification_message)
        # Prepare response before committing
        booking_details = student_booking_to_dict(booking)
        # Commit booking, slot and notification together
        db.session.commit()
        return jsonify({'message': 'Examination slot booked successfully', 'booking': booking_details, 'rebooked': rebooked}), 200 if rebooked else 201
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Booking conflict. Please refresh and try again.'), 409
    except OperationalError as error:
        db.session.rollback()
        app.logger.exception('Database error while creating booking')
        if 'locked' in str(error.orig).lower():
            return jsonify(message='Booking system is busy. Please try again.'), 503
        return jsonify(message='Unable to complete booking'), 500
    except Exception:
        db.session.rollback()
        app.logger.exception('Unexpected booking creation error')
        return jsonify(message='Unable to complete booking'), 500

# Retrieve Student Bookings
@app.get('/api/student/bookings')
@student_required
def get_student_bookings():
    student_id = int(get_jwt_identity())
    search = request.args.get('search','').strip()
    booking_status = request.args.get('booking_status','').strip()
    schedule_status = request.args.get('schedule_status','').strip()
    valid_booking_statuses = ['Booked', 'Completed', 'Cancelled']
    valid_schedule_statuses = ['Upcoming', 'Ongoing', 'Awaiting Completion', 'Completed', 'Cancelled', 'Unavailable']
    if (booking_status and booking_status not in valid_booking_statuses):
        return jsonify(message='Invalid booking status filter'), 400
    if (schedule_status and schedule_status not in valid_schedule_statuses):
        return jsonify(message='Invalid schedule status filter'), 400
    # Retrieve only the authenticated student's bookings
    query = GradeXBooking.query.filter_by(user_id=student_id)
    if search:
        search_pattern = f'%{search}%'
        query = (query.join(GradeXSlot, GradeXBooking.slot_id == GradeXSlot.id).join(GradeXExam, GradeXSlot.exam_id == GradeXExam.id)
            .join(GradeXCourse, GradeXExam.course_id == GradeXCourse.id).filter(db.or_(GradeXExam.exam_name.ilike(search_pattern),
                    GradeXCourse.course_name.ilike(search_pattern),GradeXCourse.course_code.ilike(search_pattern))))
    bookings = query.order_by(GradeXBooking.booking_date.desc(), GradeXBooking.id.desc()).all()
    records = [student_booking_to_dict(booking) for booking in bookings]
    # Calculate statistics before status filters
    statistics = {
        'total_bookings': len(records),
        'active_bookings': sum(record['booking_status'] == 'Booked' for record in records),
        'upcoming_bookings': sum(record['schedule_status'] == 'Upcoming' for record in records),
        'ongoing_bookings': sum(record['schedule_status'] == 'Ongoing' for record in records),
        'awaiting_completion': sum(record['schedule_status'] == 'Awaiting Completion' for record in records),
        'completed_bookings': sum(record['booking_status'] == 'Completed' for record in records),
        'cancelled_bookings': sum(record['booking_status'] == 'Cancelled' for record in records),
        'cancellable_bookings': sum(record['can_cancel'] for record in records)}
    # Apply booking status filter
    if booking_status:
        records = [record for record in records if record['booking_status'] == booking_status]
    # Apply schedule status filter
    if schedule_status:
        records = [record for record in records if record['schedule_status'] == schedule_status]
    return jsonify({'statistics': statistics, 'matching_bookings': len(records), 'bookings': records}), 200

# Retrieve Individual Student Booking
@app.get('/api/student/bookings/<int:booking_id>')
@student_required
def get_student_booking_details(booking_id):
    student_id = int(get_jwt_identity())
    booking = get_student_owned_booking(booking_id, student_id)
    if not booking:
        return jsonify(message='Booking not found'), 404
    return jsonify(student_booking_to_dict(booking)), 200

# Cancel Student Examination Booking
@app.patch('/api/student/bookings/<int:booking_id>/cancel')
@student_required
def cancel_student_booking(booking_id):
    student_id = int(get_jwt_identity())
    try:
        # Prevent concurrent cancellation and booking
       # operations from changing the same capacity
        begin_booking_transaction()
        student = db.session.get(GradeXUser, student_id)
        if (not student or student.role != 'student' or student.is_blocked):
            db.session.rollback()
            return jsonify(message='Student account is unavailable'), 403
        booking = get_student_owned_booking(booking_id, student_id)
        if not booking:
            db.session.rollback()
            return jsonify(message='Booking not found'), 404
        can_cancel, cancellation_message = (check_student_cancellation_permission(booking))
        if not can_cancel:
            db.session.rollback()
            return jsonify(message=cancellation_message), 409
        slot = db.session.get(GradeXSlot, booking.slot_id)
        exam = db.session.get(GradeXExam, slot.exam_id)
        # Preserve booking record instead of deleting it
        booking.status = 'Cancelled'
        db.session.flush()
        # Restore slot capacity
        update_slot_capacity_status(slot)
        # Generate cancellation notification
        notification_message = (f'Your booking for {exam.exam_name} ' f'on {slot.slot_date.strftime("%d/%m/%Y")} ' f'at {slot.slot_time.strftime("%H:%M")} IST ' f'has been cancelled. ' f'Booking ID: {booking.id}.')
        create_student_booking_alert(student_id,notification_message)
        booking_details = student_booking_to_dict(booking)
        # Commit cancellation, slot and alert together
        db.session.commit()
        return jsonify({'message': 'Booking cancelled successfully', 'booking': booking_details}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify(message='Cancellation conflict. Please try again.'), 409
    except OperationalError as error:
        db.session.rollback()
        app.logger.exception('Database error while cancelling booking')
        if 'locked' in str(error.orig).lower():
            return jsonify(message='Booking system is busy. Please try again.'), 503
        return jsonify(message='Unable to cancel booking'), 500
    except Exception:
        db.session.rollback()
        app.logger.exception('Unexpected booking cancellation error')
        return jsonify(message='Unable to cancel booking'), 500



# STUDENT RESULTS MANAGEMENT
# Retrieve Completed Student Bookings
def get_student_result_query(student_id):
    return (GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id)
        .join(GradeXExam,GradeXSlot.exam_id == GradeXExam.id)
        .filter(GradeXBooking.user_id == student_id,GradeXBooking.status == 'Completed'))
# Retrieve Published Student Results
def get_student_published_result_query(student_id):
    return (get_student_result_query(student_id)
        .join(GradeXEvaluation, GradeXEvaluation.booking_id == GradeXBooking.id)
        .filter(GradeXExam.results_published.is_(True), GradeXEvaluation.status == 'Submitted', GradeXEvaluation.student_id == student_id))
# Calculate Result Percentage
def calculate_student_result_percentage(total_marks, max_marks):
    if max_marks <= 0:
        return 0.0
    return round((total_marks / max_marks) * 100, 2)
# Convert Published Result into Dictionary
def student_result_to_dict(booking):
    slot = db.session.get(GradeXSlot, booking.slot_id)
    exam = db.session.get(GradeXExam, slot.exam_id)
    course = db.session.get(GradeXCourse, exam.course_id)
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id, student_id=booking.user_id, status='Submitted').first()
    # Never serialize unpublished marks
    if not exam.results_published or not evaluation:
        return None
    examiner = db.session.get(GradeXUser, evaluation.examiner_id)
    percentage = calculate_student_result_percentage(evaluation.total_marks, exam.max_marks)
    return {
        'booking_id': booking.id,
        'exam_id': exam.id,
        'exam_name': exam.exam_name,
        'exam_type': exam.exam_type,
        'course_id': course.id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'examiner_id': evaluation.examiner_id,
        'examiner_name': (examiner.name if examiner else 'Unavailable'),
        'exam_date': slot.slot_date.isoformat(),
        'slot_time': slot.slot_time.isoformat(),
        'end_time': slot.end_time.isoformat(),
        'duration': exam.duration,
        'total_marks': evaluation.total_marks,
        'max_marks': exam.max_marks,
        'percentage': percentage,
        'remarks': evaluation.remarks or '',
        'evaluation_date': (evaluation.evaluation_date.isoformat() if evaluation.evaluation_date else None),
        'booking_status': booking.status,
        'evaluation_status': 'Published',
        'results_published': True}

# GET ALL PUBLISHED STUDENT RESULTS
@app.route('/api/student/results', methods=['GET'])
@student_required
def get_student_results():
    student_id = int(get_jwt_identity())
    search = request.args.get('search', '').strip()
    course_id = request.args.get('course_id', '').strip()
    exam_type = request.args.get('exam_type','').strip()
    query = get_student_published_result_query(student_id).join(GradeXCourse,GradeXExam.course_id == GradeXCourse.id)
    # Search Examination or Course
    if search:
        search_value = f'%{search}%'
        query = query.filter(GradeXExam.exam_name.ilike(search_value) | GradeXCourse.course_name.ilike(search_value) | GradeXCourse.course_code.ilike(search_value))
    # Filter by Course
    if course_id:
        if not course_id.isdigit() or int(course_id) <= 0:
            return jsonify({'message': 'Invalid course ID.'}), 400
        query = query.filter(GradeXExam.course_id == int(course_id))
    # Filter by Examination Type
    if exam_type:
        query = query.filter(GradeXExam.exam_type.ilike(exam_type))
    bookings = query.order_by(GradeXEvaluation.evaluation_date.desc(), GradeXBooking.id.desc()).all()
    results = []
    for booking in bookings:
        result = student_result_to_dict(booking)
        if result is not None:
            results.append(result)
    return jsonify(results), 200

# GET STUDENT RESULT STATISTICS
@app.route('/api/student/results/statistics', methods=['GET'])
@student_required
def get_student_result_statistics():
    student_id = int(get_jwt_identity())
    completed_bookings = get_student_result_query(student_id).all()
    published_results = []
    pending_evaluations = 0
    unpublished_results = 0
    for booking in completed_bookings:
        slot = db.session.get(GradeXSlot, booking.slot_id)
        exam = db.session.get(GradeXExam,slot.exam_id)
        evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id, student_id=student_id, status='Submitted').first()
        # Examiner Has Not Completed Evaluation
        if not evaluation:
            pending_evaluations += 1
            continue
       # Evaluation Completed but Not Published
        if not exam.results_published:
            unpublished_results += 1
            continue
        result = student_result_to_dict(booking)
        if result is not None:
            published_results.append(result)
    # Calculate Published Performance Only
    percentages = [result['percentage'] for result in published_results]
    total_marks_obtained = sum(result['total_marks'] for result in published_results)
    total_max_marks = sum(result['max_marks'] for result in published_results)
    average_percentage = (round(sum(percentages) / len(percentages), 2) if percentages else None)
    overall_percentage = (
        calculate_student_result_percentage(total_marks_obtained, total_max_marks) if total_max_marks > 0 else None)
    highest_percentage = (max(percentages)if percentages else None)
    lowest_percentage = (min(percentages) if percentages else None)
    total_courses = len({result['course_id'] for result in published_results})
    return jsonify({
        'total_completed_examinations': len(completed_bookings),
        'published_results': len(published_results),
        'pending_evaluations': pending_evaluations,
        'unpublished_results': unpublished_results,
        'total_courses': total_courses,
        'total_marks_obtained': total_marks_obtained,
        'total_max_marks': total_max_marks,
        'average_percentage': average_percentage,
        'overall_percentage': overall_percentage,
        'highest_percentage': highest_percentage,
        'lowest_percentage': lowest_percentage}), 200

# GET RESULT FILTER OPTIONS
@app.route('/api/student/results/filters',methods=['GET'])
@student_required
def get_student_result_filters():
    student_id = int(get_jwt_identity())
    bookings = get_student_published_result_query(student_id).all()
    courses = {}
    exam_types = set()
    for booking in bookings:
        slot = db.session.get(GradeXSlot,booking.slot_id)
        exam = db.session.get(GradeXExam,slot.exam_id)
        course = db.session.get(GradeXCourse,exam.course_id)
        courses[course.id] = {'id': course.id, 'course_code': course.course_code, 'course_name': course.course_name}
        exam_types.add(exam.exam_type)
    course_list = sorted(courses.values(),key=lambda course: course['course_name'].lower())
    return jsonify({'courses': course_list,'exam_types': sorted(exam_types)}), 200

# GET PENDING STUDENT RESULTS
@app.route('/api/student/results/pending',methods=['GET'])
@student_required
def get_student_pending_results():
    student_id = int(get_jwt_identity())
    bookings = get_student_result_query(student_id).order_by(GradeXSlot.slot_date.desc(),GradeXSlot.slot_time.desc()).all()
    pending_results = []
    for booking in bookings:
        slot = db.session.get(GradeXSlot,booking.slot_id)
        exam = db.session.get(GradeXExam,slot.exam_id)
        course = db.session.get(GradeXCourse,exam.course_id)
        evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id, student_id=student_id, status='Submitted').first()
        if evaluation and exam.results_published:
            continue
        if not evaluation:
            evaluation_status = 'Pending Evaluation'
            message = ('Your examination is completed. ' 'The examiner has not submitted the evaluation.')
        else:
            evaluation_status = 'Awaiting Publication'
            message = ('Your evaluation is completed. ' 'Results will be available after publication.')
        examiner_id = (booking.assigned_examiner_id or slot.examiner_id)
        examiner = db.session.get(GradeXUser, examiner_id)
        # Do not include marks, percentage or remarks
        pending_results.append({
            'booking_id': booking.id,
            'exam_id': exam.id,
            'exam_name': exam.exam_name,
            'exam_type': exam.exam_type,
            'course_id': course.id,
            'course_code': course.course_code,
            'course_name': course.course_name,
            'examiner_name': (examiner.name if examiner else 'Unavailable'),
            'exam_date': slot.slot_date.isoformat(),
            'booking_status': booking.status,
            'evaluation_status': evaluation_status,
            'message': message,
            'result_available': False})
    return jsonify(pending_results), 200

# GET INDIVIDUAL PUBLISHED RESULT
@app.route('/api/student/results/<int:booking_id>', methods=['GET'])
@student_required
def get_student_result_details(booking_id):
    student_id = int(get_jwt_identity())
    # Verify Booking Ownership
    booking = GradeXBooking.query.filter_by(id=booking_id, user_id=student_id).first()
    if not booking:
        return jsonify({'message': 'Result not found.'}), 404
    # Verify Examination Completion
    if booking.status != 'Completed':
        return jsonify({'message': ('Results are available only for ' 'completed examinations.')}), 409
    slot = db.session.get(GradeXSlot, booking.slot_id)
    exam = db.session.get(GradeXExam, slot.exam_id)
    # Verify Evaluation
    evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id, student_id=student_id, status='Submitted').first()
    if not evaluation:
        return jsonify({'message': 'Evaluation is still pending.'}), 409
    # Verify Publication
    if not exam.results_published:
        return jsonify({'message': ('Results have not been published yet.')}), 409
    result = student_result_to_dict(booking)
    # Retrieve Examination Rubric
    questions = GradeXQuestion.query.filter_by(exam_id=exam.id).order_by(GradeXQuestion.id.asc()).all()
    # Retrieve Marks Awarded to Student
    marks = GradeXMark.query.filter_by(booking_id=booking.id).all()
    marks_by_question = {mark.question_id: mark.marks for mark in marks}
    rubric_results = []
    for question in questions:
        awarded_marks = marks_by_question.get(question.id)
        percentage = (calculate_student_result_percentage(awarded_marks, question.marks) if awarded_marks is not None else None)
        rubric_results.append({
            'question_id': question.id,
            'question': question.question,
            'description': question.description or '',
            'max_marks': question.marks,
            'weightage': question.weightage,
            'awarded_marks': awarded_marks,
            'percentage': percentage})
    return jsonify({
        'result': result,
        'rubric_results': rubric_results,
        'total_questions': len(questions),
        'evaluated_questions': sum(1 for question in rubric_results if question['awarded_marks'] is not None),'read_only': True}), 200

# STUDENT EXAMINATION HISTORY MANAGEMENT
# Retrieve Student Examination History
def get_student_history_query(student_id):
    return (GradeXBooking.query.join(GradeXSlot,GradeXBooking.slot_id == GradeXSlot.id)
        .join(GradeXExam,GradeXSlot.exam_id == GradeXExam.id).join(GradeXCourse, GradeXExam.course_id == GradeXCourse.id)
        .filter(GradeXBooking.user_id == student_id, GradeXBooking.status.in_(['Completed', 'Cancelled'])))
# Convert History Record into Dictionary
def student_history_to_dict(booking):
    # Reuse Existing Student Booking Serializer
    record = student_booking_to_dict(booking)
    slot = db.session.get(GradeXSlot, booking.slot_id)
    exam = db.session.get(GradeXExam, slot.exam_id)
    evaluation = None
    if booking.status == 'Completed':
        evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id, student_id=booking.user_id, status='Submitted').first()
    # Check Whether Results Can Be Displayed
    result_available = (booking.status == 'Completed' and evaluation is not None and exam.results_published)
    # Default Result Information
    record.update({
        'result_available': bool(result_available),
        'total_marks': None,
        'percentage': None,
        'remarks': None,
        'evaluation_date': None,
        'read_only': True})
    # History Records Cannot Be Modified
    record['can_cancel'] = False
    record['meeting_link'] = ''
    record['cancellation_message'] = ('Historical records cannot be modified.')
    # Cancelled Booking
    if booking.status == 'Cancelled':
        record['evaluation_status'] = 'Not Applicable'
        return record
    # Pending Evaluation
    if not evaluation:
        record['evaluation_status'] = 'Pending Evaluation'
        return record
    # Evaluation Submitted but Not Published
    if not exam.results_published:
        record['evaluation_status'] = 'Awaiting Publication'
        return record
    # Published Result
    examiner = db.session.get(GradeXUser,evaluation.examiner_id)
    record.update({
        'evaluation_status': 'Published',
        'total_marks': evaluation.total_marks,
        'max_marks': exam.max_marks,
        'percentage': calculate_student_result_percentage(evaluation.total_marks,exam.max_marks),
        'remarks': evaluation.remarks or '',
        'evaluation_date': (evaluation.evaluation_date.isoformat() if evaluation.evaluation_date else None),
        'examiner_id': evaluation.examiner_id,
        'examiner_name': (examiner.name if examiner else 'Unavailable')})
    return record

# GET STUDENT EXAMINATION HISTORY
@app.route('/api/student/history',methods=['GET'])
@student_required
def get_student_history():
    student_id = int(get_jwt_identity())
    # Retrieve Search and Filter Parameters
    search = request.args.get('search','').strip()
    course_id = request.args.get('course_id','').strip()
    exam_type = request.args.get('exam_type','').strip()
    booking_status = request.args.get('booking_status','').strip()
    evaluation_status = request.args.get('evaluation_status','').strip()
    start_date = request.args.get('start_date','').strip()
    end_date = request.args.get('end_date','').strip()
    # Validate Booking Status
    valid_booking_statuses = ['Completed', 'Cancelled']
    if (booking_status and booking_status not in valid_booking_statuses):
        return jsonify({'message': 'Invalid booking status.'}), 400
    # Validate Evaluation Status
    valid_evaluation_statuses = ['Pending Evaluation', 'Awaiting Publication', 'Published', 'Not Applicable']
    if (evaluation_status and evaluation_status not in valid_evaluation_statuses):
        return jsonify({'message': 'Invalid evaluation status.'}), 400
    # Validate Course ID
    if course_id:
        if not course_id.isascii() or not course_id.isdigit():
            return jsonify({'message': 'Invalid course ID.'}), 400
        if int(course_id) <= 0:
            return jsonify({'message': 'Invalid course ID.'}), 400
    # Validate Date Range
    parsed_start_date = None
    parsed_end_date = None
    try:
        if start_date:
            parsed_start_date = date.fromisoformat(start_date)
        if end_date:
            parsed_end_date = date.fromisoformat(end_date)
    except ValueError:
        return jsonify({'message': ('Invalid date format. ' 'Use YYYY-MM-DD.')}), 400
    if (parsed_start_date and parsed_end_date and parsed_start_date > parsed_end_date):
        return jsonify({'message': ('Start date cannot be later than end date.')}), 400
    # Retrieve Student History Query
    query = get_student_history_query(student_id)
    # Search by Examination or Course
    if search:
        search_value = f'%{search}%'
        query = query.filter(GradeXExam.exam_name.ilike(search_value) | GradeXCourse.course_name.ilike(search_value) | GradeXCourse.course_code.ilike(search_value))
    # Filter by Course
    if course_id:
        query = query.filter(GradeXExam.course_id == int(course_id))
    # Filter by Examination Type
    if exam_type:
        query = query.filter(GradeXExam.exam_type.ilike(exam_type))
    # Filter by Booking Status
    if booking_status:
        query = query.filter(GradeXBooking.status == booking_status)
    # Filter by Examination Start Date
    if parsed_start_date:
        query = query.filter(GradeXSlot.slot_date >= parsed_start_date)
    # Filter by Examination End Date
    if parsed_end_date:
        query = query.filter(GradeXSlot.slot_date <= parsed_end_date)
    # Retrieve Records in Reverse Chronological Order
    bookings = query.order_by(GradeXSlot.slot_date.desc(), GradeXSlot.slot_time.desc(), GradeXBooking.id.desc()).all()
    history = []
    for booking in bookings:
        record = student_history_to_dict(booking)
        # Filter by Derived Evaluation Status
        if (evaluation_status and record['evaluation_status'] != evaluation_status):
            continue
        history.append(record)
    return jsonify({'matching_records': len(history),'history': history}), 200

# GET STUDENT HISTORY STATISTICS
@app.route('/api/student/history/statistics',methods=['GET'])
@student_required
def get_student_history_statistics():
    student_id = int(get_jwt_identity())
    bookings = get_student_history_query(student_id).all()
    history = [student_history_to_dict(booking) for booking in bookings]
    completed_bookings = [record for record in history if record['booking_status'] == 'Completed']
    cancelled_bookings = [record for record in history if record['booking_status'] == 'Cancelled']
    pending_evaluations = [record for record in completed_bookings if record['evaluation_status'] == 'Pending Evaluation']
    unpublished_results = [record for record in completed_bookings if record['evaluation_status'] == 'Awaiting Publication']
    published_results = [record for record in completed_bookings if record['result_available']]
    # Calculate Published Performance Statistics
    percentages = [record['percentage'] for record in published_results if record['percentage'] is not None]
    total_marks_obtained = sum(record['total_marks'] for record in published_results)
    total_max_marks = sum(record['max_marks'] for record in published_results)
    average_percentage = (round(sum(percentages) / len(percentages), 2)if percentages else None)
    highest_percentage = (max(percentages) if percentages else None)
    lowest_percentage = (min(percentages) if percentages else None)
    overall_percentage = (calculate_student_result_percentage(total_marks_obtained, total_max_marks) if total_max_marks > 0 else None)
    # Count Unique Examinations
    total_examinations = len({record['exam_id'] for record in history})
    # Count Courses with Historical Records
    total_courses = len({record['course_id'] for record in history})
    # Count Unique Completed Examinations
    unique_completed_examinations = len({record['exam_id'] for record in completed_bookings})
    # Retrieve Most Recent Completed Examination
    last_completed_date = max((record['slot_date'] for record in completed_bookings if record['slot_date']),default=None)
    return jsonify({
        'total_records': len(history),
        'completed_bookings': len(completed_bookings),
        'cancelled_bookings': len(cancelled_bookings),
        'pending_evaluations': len(pending_evaluations),
        'unpublished_results': len(unpublished_results),
        'published_results': len(published_results),
        'total_examinations': total_examinations,
        'unique_completed_examinations': (unique_completed_examinations),
        'total_courses': total_courses,
        'total_marks_obtained': total_marks_obtained,
        'total_max_marks': total_max_marks,
        'average_percentage': average_percentage,
        'overall_percentage': overall_percentage,
        'highest_percentage': highest_percentage,
        'lowest_percentage': lowest_percentage,
        'last_completed_date': last_completed_date}), 200

# GET STUDENT HISTORY FILTER OPTIONS
@app.route('/api/student/history/filters',methods=['GET'])
@student_required
def get_student_history_filters():
    student_id = int(get_jwt_identity())
    bookings = get_student_history_query(student_id).all()
    courses = {}
    exam_types = set()
    examination_dates = []
    for booking in bookings:
        slot = db.session.get(GradeXSlot,booking.slot_id)
        exam = db.session.get(GradeXExam,slot.exam_id)
        course = db.session.get(GradeXCourse,exam.course_id)
        # Collect Unique Courses
        courses[course.id] = {'id': course.id,'course_code': course.course_code,'course_name': course.course_name}
       # Collect Unique Examination Types
        exam_types.add(exam.exam_type)
        # Collect Examination Dates
        examination_dates.append(slot.slot_date)
    course_list = sorted(courses.values(),key=lambda course: course['course_name'].lower())
    return jsonify({
        'courses': course_list,
        'exam_types': sorted(exam_types),
        'booking_statuses': ['Completed', 'Cancelled'],
        'evaluation_statuses': ['Pending Evaluation', 'Awaiting Publication', 'Published', 'Not Applicable'],
        'earliest_exam_date': (min(examination_dates).isoformat() if examination_dates else None),
        'latest_exam_date': (max(examination_dates).isoformat() if examination_dates else None)}), 200

# GET INDIVIDUAL STUDENT HISTORY RECORD
@app.route('/api/student/history/<int:booking_id>', methods=['GET'])
@student_required
def get_student_history_details(booking_id):
    student_id = int(get_jwt_identity())
    # Verify Ownership and Historical Booking Status
    booking = get_student_history_query(student_id).filter(GradeXBooking.id == booking_id).first()
    if not booking:
        return jsonify({'message': 'Examination history record not found.'}), 404
    # Retrieve History Information
    record = student_history_to_dict(booking)
    result_details = None
    rubric_results = []
   # Retrieve Detailed Marks Only for Published Results
    if record['result_available']:
        slot = db.session.get(GradeXSlot, booking.slot_id)
        exam = db.session.get(GradeXExam,slot.exam_id)
        result_details = student_result_to_dict(booking)
        # Retrieve Rubric Questions
        questions = GradeXQuestion.query.filter_by(exam_id=exam.id).order_by(GradeXQuestion.id.asc()).all()
        # Retrieve Awarded Marks
        marks = GradeXMark.query.filter_by(booking_id=booking.id).all()
        marks_by_question = {mark.question_id: mark.marks for mark in marks}
        for question in questions:
            awarded_marks = marks_by_question.get(question.id)
            percentage = (calculate_student_result_percentage(awarded_marks, question.marks)if awarded_marks is not None else None)
            rubric_results.append({
                'question_id': question.id,
                'question': question.question,
                'description': question.description or '',
                'max_marks': question.marks,
                'weightage': question.weightage,
                'awarded_marks': awarded_marks,
                'percentage': percentage})
    # Return Read-Only Historical Information
    return jsonify({
        'history_record': record,
        'result_details': result_details,
        'rubric_results': rubric_results,
        'total_questions': len(rubric_results),
        'evaluated_questions': sum(1 for question in rubric_results if question['awarded_marks'] is not None),'read_only': True}), 200


# STUDENT NOTIFICATION MANAGEMENT
# Retrieve Notifications Belonging to a Student
def get_student_notification_query(student_id):
    return GradeXAlert.query.filter_by(user_id=student_id)
# Retrieve Individual Student Notification
def get_student_owned_notification(notification_id, student_id):
    return GradeXAlert.query.filter_by(id=notification_id, user_id=student_id).first()
# Calculate Notification Statistics
def calculate_student_notification_statistics(student_id):
    query = get_student_notification_query(student_id)
    total_notifications = query.count()
    unread_notifications = query.filter(GradeXAlert.is_read.is_(False)).count()
    read_notifications = query.filter(GradeXAlert.is_read.is_(True)).count()
    return {'total_notifications': total_notifications, 'read_notifications': read_notifications, 'unread_notifications': unread_notifications}

# GET STUDENT NOTIFICATIONS
@app.route('/api/student/notifications',methods=['GET'])
@student_required
def get_student_notifications():
    student_id = int(get_jwt_identity())
    # Retrieve Search and Filter Parameters
    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip().lower()
    # Validate Notification Status
    valid_statuses = ['', 'all', 'read', 'unread']
    if status not in valid_statuses:
        return jsonify({'message': 'Invalid notification status.'}), 400
    # Retrieve Student Notifications
    query = get_student_notification_query(student_id)
    # Search Notification Messages
    if search:
        query = query.filter(GradeXAlert.message.ilike(f'%{search}%'))
    # Filter Read Notifications
    if status == 'read':
        query = query.filter(GradeXAlert.is_read.is_(True))
    # Filter Unread Notifications
    elif status == 'unread':
        query = query.filter(GradeXAlert.is_read.is_(False))
    # Retrieve Latest Notifications First
    notifications = query.order_by(GradeXAlert.created_at.desc(), GradeXAlert.id.desc()).all()
    # Convert Notifications into Dictionaries
    notification_list = [student_alert_to_dict(notification) for notification in notifications]
    # Retrieve Overall Notification Statistics
    statistics = calculate_student_notification_statistics(student_id)
    return jsonify({'statistics': statistics, 'matching_notifications': len(notification_list), 'notifications': notification_list}), 200

# GET STUDENT NOTIFICATION STATISTICS
@app.route('/api/student/notifications/statistics',methods=['GET'])
@student_required
def get_student_notification_statistics():
    student_id = int(get_jwt_identity())
    statistics = calculate_student_notification_statistics(student_id)
    return jsonify(statistics), 200

# GET INDIVIDUAL STUDENT NOTIFICATION
@app.route('/api/student/notifications/<int:notification_id>',methods=['GET'])
@student_required
def get_student_notification_details(notification_id):
    student_id = int(get_jwt_identity())
    # Verify Notification Ownership
    notification = get_student_owned_notification(notification_id,student_id)
    if not notification:
        return jsonify({'message': 'Notification not found.'}), 404
    return jsonify(student_alert_to_dict(notification)), 200

# MARK INDIVIDUAL NOTIFICATION AS READ
@app.route('/api/student/notifications/<int:notification_id>/read',methods=['PATCH'])
@student_required
def mark_student_notification_as_read(notification_id):
    student_id = int(get_jwt_identity())
    # Verify Notification Ownership
    notification = get_student_owned_notification(notification_id,student_id)
    if not notification:
        return jsonify({'message': 'Notification not found.'}), 404
    try:
        # Check Whether Notification Is Already Read
        already_read = notification.is_read
        # Update Notification Status
        notification.is_read = True
        db.session.flush()
        notification_data = student_alert_to_dict(notification)
        statistics = calculate_student_notification_statistics(student_id)
        # Save Changes
        db.session.commit()
        message = ('Notification is already marked as read.' if already_read else 'Notification marked as read successfully.')
        return jsonify({'message': message, 'notification': notification_data, 'statistics': statistics}), 200
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to mark notification as read.')
        return jsonify({'message': 'Unable to update notification.'}), 500

# MARK ALL STUDENT NOTIFICATIONS AS READ
@app.route('/api/student/notifications/read-all', methods=['PATCH'])
@student_required
def mark_all_student_notifications_as_read():
    student_id = int(get_jwt_identity())
    try:
       # Update Only Unread Notifications
       # Belonging to the Current Student
        updated_count = GradeXAlert.query.filter(GradeXAlert.user_id == student_id,GradeXAlert.is_read.is_(False)).update({GradeXAlert.is_read: True},synchronize_session=False)
        statistics = calculate_student_notification_statistics(student_id)
        # Save Changes
        db.session.commit()
        message = ('All notifications are already marked as read.' if updated_count == 0 else 'All notifications marked as read successfully.')
        return jsonify({'message': message, 'updated_count': updated_count, 'statistics': statistics}), 200
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to mark all notifications as read.')
        return jsonify({'message': 'Unable to update notifications.'}), 500

# DELETE INDIVIDUAL STUDENT NOTIFICATION
@app.route('/api/student/notifications/<int:notification_id>',methods=['DELETE'])
@student_required
def delete_student_notification(notification_id):
    student_id = int(get_jwt_identity())
    # Verify Notification Ownership
    notification = get_student_owned_notification(notification_id, student_id)
    if not notification:
        return jsonify({'message': 'Notification not found.'}), 404
    try:
        # Delete Notification
        db.session.delete(notification)
        db.session.flush()
        statistics = calculate_student_notification_statistics(student_id)
        # Save Changes
        db.session.commit()
        return jsonify({'message': 'Notification deleted successfully.', 'deleted_notification_id': notification_id, 'statistics': statistics}), 200
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to delete notification.')
        return jsonify({'message': 'Unable to delete notification.'}), 500

# STUDENT PROFILE MANAGEMENT
# Validate Student Profile Information
def validate_student_profile(data):
    if not isinstance(data, dict):
        return None, 'Invalid profile information.'
    # Allow Only Editable Fields
    allowed_fields = {'name', 'phone', 'address', 'past_experience'}
    if set(data.keys()) - allowed_fields:
        return None, 'Protected account fields cannot be modified.'
    # Retrieve Profile Information
    name = data.get('name', '')
    phone = data.get('phone', '')
    address = data.get('address', '')
    past_experience = data.get('past_experience', '')
    # Validate Data Types
    if not all(isinstance(value, str) for value in [name, phone, address, past_experience]):
        return None, 'Profile fields must contain text.'
    # Remove Unnecessary Spaces
    name = name.strip()
    phone = phone.strip()
    address = address.strip()
    past_experience = past_experience.strip()
    # Validate Name
    if not name:
        return None, 'Name is required.'
    if len(name) > 50:
        return None, 'Name cannot exceed 50 characters.'
    # Validate Phone Number
    if (len(phone) != 10 or not phone.isascii() or not phone.isdigit()):
        return None, 'Phone number must contain exactly 10 digits.'
    # Validate Address
    if not address:
        return None, 'Address is required.'
    if len(address) > 250:
        return None, 'Address cannot exceed 250 characters.'
    # Validate Past Experience
    if len(past_experience) > 2000:
        return None, 'Past experience cannot exceed 2000 characters.'
    # Return Validated Profile Information
    return {'name': name, 'phone': phone, 'address': address, 'past_experience': past_experience}, None

# GET STUDENT PROFILE
@app.route('/api/student/profile', methods=['GET'])
@student_required
def get_student_profile():
    student_id = int(get_jwt_identity())
    # Retrieve Student Account
    student = db.session.get(GradeXUser, student_id)
    # Retrieve Student Profile
    profile = GradeXUserProfile.query.filter_by(user_id=student_id).first()
    # Reuse Existing Student Profile Serializer
    return jsonify(student_profile_to_dict(student, profile)), 200

# UPDATE STUDENT PROFILE
@app.route('/api/student/profile', methods=['PUT'])
@student_required
def update_student_profile():
    student_id = int(get_jwt_identity())
    # Retrieve Request Data
    data = request.get_json(silent=True)
    # Validate Profile Information
    validated_data, error = validate_student_profile(data)
    if error:
        return jsonify({'message': error}), 400
    try:
        # Retrieve Student Account
        student = db.session.get(GradeXUser, student_id)
        # Retrieve Student Profile
        profile = GradeXUserProfile.query.filter_by(user_id=student_id).first()
        # Create Profile If Missing
        if not profile:
            profile = GradeXUserProfile(user_id=student_id, phone=validated_data['phone'], address=validated_data['address'], past_experience=validated_data['past_experience'])
            db.session.add(profile)
        else:
            # Update Existing Profile
            profile.phone = validated_data['phone']
            profile.address = validated_data['address']
            profile.past_experience = (validated_data['past_experience'])
        # Update Student Name
        student.name = validated_data['name']
        # Flush Database Changes
        db.session.flush()
       # Prepare Updated Profile Information
        profile_data = student_profile_to_dict(student, profile)
        # Save Changes
        db.session.commit()
        return jsonify({'message': 'Profile updated successfully.', 'profile': profile_data}), 200
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to update student profile.')
        return jsonify({'message': 'Unable to update profile.'}), 500

# CHANGE STUDENT PASSWORD
@app.route('/api/student/profile/password',methods=['PUT'])
@student_required
def change_student_password():
    student_id = int(get_jwt_identity())
    # Retrieve Request Data
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'message': 'Invalid password information.'}), 400
    # Allow Only Password Fields
    allowed_fields = {'current_password', 'new_password', 'confirm_password'}
    if set(data.keys()) - allowed_fields:
        return jsonify({'message': 'Invalid password fields.'}), 400
    # Retrieve Password Information
    current_password = data.get('current_password','')
    new_password = data.get('new_password','')
    confirm_password = data.get('confirm_password','')
    # Validate Data Types
    if not all(isinstance(password, str) for password in [current_password, new_password, confirm_password]):
        return jsonify({'message': 'Passwords must contain text.'}), 400
   # Validate Required Fields
    if (not current_password.strip() or not new_password.strip() or not confirm_password.strip()):
        return jsonify({'message': 'All password fields are required.'}), 400
    # Validate Password Length
    if any(len(password) > 128 for password in [current_password, new_password, confirm_password]):
        return jsonify({'message': 'Password cannot exceed 128 characters.'}), 400
    # Validate Password Confirmation
    if new_password != confirm_password:
        return jsonify({'message': 'New password and confirmation do not match.'}), 400
    # Retrieve Student Account
    student = db.session.get(GradeXUser, student_id)
    # Verify Current Password
    if not check_password_hash(student.password, current_password):
        return jsonify({'message': 'Current password is incorrect.'}), 400
    # Prevent Reusing Current Password
    if check_password_hash(student.password,new_password):
        return jsonify({'message': 'New password must differ from current password.'}), 400
    try:
        # Generate Secure Password Hash
        student.password = generate_password_hash(new_password)
        # Save Updated Password
        db.session.commit()
        return jsonify({'message': ('Password changed successfully. ' 'Please log in again.')}), 200
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to change student password.')
        return jsonify({'message': 'Unable to change password.'}), 500

# ADMIN SLOT MANAGEMENT
# Calculate Slot Status
def get_admin_slot_status(slot):
    if slot.status == 'Closed':
        return 'Closed'
    slot_start = datetime.combine(slot.slot_date, slot.slot_time)
    if slot_start <= student_current_ist():
        return 'Expired'
    if get_slot_available_seats(slot) == 0:
        return 'Full'
    return 'Available'

# Check Slot Deletion Permission
def check_admin_slot_deletion(slot):
    exam = db.session.get(GradeXExam, slot.exam_id)
    if not exam:
        return False, 'Examination not found.'
    if exam.results_published or exam.status == 'Completed':
        return False, 'Completed examination slots cannot be deleted.'
    if exam.booking_open:
        return False, 'Close examination booking before deleting slots.'
    slot_start = datetime.combine(slot.slot_date, slot.slot_time)
    if slot_start <= student_current_ist():
        return False, 'Expired slots cannot be deleted.'
    existing_booking = GradeXBooking.query.filter_by(slot_id=slot.id).first()
    if existing_booking:
        return False, 'Slot contains booking history and cannot be deleted.'
    return True, 'Slot can be deleted.'

# Check Slot Status Modification Permission
def check_admin_slot_status_permission(slot):
    exam = db.session.get(GradeXExam, slot.exam_id)
    if not exam:
        return False, 'Examination not found.'
    if exam.results_published or exam.status == 'Completed':
        return False, 'Completed examination slots cannot be modified.'
    slot_start = datetime.combine(slot.slot_date, slot.slot_time)
    if slot_start <= student_current_ist():
        return False, 'Expired slots cannot be modified.'
    return True, 'Slot availability can be modified.'

# Convert Admin Slot into Dictionary
def admin_slot_to_dict(slot):
    exam = db.session.get(GradeXExam, slot.exam_id)
    examiner = db.session.get(GradeXUser, slot.examiner_id)
    course = (db.session.get(GradeXCourse, exam.course_id) if exam else None)
    booked_count = GradeXBooking.query.filter(GradeXBooking.slot_id == slot.id,GradeXBooking.status.in_(['Booked', 'Completed'])).count()
    completed_bookings = GradeXBooking.query.filter_by(slot_id=slot.id, status='Completed').count()
    cancelled_bookings = GradeXBooking.query.filter_by(slot_id=slot.id, status='Cancelled').count()
    available_seats = max(slot.capacity - booked_count,0)
    occupancy_percentage = round((booked_count / slot.capacity) * 100, 2) if slot.capacity > 0 else 0
    can_delete, deletion_message = (check_admin_slot_deletion(slot))
    can_change_status, status_message = (check_admin_slot_status_permission(slot))
    return {
        'id': slot.id,
        'exam_id': slot.exam_id,
        'exam_name': exam.exam_name if exam else '',
        'exam_type': exam.exam_type if exam else '',
        'exam_status': exam.status if exam else '',
        'course_id': course.id if course else None,
        'course_code': course.course_code if course else '',
        'course_name': course.course_name if course else '',
        'examiner_id': slot.examiner_id,
        'examiner_name': examiner.name if examiner else '',
        'examiner_email': examiner.email if examiner else '',
        'slot_date': slot.slot_date.isoformat(),
        'slot_time': slot.slot_time.strftime('%H:%M'),
        'end_time': slot.end_time.strftime('%H:%M'),
        'duration': exam.duration if exam else 0,
        'capacity': slot.capacity,
        'booked_count': booked_count,
        'available_seats': available_seats,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'occupancy_percentage': occupancy_percentage,
        'meeting_link': slot.meeting_link or '',
        'status': get_admin_slot_status(slot),
        'stored_status': slot.status,
        'booking_open': exam.booking_open if exam else False,
        'results_published': (exam.results_published if exam else False),
        'can_delete': can_delete,
        'deletion_message': deletion_message,
        'can_change_status': can_change_status,
        'status_message': status_message}
# GET ALL ADMIN SLOTS
@app.route('/api/admin/slots', methods=['GET'])
@admin_required
def get_admin_slots():
    search = request.args.get('search', '').strip()
    exam_id = request.args.get('exam_id', '').strip()
    examiner_id = request.args.get('examiner_id', '').strip()
    status = request.args.get('status', '').strip()
    slot_date = request.args.get('slot_date', '').strip()
    query = GradeXSlot.query.join(GradeXExam,GradeXSlot.exam_id == GradeXExam.id).join(GradeXCourse,GradeXExam.course_id == GradeXCourse.id).join(GradeXUser, GradeXSlot.examiner_id == GradeXUser.id)
    # Search by Exam, Course or Examiner
    if search:
        search_value = f'%{search}%'
        query = query.filter(db.or_(GradeXExam.exam_name.ilike(search_value), GradeXCourse.course_name.ilike(search_value),GradeXCourse.course_code.ilike(search_value), GradeXUser.name.ilike(search_value)))
    # Filter by Examination
    if exam_id:
        if not exam_id.isascii() or not exam_id.isdigit():
            return jsonify({'message': 'Invalid examination ID.'}), 400
        if int(exam_id) <= 0:
            return jsonify({'message': 'Invalid examination ID.'}), 400
        query = query.filter(GradeXSlot.exam_id == int(exam_id))
    # Filter by Examiner
    if examiner_id:
        if not examiner_id.isascii() or not examiner_id.isdigit():
            return jsonify({'message': 'Invalid examiner ID.'}), 400
        if int(examiner_id) <= 0:
            return jsonify({'message': 'Invalid examiner ID.'}), 400
        query = query.filter(GradeXSlot.examiner_id == int(examiner_id))
    # Filter by Slot Date
    if slot_date:
        try:
            selected_date = date.fromisoformat(slot_date)
        except ValueError:
            return jsonify({'message': 'Invalid slot date.'}), 400
        query = query.filter(GradeXSlot.slot_date == selected_date)
    # Validate Status
    allowed_statuses = ['Available', 'Full', 'Closed', 'Expired']
    if status and status not in allowed_statuses:
        return jsonify({'message': 'Invalid slot status.'}), 400
    slots = query.order_by(GradeXSlot.slot_date.asc(), GradeXSlot.slot_time.asc(), GradeXSlot.id.asc()).all()
    slot_data = [admin_slot_to_dict(slot) for slot in slots]
    # Filter Dynamically Calculated Status
    if status:
        slot_data = [slot for slot in slot_data if slot['status'] == status]
    return jsonify({'matching_slots': len(slot_data), 'slots': slot_data}), 200

# GET ADMIN SLOT STATISTICS
@app.route('/api/admin/slots/statistics', methods=['GET'])
@admin_required
def get_admin_slot_statistics():
    slots = GradeXSlot.query.all()
    slot_data = [admin_slot_to_dict(slot) for slot in slots]
    total_capacity = sum(slot['capacity'] for slot in slot_data)
    total_booked_seats = sum(slot['booked_count'] for slot in slot_data)
    total_available_seats = sum(slot['available_seats'] for slot in slot_data if slot['status'] == 'Available')
    occupancy_percentage = round((total_booked_seats / total_capacity) * 100,  2) if total_capacity > 0 else 0
    return jsonify({
        'total_slots': len(slot_data),
        'available_slots': sum(slot['status'] == 'Available' for slot in slot_data),
        'full_slots': sum(slot['status'] == 'Full' for slot in slot_data),
        'closed_slots': sum(slot['status'] == 'Closed' for slot in slot_data),
        'expired_slots': sum(slot['status'] == 'Expired' for slot in slot_data),
        'total_capacity': total_capacity,
        'total_booked_seats': total_booked_seats,
        'total_available_seats': total_available_seats,
        'total_completed_bookings': sum(slot['completed_bookings'] for slot in slot_data),
        'total_cancelled_bookings': sum(slot['cancelled_bookings'] for slot in slot_data),'occupancy_percentage': occupancy_percentage}), 200

# GET SLOT FILTER OPTIONS
@app.route('/api/admin/slots/filters', methods=['GET'])
@admin_required
def get_admin_slot_filters():
    examinations = GradeXExam.query.order_by(GradeXExam.exam_name.asc()).all()
    examiners = GradeXUser.query.filter_by(role='examiner').order_by(GradeXUser.name.asc()).all()
    return jsonify({'examinations': [{'id': exam.id, 'exam_name': exam.exam_name} for exam in examinations],
        'examiners': [{'id': examiner.id, 'name': examiner.name} for examiner in examiners],
        'statuses': ['Available', 'Full', 'Closed', 'Expired']}), 200

# GET INDIVIDUAL SLOT DETAILS
@app.route('/api/admin/slots/<int:slot_id>', methods=['GET'])
@admin_required
def get_admin_slot_details(slot_id):
    slot = db.session.get(GradeXSlot, slot_id)
    if not slot:
        return jsonify({'message': 'Slot not found.'}), 404
    return jsonify(admin_slot_to_dict(slot)), 200

# GET STUDENTS BOOKED FOR A SLOT
@app.route('/api/admin/slots/<int:slot_id>/bookings',methods=['GET'])
@admin_required
def get_admin_slot_bookings(slot_id):
    slot = db.session.get(GradeXSlot, slot_id)
    if not slot:
        return jsonify({'message': 'Slot not found.'}), 404
    bookings = GradeXBooking.query.filter_by(slot_id=slot_id).order_by(GradeXBooking.booking_date.desc()).all()
    booking_data = []
    for booking in bookings:
        student = db.session.get(GradeXUser, booking.user_id)
        profile = GradeXUserProfile.query.filter_by(user_id=booking.user_id).first()
        effective_examiner_id = (booking.assigned_examiner_id if booking.assigned_examiner_id is not None else slot.examiner_id)
        examiner = db.session.get(GradeXUser, effective_examiner_id)
        evaluation = GradeXEvaluation.query.filter_by(booking_id=booking.id).first()
        if booking.status == 'Cancelled':
            evaluation_status = 'Not Applicable'
        elif evaluation and evaluation.status == 'Submitted':
            evaluation_status = 'Evaluated'
        elif booking.status == 'Completed':
            evaluation_status = 'Pending Evaluation'
        else:
            evaluation_status = 'Not Applicable'
        booking_data.append({
            'booking_id': booking.id,
            'student_id': booking.user_id,
            'student_name': student.name if student else '',
            'student_email': student.email if student else '',
            'student_phone': profile.phone if profile else '',
            'student_is_blocked': (student.is_blocked if student else False),
            'examiner_id': effective_examiner_id,
            'examiner_name': examiner.name if examiner else '',
            'booking_date': booking.booking_date.isoformat(),
            'booking_status': booking.status,
            'evaluation_status': evaluation_status})
    return jsonify({'slot': admin_slot_to_dict(slot), 'total_records': len(booking_data), 'bookings': booking_data}), 200

# CLOSE OR REOPEN SLOT
@app.route('/api/admin/slots/<int:slot_id>/status',methods=['PATCH'])
@admin_required
def update_admin_slot_status(slot_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({'message': 'Invalid request data.'}), 400
    if set(data.keys()) != {'action'}:
        return jsonify({'message': 'Only the action field is permitted.'}), 400
    action = data.get('action')
    if action not in ['close', 'reopen']:
        return jsonify({'message': 'Action must be close or reopen.'}), 400
    try:
        # Prevent Conflicting Booking Operations
        begin_booking_transaction()
        slot = db.session.get(GradeXSlot,slot_id)
        if not slot:
            db.session.rollback()
            return jsonify({'message': 'Slot not found.'}), 404
        allowed, message = (check_admin_slot_status_permission(slot))
        if not allowed:
            db.session.rollback()
            return jsonify({'message': message}), 409
        if action == 'close':
            if slot.status == 'Closed':
                db.session.rollback()
                return jsonify({'message': 'Slot is already closed.'}), 409
            slot.status = 'Closed'
            message = 'Slot closed successfully.'
        else:
            if slot.status != 'Closed':
                db.session.rollback()
                return jsonify({'message': 'Only closed slots can be reopened.'}), 409
            if get_slot_available_seats(slot) == 0:
                slot.status = 'Full'
            else:
                slot.status = 'Available'
            message = 'Slot reopened successfully.'
        db.session.flush()
        slot_data = admin_slot_to_dict(slot)
        db.session.commit()
        return jsonify({'message': message, 'slot': slot_data}), 200
    except OperationalError:
        db.session.rollback()
        app.logger.exception('Database error while updating slot status.')
        return jsonify({'message': 'Database temporarily unavailable. Please try again.'}), 503
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to update slot status.')
        return jsonify({'message': 'Unable to update slot status.'}), 500

# DELETE UNUSED SLOT
@app.route('/api/admin/slots/<int:slot_id>',methods=['DELETE'])
@admin_required
def delete_admin_slot(slot_id):
    try:
        begin_booking_transaction()
        slot = db.session.get(GradeXSlot,slot_id)
        if not slot:
            db.session.rollback()
            return jsonify({'message': 'Slot not found.'}), 404
        allowed, message = check_admin_slot_deletion(slot)
        if not allowed:
            db.session.rollback()
            return jsonify({'message': message}), 409
        db.session.delete(slot)
        db.session.commit()
        return jsonify({'message': 'Slot deleted successfully.'}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Slot contains associated records and cannot be deleted.'}), 409
    except OperationalError:
        db.session.rollback()
        app.logger.exception('Database error while deleting slot.')
        return jsonify({'message': 'Database temporarily unavailable. Please try again.'}), 503
    except Exception:
        db.session.rollback()
        app.logger.exception('Unable to delete slot.')
        return jsonify({'message': 'Unable to delete slot.'}), 500


# ==========================================================
# ADMIN BOOKING MANAGEMENT
# ==========================================================


# ==========================================================
# Check Administrative Booking Modification Permission
# ==========================================================

def check_admin_booking_permission(booking):

    if booking.status != 'Booked':

        return False, 'Only active bookings can be modified.'

    slot = db.session.get(GradeXSlot, booking.slot_id)

    if not slot:

        return False, 'Examination slot not found.'

    exam = db.session.get(GradeXExam, slot.exam_id)

    if not exam:

        return False, 'Examination not found.'

    if exam.results_published or exam.status == 'Completed':

        return False, 'Completed examinations cannot be modified.'

    evaluation = GradeXEvaluation.query.filter_by(
        booking_id=booking.id
    ).first()

    if evaluation:

        return False, 'Evaluated bookings cannot be modified.'

    existing_mark = GradeXMark.query.filter_by(
        booking_id=booking.id
    ).first()

    if existing_mark:

        return False, 'Booking contains evaluation marks.'

    slot_start = datetime.combine(
        slot.slot_date,
        slot.slot_time
    )

    if slot_start <= student_current_ist():

        return False, 'The examination slot has already started.'

    return True, 'Booking can be modified.'


# ==========================================================
# Convert Admin Booking into Dictionary
# ==========================================================

def admin_booking_to_dict(booking):

    booking_data = student_booking_to_dict(booking)

    student = db.session.get(
        GradeXUser,
        booking.user_id
    )

    profile = GradeXUserProfile.query.filter_by(
        user_id=booking.user_id
    ).first()

    slot = db.session.get(
        GradeXSlot,
        booking.slot_id
    )

    evaluation = GradeXEvaluation.query.filter_by(
        booking_id=booking.id
    ).first()

    allowed, message = check_admin_booking_permission(
        booking
    )

    booking_data.update({

        'student_name': student.name if student else '',

        'student_email': student.email if student else '',

        'student_phone': profile.phone if profile else '',

        'student_is_blocked': (
            student.is_blocked if student else False
        ),

        'slot_examiner_id': (
            slot.examiner_id if slot else None
        ),

        'assigned_examiner_id': (
            booking.assigned_examiner_id
        ),

        'slot_capacity': slot.capacity if slot else 0,

        'slot_status': slot.status if slot else '',

        'evaluation_id': (
            evaluation.id if evaluation else None
        ),

        'total_marks': (
            evaluation.total_marks
            if evaluation and evaluation.status == 'Submitted'
            else None
        ),

        'remarks': (
            evaluation.remarks
            if evaluation and evaluation.status == 'Submitted'
            else ''
        ),

        'can_reschedule': allowed,

        'can_reassign': allowed,

        'can_cancel': allowed,

        'modification_message': message,

        'cancellation_message': message

    })

    return booking_data


# ==========================================================
# GET ALL STUDENT BOOKINGS
# ==========================================================

@app.route('/api/admin/bookings', methods=['GET'])
@admin_required
def get_admin_bookings():

    search = request.args.get('search', '').strip()

    exam_id = request.args.get('exam_id', '').strip()

    examiner_id = request.args.get('examiner_id', '').strip()

    booking_status = request.args.get(
        'booking_status', ''
    ).strip()

    schedule_status = request.args.get(
        'schedule_status', ''
    ).strip()

    query = GradeXBooking.query.join(

        GradeXSlot,

        GradeXBooking.slot_id == GradeXSlot.id

    ).join(

        GradeXExam,

        GradeXSlot.exam_id == GradeXExam.id

    ).join(

        GradeXCourse,

        GradeXExam.course_id == GradeXCourse.id

    ).join(

        GradeXUser,

        GradeXBooking.user_id == GradeXUser.id

    )

    # Filter by Examination

    if exam_id:

        if (
            not exam_id.isascii()
            or not exam_id.isdigit()
            or len(exam_id) > 18
            or int(exam_id) <= 0
        ):

            return jsonify({
                'message': 'Invalid examination ID.'
            }), 400

        query = query.filter(
            GradeXExam.id == int(exam_id)
        )

    # Filter by Effective Examiner

    if examiner_id:

        if (
            not examiner_id.isascii()
            or not examiner_id.isdigit()
            or len(examiner_id) > 18
            or int(examiner_id) <= 0
        ):

            return jsonify({
                'message': 'Invalid examiner ID.'
            }), 400

        selected_examiner_id = int(examiner_id)

        query = query.filter(

            db.or_(

                GradeXBooking.assigned_examiner_id
                == selected_examiner_id,

                db.and_(

                    GradeXBooking.assigned_examiner_id.is_(None),

                    GradeXSlot.examiner_id
                    == selected_examiner_id

                )

            )

        )

    # Filter by Booking Status

    allowed_booking_statuses = [
        'Booked',
        'Completed',
        'Cancelled'
    ]

    if booking_status:

        if booking_status not in allowed_booking_statuses:

            return jsonify({
                'message': 'Invalid booking status.'
            }), 400

        query = query.filter(
            GradeXBooking.status == booking_status
        )

    # Validate Schedule Status

    allowed_schedule_statuses = [

        'Upcoming',

        'Ongoing',

        'Awaiting Completion',

        'Completed',

        'Cancelled',

        'Unavailable'

    ]

    if (
        schedule_status
        and schedule_status not in allowed_schedule_statuses
    ):

        return jsonify({
            'message': 'Invalid schedule status.'
        }), 400

    bookings = query.order_by(

        GradeXSlot.slot_date.desc(),

        GradeXSlot.slot_time.desc(),

        GradeXBooking.id.desc()

    ).all()

    booking_data = [

        admin_booking_to_dict(booking)

        for booking in bookings

    ]

    # Search Across Booking Information

    if search:

        search_value = search.casefold()

        booking_data = [

            booking

            for booking in booking_data

            if any(

                search_value in str(value).casefold()

                for value in [

                    booking['id'],

                    booking['student_name'],

                    booking['student_email'],

                    booking['exam_name'],

                    booking['course_name'],

                    booking['course_code'],

                    booking['examiner_name']

                ]

            )

        ]

    if schedule_status:

        booking_data = [

            booking

            for booking in booking_data

            if booking['schedule_status'] == schedule_status

        ]

    return jsonify({

        'matching_bookings': len(booking_data),

        'bookings': booking_data

    }), 200


# ==========================================================
# GET ADMIN BOOKING STATISTICS
# ==========================================================

@app.route(
    '/api/admin/bookings/statistics',
    methods=['GET']
)
@admin_required
def get_admin_booking_statistics():

    bookings = GradeXBooking.query.all()

    booking_data = [

        admin_booking_to_dict(booking)

        for booking in bookings

    ]

    return jsonify({

        'total_bookings': len(booking_data),

        'active_bookings': sum(

            booking['booking_status'] == 'Booked'

            for booking in booking_data

        ),

        'upcoming_bookings': sum(

            booking['schedule_status'] == 'Upcoming'

            for booking in booking_data

        ),

        'ongoing_bookings': sum(

            booking['schedule_status'] == 'Ongoing'

            for booking in booking_data

        ),

        'awaiting_completion': sum(

            booking['schedule_status'] == 'Awaiting Completion'

            for booking in booking_data

        ),

        'completed_bookings': sum(

            booking['booking_status'] == 'Completed'

            for booking in booking_data

        ),

        'cancelled_bookings': sum(

            booking['booking_status'] == 'Cancelled'

            for booking in booking_data

        ),

        'pending_evaluations': sum(

            booking['booking_status'] == 'Completed'

            and booking['total_marks'] is None

            for booking in booking_data

        ),

        'evaluated_bookings': sum(

            booking['booking_status'] == 'Completed'

            and booking['total_marks'] is not None

            for booking in booking_data

        ),

        'published_results': sum(

            booking['booking_status'] == 'Completed'

            and booking['total_marks'] is not None

            and booking['results_published']

            for booking in booking_data

        )

    }), 200


# ==========================================================
# GET BOOKING FILTER OPTIONS
# ==========================================================

@app.route(
    '/api/admin/bookings/filters',
    methods=['GET']
)
@admin_required
def get_admin_booking_filters():

    examinations = GradeXExam.query.order_by(
        GradeXExam.exam_name.asc()
    ).all()

    examiners = GradeXUser.query.filter_by(
        role='examiner'
    ).order_by(
        GradeXUser.name.asc()
    ).all()

    return jsonify({

        'examinations': [

            {
                'id': exam.id,
                'exam_name': exam.exam_name
            }

            for exam in examinations

        ],

        'examiners': [

            {
                'id': examiner.id,
                'name': examiner.name
            }

            for examiner in examiners

        ],

        'booking_statuses': [

            'Booked',

            'Completed',

            'Cancelled'

        ],

        'schedule_statuses': [

            'Upcoming',

            'Ongoing',

            'Awaiting Completion',

            'Completed',

            'Cancelled',

            'Unavailable'

        ]

    }), 200


# ==========================================================
# GET INDIVIDUAL BOOKING DETAILS
# ==========================================================

@app.route(
    '/api/admin/bookings/<int:booking_id>',
    methods=['GET']
)
@admin_required
def get_admin_booking_details(booking_id):

    booking = db.session.get(
        GradeXBooking,
        booking_id
    )

    if not booking:

        return jsonify({
            'message': 'Booking not found.'
        }), 404

    return jsonify(
        admin_booking_to_dict(booking)
    ), 200


# ==========================================================
# Check Examiner Availability
# ==========================================================

def check_admin_examiner_availability(
    examiner_id,
    slot,
    exclude_booking_id=None
):

    examiner = db.session.get(
        GradeXUser,
        examiner_id
    )

    if (
        not examiner
        or examiner.role != 'examiner'
        or examiner.is_blocked
    ):

        return False, 'Examiner is unavailable.'

    # Check Examiner's Other Scheduled Slots

    overlapping_slot = GradeXSlot.query.filter(

        GradeXSlot.examiner_id == examiner_id,

        GradeXSlot.id != slot.id,

        GradeXSlot.slot_date == slot.slot_date,

        GradeXSlot.slot_time < slot.end_time,

        GradeXSlot.end_time > slot.slot_time

    ).first()

    if overlapping_slot:

        return False, 'Examiner has another overlapping slot.'

    # Check Individually Assigned Bookings

    query = GradeXBooking.query.join(

        GradeXSlot,

        GradeXBooking.slot_id == GradeXSlot.id

    ).filter(

        GradeXBooking.status.in_(
            ['Booked', 'Completed']
        ),

        GradeXSlot.id != slot.id,

        GradeXSlot.slot_date == slot.slot_date,

        GradeXSlot.slot_time < slot.end_time,

        GradeXSlot.end_time > slot.slot_time,

        db.or_(

            GradeXBooking.assigned_examiner_id
            == examiner_id,

            db.and_(

                GradeXBooking.assigned_examiner_id.is_(None),

                GradeXSlot.examiner_id == examiner_id

            )

        )

    )

    if exclude_booking_id is not None:

        query = query.filter(
            GradeXBooking.id != exclude_booking_id
        )

    if query.first():

        return False, 'Examiner has an overlapping booking.'

    return True, 'Examiner is available.'


# ==========================================================
# Check Rescheduling Eligibility
# ==========================================================

def check_admin_reschedule_permission(
    booking,
    target_slot
):

    allowed, message = check_admin_booking_permission(
        booking
    )

    if not allowed:

        return False, message

    old_slot = db.session.get(
        GradeXSlot,
        booking.slot_id
    )

    if target_slot.id == old_slot.id:

        return False, 'Select a different slot.'

    if target_slot.exam_id != old_slot.exam_id:

        return False, 'Select a slot from the same examination.'

    exam = db.session.get(
        GradeXExam,
        old_slot.exam_id
    )

    if exam.status != 'Active':

        return False, 'Examination is not active.'

    course = db.session.get(
        GradeXCourse,
        exam.course_id
    )

    if not course or course.status != 'Active':

        return False, 'Course is inactive.'

    student = db.session.get(
        GradeXUser,
        booking.user_id
    )

    if not student or student.is_blocked:

        return False, 'Student account is unavailable.'

    if target_slot.status != 'Available':

        return False, 'Selected slot is not available.'

    if not (
        exam.exam_start_date
        <= target_slot.slot_date
        <= exam.exam_end_date
    ):

        return False, 'Slot is outside the examination period.'

    target_start = datetime.combine(

        target_slot.slot_date,

        target_slot.slot_time

    )

    if target_start <= student_current_ist():

        return False, 'Selected slot has already started.'

    if get_slot_available_seats(target_slot) <= 0:

        return False, 'Selected slot is full.'

    # Prevent Multiple Active Bookings for the Same Exam

    duplicate_booking = GradeXBooking.query.join(

        GradeXSlot,

        GradeXBooking.slot_id == GradeXSlot.id

    ).filter(

        GradeXBooking.user_id == booking.user_id,

        GradeXBooking.id != booking.id,

        GradeXSlot.exam_id == target_slot.exam_id,

        GradeXBooking.status.in_(
            ['Booked', 'Completed']
        )

    ).first()

    if duplicate_booking:

        return False, 'Student already has another booking for this examination.'

    # Protect Existing Booking History and Unique Constraint

    existing_target_booking = GradeXBooking.query.filter_by(

        user_id=booking.user_id,

        slot_id=target_slot.id

    ).first()

    if existing_target_booking:

        return False, 'Student already has a booking record for this slot.'

    # Verify Target Examiner

    return check_admin_examiner_availability(

        target_slot.examiner_id,

        target_slot,

        booking.id

    )


# ==========================================================
# GET AVAILABLE RESCHEDULING SLOTS
# ==========================================================

@app.route(
    '/api/admin/bookings/<int:booking_id>/available-slots',
    methods=['GET']
)
@admin_required
def get_admin_rescheduling_slots(booking_id):

    booking = db.session.get(
        GradeXBooking,
        booking_id
    )

    if not booking:

        return jsonify({
            'message': 'Booking not found.'
        }), 404

    allowed, message = check_admin_booking_permission(
        booking
    )

    if not allowed:

        return jsonify({
            'message': message
        }), 409

    current_slot = db.session.get(
        GradeXSlot,
        booking.slot_id
    )

    slots = GradeXSlot.query.filter(

        GradeXSlot.exam_id == current_slot.exam_id,

        GradeXSlot.id != current_slot.id

    ).order_by(

        GradeXSlot.slot_date.asc(),

        GradeXSlot.slot_time.asc()

    ).all()

    available_slots = []

    for slot in slots:

        eligible, reason = check_admin_reschedule_permission(
            booking,
            slot
        )

        if eligible:

            available_slots.append(
                admin_slot_to_dict(slot)
            )

    return jsonify({

        'booking_id': booking.id,

        'current_slot_id': current_slot.id,

        'total_available_slots': len(available_slots),

        'slots': available_slots

    }), 200


# ==========================================================
# GET AVAILABLE REPLACEMENT EXAMINERS
# ==========================================================

@app.route(
    '/api/admin/bookings/<int:booking_id>/available-examiners',
    methods=['GET']
)
@admin_required
def get_admin_replacement_examiners(booking_id):

    booking = db.session.get(
        GradeXBooking,
        booking_id
    )

    if not booking:

        return jsonify({
            'message': 'Booking not found.'
        }), 404

    allowed, message = check_admin_booking_permission(
        booking
    )

    if not allowed:

        return jsonify({
            'message': message
        }), 409

    slot = db.session.get(
        GradeXSlot,
        booking.slot_id
    )

    current_examiner_id = (

        booking.assigned_examiner_id

        if booking.assigned_examiner_id is not None

        else slot.examiner_id

    )

    examiners = GradeXUser.query.filter(

        GradeXUser.role == 'examiner',

        GradeXUser.is_blocked == False,

        GradeXUser.id != current_examiner_id

    ).order_by(

        GradeXUser.name.asc()

    ).all()

    available_examiners = []

    for examiner in examiners:

        available, reason = check_admin_examiner_availability(

            examiner.id,

            slot,

            booking.id

        )

        if available:

            profile = GradeXStaffProfile.query.filter_by(

                user_id=examiner.id

            ).first()

            available_examiners.append({

                'id': examiner.id,

                'name': examiner.name,

                'email': examiner.email,

                'department': (
                    profile.department if profile else ''
                )

            })

    return jsonify({

        'booking_id': booking.id,

        'current_examiner_id': current_examiner_id,

        'total_available_examiners': len(
            available_examiners
        ),

        'examiners': available_examiners

    }), 200


# ==========================================================
# RESCHEDULE STUDENT BOOKING
# ==========================================================

@app.route(
    '/api/admin/bookings/<int:booking_id>/reschedule',
    methods=['PATCH']
)
@admin_required
def reschedule_admin_booking(booking_id):

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or set(data.keys()) != {'slot_id'}
    ):

        return jsonify({
            'message': 'A target slot ID is required.'
        }), 400

    target_slot_id = data.get('slot_id')

    if type(target_slot_id) is not int or target_slot_id <= 0:

        return jsonify({
            'message': 'Invalid target slot ID.'
        }), 400

    try:

        begin_booking_transaction()

        booking = db.session.get(
            GradeXBooking,
            booking_id
        )

        target_slot = db.session.get(
            GradeXSlot,
            target_slot_id
        )

        if not booking or not target_slot:

            db.session.rollback()

            return jsonify({
                'message': 'Booking or target slot not found.'
            }), 404

        allowed, message = check_admin_reschedule_permission(

            booking,

            target_slot

        )

        if not allowed:

            db.session.rollback()

            return jsonify({
                'message': message
            }), 409

        old_slot = db.session.get(
            GradeXSlot,
            booking.slot_id
        )

        exam = db.session.get(
            GradeXExam,
            old_slot.exam_id
        )

        old_date = old_slot.slot_date.isoformat()

        old_time = old_slot.slot_time.strftime('%H:%M')

        # Move Booking to New Slot

        booking.slot_id = target_slot.id

        booking.assigned_examiner_id = (
            target_slot.examiner_id
        )

        db.session.flush()

        # Update Both Slot Capacities

        update_slot_capacity_status(old_slot)

        update_slot_capacity_status(target_slot)

        # Notify Student

        create_student_booking_alert(

            booking.user_id,

            f'Your booking for {exam.exam_name} has been '

            f'rescheduled by the administrator from '

            f'{old_date} at {old_time} to '

            f'{target_slot.slot_date.isoformat()} at '

            f'{target_slot.slot_time.strftime("%H:%M")} IST. '

            f'Please check your updated booking details.'

        )

        db.session.flush()

        booking_data = admin_booking_to_dict(booking)

        db.session.commit()

        return jsonify({

            'message': 'Booking rescheduled successfully.',

            'booking': booking_data

        }), 200

    except IntegrityError:

        db.session.rollback()

        return jsonify({
            'message': 'Conflicting booking record exists.'
        }), 409

    except OperationalError:

        db.session.rollback()

        app.logger.exception(
            'Database error while rescheduling booking.'
        )

        return jsonify({
            'message': 'Database temporarily unavailable. Please try again.'
        }), 503

    except Exception:

        db.session.rollback()

        app.logger.exception(
            'Unable to reschedule booking.'
        )

        return jsonify({
            'message': 'Unable to reschedule booking.'
        }), 500


# ==========================================================
# REASSIGN EXAMINER
# ==========================================================

@app.route(
    '/api/admin/bookings/<int:booking_id>/reassign',
    methods=['PATCH']
)
@admin_required
def reassign_admin_booking_examiner(booking_id):

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or set(data.keys()) != {'examiner_id'}
    ):

        return jsonify({
            'message': 'An examiner ID is required.'
        }), 400

    examiner_id = data.get('examiner_id')

    if type(examiner_id) is not int or examiner_id <= 0:

        return jsonify({
            'message': 'Invalid examiner ID.'
        }), 400

    try:

        begin_booking_transaction()

        booking = db.session.get(
            GradeXBooking,
            booking_id
        )

        if not booking:

            db.session.rollback()

            return jsonify({
                'message': 'Booking not found.'
            }), 404

        allowed, message = check_admin_booking_permission(
            booking
        )

        if not allowed:

            db.session.rollback()

            return jsonify({
                'message': message
            }), 409

        slot = db.session.get(
            GradeXSlot,
            booking.slot_id
        )

        current_examiner_id = (

            booking.assigned_examiner_id

            if booking.assigned_examiner_id is not None

            else slot.examiner_id

        )

        if examiner_id == current_examiner_id:

            db.session.rollback()

            return jsonify({
                'message': 'Select a different examiner.'
            }), 409

        available, message = check_admin_examiner_availability(

            examiner_id,

            slot,

            booking.id

        )

        if not available:

            db.session.rollback()

            return jsonify({
                'message': message
            }), 409

        examiner = db.session.get(
            GradeXUser,
            examiner_id
        )

        exam = db.session.get(
            GradeXExam,
            slot.exam_id
        )

        booking.assigned_examiner_id = examiner.id

        create_student_booking_alert(

            booking.user_id,

            f'The examiner for your {exam.exam_name} '

            f'booking has been changed to {examiner.name} '

            f'by the administrator. Your examination '

            f'date and time remain unchanged.'

        )

        db.session.flush()

        booking_data = admin_booking_to_dict(booking)

        db.session.commit()

        return jsonify({

            'message': 'Examiner reassigned successfully.',

            'booking': booking_data

        }), 200

    except OperationalError:

        db.session.rollback()

        app.logger.exception(
            'Database error while reassigning examiner.'
        )

        return jsonify({
            'message': 'Database temporarily unavailable. Please try again.'
        }), 503

    except Exception:

        db.session.rollback()

        app.logger.exception(
            'Unable to reassign examiner.'
        )

        return jsonify({
            'message': 'Unable to reassign examiner.'
        }), 500


# ==========================================================
# CANCEL STUDENT BOOKING
# ==========================================================

@app.route(
    '/api/admin/bookings/<int:booking_id>/cancel',
    methods=['PATCH']
)
@admin_required
def cancel_admin_booking(booking_id):

    data = request.get_json(silent=True)

    if (
        not isinstance(data, dict)
        or set(data.keys()) != {'reason'}
    ):

        return jsonify({
            'message': 'Cancellation reason is required.'
        }), 400

    reason = data.get('reason')

    if not isinstance(reason, str):

        return jsonify({
            'message': 'Invalid cancellation reason.'
        }), 400

    reason = reason.strip()

    if not reason or len(reason) > 500:

        return jsonify({
            'message': 'Cancellation reason must contain 1 to 500 characters.'
        }), 400

    try:

        begin_booking_transaction()

        booking = db.session.get(
            GradeXBooking,
            booking_id
        )

        if not booking:

            db.session.rollback()

            return jsonify({
                'message': 'Booking not found.'
            }), 404

        allowed, message = check_admin_booking_permission(
            booking
        )

        if not allowed:

            db.session.rollback()

            return jsonify({
                'message': message
            }), 409

        slot = db.session.get(
            GradeXSlot,
            booking.slot_id
        )

        exam = db.session.get(
            GradeXExam,
            slot.exam_id
        )

        booking.status = 'Cancelled'

        db.session.flush()

        update_slot_capacity_status(slot)

        create_student_booking_alert(

            booking.user_id,

            f'Your booking for {exam.exam_name} on '

            f'{slot.slot_date.isoformat()} at '

            f'{slot.slot_time.strftime("%H:%M")} IST '

            f'has been cancelled by the administrator. '

            f'Reason: {reason}'

        )

        db.session.flush()

        booking_data = admin_booking_to_dict(booking)

        db.session.commit()

        return jsonify({

            'message': 'Booking cancelled successfully.',

            'booking': booking_data}), 200

    except OperationalError:

        db.session.rollback()

        app.logger.exception('Database error while cancelling booking.')

        return jsonify({'message': 'Database temporarily unavailable. Please try again.'}), 503

    except Exception:

        db.session.rollback()

        app.logger.exception('Unable to cancel booking.')

        return jsonify({'message': 'Unable to cancel booking.'}), 500


# ==========================================================
# ADMIN RESULTS PUBLICATION
# ==========================================================


# ==========================================================
# Retrieve Examination Bookings
# ==========================================================

def get_admin_result_bookings(exam_id):

    return GradeXBooking.query.join(

        GradeXSlot,

        GradeXBooking.slot_id == GradeXSlot.id

    ).filter(

        GradeXSlot.exam_id == exam_id

    ).order_by(

        GradeXSlot.slot_date.asc(),

        GradeXSlot.slot_time.asc(),

        GradeXBooking.id.asc()

    ).all()


# ==========================================================
# Retrieve Valid Submitted Evaluation
# ==========================================================

def get_valid_result_evaluation(booking):

    evaluation = GradeXEvaluation.query.filter_by(

        booking_id=booking.id,

        student_id=booking.user_id,

        status='Submitted'

    ).first()

    return evaluation


# ==========================================================
# Validate Individual Evaluation Marks
# ==========================================================

def check_result_evaluation_marks(
    booking,
    exam,
    evaluation
):

    if not evaluation:

        return False

    questions = GradeXQuestion.query.filter_by(

        exam_id=exam.id

    ).all()

    if not questions:

        return False

    question_limits = {

        question.id: question.marks

        for question in questions

    }

    marks = GradeXMark.query.filter_by(

        booking_id=booking.id

    ).all()

    if len(marks) != len(questions):

        return False

    awarded_question_ids = set()

    total_marks = 0

    for mark in marks:

        if mark.question_id not in question_limits:

            return False

        if mark.question_id in awarded_question_ids:

            return False

        if not (

            0 <= mark.marks
            <= question_limits[mark.question_id]

        ):

            return False

        awarded_question_ids.add(mark.question_id)

        total_marks += mark.marks

    if awarded_question_ids != set(question_limits.keys()):

        return False

    if total_marks != evaluation.total_marks:

        return False

    if not 0 <= total_marks <= exam.max_marks:

        return False

    return True


# ==========================================================
# Calculate Examination Evaluation Progress
# ==========================================================

def get_admin_result_progress(exam):

    bookings = get_admin_result_bookings(exam.id)

    active_bookings = 0

    completed_bookings = 0

    cancelled_bookings = 0

    evaluated_bookings = 0

    pending_evaluations = 0

    invalid_evaluations = 0

    unknown_status_bookings = 0

    percentages = []

    for booking in bookings:

        if booking.status == 'Booked':

            active_bookings += 1

        elif booking.status == 'Cancelled':

            cancelled_bookings += 1

        elif booking.status == 'Completed':

            completed_bookings += 1

            evaluation = get_valid_result_evaluation(

                booking

            )

            if not evaluation:

                pending_evaluations += 1

                continue

            if not check_result_evaluation_marks(

                booking,

                exam,

                evaluation

            ):

                invalid_evaluations += 1

                continue

            evaluated_bookings += 1

            if exam.max_marks > 0:

                percentages.append(

                    evaluation.total_marks
                    / exam.max_marks * 100

                )

        else:

            unknown_status_bookings += 1

    evaluation_progress = (

        round(

            evaluated_bookings
            / completed_bookings * 100,

            2

        )

        if completed_bookings else 0

    )

    return {

        'total_bookings': len(bookings),

        'active_bookings': active_bookings,

        'completed_bookings': completed_bookings,

        'cancelled_bookings': cancelled_bookings,

        'evaluated_bookings': evaluated_bookings,

        'pending_evaluations': pending_evaluations,

        'invalid_evaluations': invalid_evaluations,

        'unknown_status_bookings': unknown_status_bookings,

        'evaluation_progress': evaluation_progress,

        'average_percentage': (

            round(

                sum(percentages) / len(percentages),

                2

            )

            if percentages else None

        ),

        'highest_percentage': (

            round(max(percentages), 2)

            if percentages else None

        ),

        'lowest_percentage': (

            round(min(percentages), 2)

            if percentages else None

        )

    }


# ==========================================================
# Check Result Publication Permission
# ==========================================================

def check_result_publication_permission(
    exam,
    progress=None
):

    if exam.results_published:

        return False, 'Results have already been published.'

    if exam.status not in ['Active', 'Completed']:

        return False, 'Examination is not active or completed.'

    if exam.slot_open:

        return False, 'Close slot creation before publishing results.'

    if exam.booking_open:

        return False, 'Close student booking before publishing results.'

    now = student_current_ist()

    now = student_current_ist()

# Prevent publication before the examination end date
    if now.date() < exam.exam_end_date:
        return False, 'The examination period has not ended.'

# Ensure all scheduled examination slots have ended
    slots = GradeXSlot.query.filter_by(exam_id=exam.id).all()

    for slot in slots:
        slot_end = datetime.combine(slot.slot_date, slot.end_time)

    if now < slot_end:
        return False, 'Some examination slots have not ended.'
    if progress is None:

        progress = get_admin_result_progress(exam)

    if progress['active_bookings'] > 0:

        return False, 'Some student bookings are awaiting completion.'

    if progress['unknown_status_bookings'] > 0:

        return False, 'Some bookings contain an invalid status.'

    if progress['completed_bookings'] == 0:

        return False, 'No completed student bookings are available.'

    if progress['pending_evaluations'] > 0:

        return False, 'Some completed bookings have not been evaluated.'

    if progress['invalid_evaluations'] > 0:

        return False, 'Some evaluations contain incomplete or inconsistent marks.'

    if (

        progress['evaluated_bookings']

        != progress['completed_bookings']

    ):

        return False, 'All completed bookings must be evaluated.'

    questions = GradeXQuestion.query.filter_by(

        exam_id=exam.id

    ).all()

    total_rubric_marks = sum(

        question.marks

        for question in questions

    )

    total_weightage = sum(

        question.weightage

        for question in questions

    )

    if (

        not questions

        or total_rubric_marks != exam.max_marks

        or total_weightage != 100

    ):

        return False, 'The examination rubric is incomplete.'

    return True, 'All results are ready for publication.'


# ==========================================================
# Convert Examination Result Summary into Dictionary
# ==========================================================

def admin_result_to_dict(exam):

    result_data = exam_to_dict(exam)

    progress = get_admin_result_progress(exam)

    can_publish, message = (

        check_result_publication_permission(

            exam,

            progress

        )

    )

    if exam.results_published:

        publication_status = 'Published'

    elif can_publish:

        publication_status = 'Ready to Publish'

    elif exam.status == 'Draft':

        publication_status = 'Draft'

    else:

        publication_status = 'Not Ready'

    result_data.update(progress)

    result_data.update({

        'publication_status': publication_status,

        'can_publish': can_publish,

        'publication_message': message

    })

    return result_data


# ==========================================================
# Convert Student Evaluation into Dictionary
# ==========================================================

def admin_student_evaluation_to_dict(
    booking,
    exam
):

    booking_data = admin_booking_to_dict(booking)

    evaluation = get_valid_result_evaluation(booking)

    valid_evaluation = (

        booking.status == 'Completed'

        and evaluation is not None

        and check_result_evaluation_marks(

            booking,

            exam,

            evaluation

        )

    )

    if booking.status == 'Cancelled':

        evaluation_status = 'Not Applicable'

    elif booking.status == 'Booked':

        evaluation_status = 'Awaiting Completion'

    elif not evaluation:

        evaluation_status = 'Pending Evaluation'

    elif not valid_evaluation:

        evaluation_status = 'Invalid Evaluation'

    elif exam.results_published:

        evaluation_status = 'Published'

    else:

        evaluation_status = 'Evaluated'

    total_marks = (

        evaluation.total_marks

        if valid_evaluation else None

    )

    percentage = (

        round(

            total_marks / exam.max_marks * 100,

            2

        )

        if total_marks is not None
        and exam.max_marks > 0

        else None

    )

    booking_data.update({

        'evaluation_status': evaluation_status,

        'evaluation_valid': valid_evaluation,

        'total_marks': total_marks,

        'percentage': percentage,

        'remarks': (

            evaluation.remarks

            if valid_evaluation else ''

        ),

        'evaluation_date': (

            evaluation.evaluation_date.isoformat()

            if evaluation
            and evaluation.evaluation_date

            else None

        ),

        'results_published': exam.results_published

    })

    if valid_evaluation:

        examiner = db.session.get(

            GradeXUser,

            evaluation.examiner_id

        )

        booking_data['examiner_id'] = evaluation.examiner_id

        booking_data['examiner_name'] = (

            examiner.name if examiner else ''

        )

    return booking_data


# ==========================================================
# GET ALL EXAMINATION RESULT SUMMARIES
# ==========================================================

@app.route('/api/admin/results', methods=['GET'])
@admin_required
def get_admin_results():

    search = request.args.get(

        'search', ''

    ).strip()

    course_id = request.args.get(

        'course_id', ''

    ).strip()

    publication_status = request.args.get(

        'publication_status', ''

    ).strip()

    query = GradeXExam.query

    if course_id:

        if (

            not course_id.isascii()

            or not course_id.isdigit()

            or len(course_id) > 18

            or int(course_id) <= 0

        ):

            return jsonify({

                'message': 'Invalid course ID.'

            }), 400

        query = query.filter(

            GradeXExam.course_id == int(course_id)

        )

    allowed_statuses = [

        'Published',

        'Ready to Publish',

        'Not Ready',

        'Draft'

    ]

    if (

        publication_status

        and publication_status not in allowed_statuses

    ):

        return jsonify({

            'message': 'Invalid publication status.'

        }), 400

    examinations = query.order_by(

        GradeXExam.exam_end_date.desc(),

        GradeXExam.id.desc()

    ).all()

    results = [

        admin_result_to_dict(exam)

        for exam in examinations

    ]

    if search:

        search_value = search.casefold()

        results = [

            result

            for result in results

            if any(

                search_value in str(value).casefold()

                for value in [

                    result['exam_name'],

                    result['course_name'],

                    result['examiner_name'],

                    result['exam_type']

                ]

            )

        ]

    if publication_status:

        results = [

            result

            for result in results

            if result['publication_status']
            == publication_status

        ]

    return jsonify({

        'matching_examinations': len(results),

        'examinations': results

    }), 200


# ==========================================================
# GET RESULT PUBLICATION STATISTICS
# ==========================================================

@app.route(
    '/api/admin/results/statistics',
    methods=['GET']
)
@admin_required
def get_admin_result_statistics():

    examinations = GradeXExam.query.all()

    results = [

        admin_result_to_dict(exam)

        for exam in examinations

    ]

    total_completed = sum(

        result['completed_bookings']

        for result in results

    )

    total_evaluated = sum(

        result['evaluated_bookings']

        for result in results

    )

    return jsonify({

        'total_examinations': len(results),

        'published_examinations': sum(

            result['results_published']

            for result in results

        ),

        'unpublished_examinations': sum(

            not result['results_published']

            for result in results

        ),

        'ready_to_publish': sum(

            result['can_publish']

            for result in results

        ),

        'not_ready': sum(

            result['publication_status'] == 'Not Ready'

            for result in results

        ),

        'draft_examinations': sum(

            result['publication_status'] == 'Draft'

            for result in results

        ),

        'completed_bookings': total_completed,

        'evaluated_bookings': total_evaluated,

        'pending_evaluations': sum(

            result['pending_evaluations']

            for result in results

        ),

        'invalid_evaluations': sum(

            result['invalid_evaluations']

            for result in results

        ),

        'published_results': sum(

            result['evaluated_bookings']

            for result in results

            if result['results_published']

        ),

        'unpublished_results': sum(

            result['evaluated_bookings']

            for result in results

            if not result['results_published']

        ),

        'evaluation_progress': (

            round(

                total_evaluated / total_completed * 100,

                2

            )

            if total_completed else 0

        )

    }), 200


# ==========================================================
# GET RESULT FILTER OPTIONS
# ==========================================================

@app.route(
    '/api/admin/results/filters',
    methods=['GET']
)
@admin_required
def get_admin_result_filters():

    courses = GradeXCourse.query.order_by(

        GradeXCourse.course_name.asc()

    ).all()

    return jsonify({

        'courses': [

            {

                'id': course.id,

                'course_code': course.course_code,

                'course_name': course.course_name

            }

            for course in courses

        ],

        'publication_statuses': [

            'Published',

            'Ready to Publish',

            'Not Ready',

            'Draft'

        ],

        'evaluation_statuses': [

            'Awaiting Completion',

            'Pending Evaluation',

            'Invalid Evaluation',

            'Evaluated',

            'Published',

            'Not Applicable'

        ]

    }), 200


# ==========================================================
# GET INDIVIDUAL EXAMINATION RESULT DETAILS
# ==========================================================

@app.route(
    '/api/admin/results/<int:exam_id>',
    methods=['GET']
)
@admin_required
def get_admin_result_details(exam_id):

    exam = db.session.get(

        GradeXExam,

        exam_id

    )

    if not exam:

        return jsonify({

            'message': 'Examination not found.'

        }), 404

    questions = GradeXQuestion.query.filter_by(

        exam_id=exam.id

    ).order_by(

        GradeXQuestion.id.asc()

    ).all()

    return jsonify({

        'examination': admin_result_to_dict(exam),

        'rubric': [

            {

                'question_id': question.id,

                'question': question.question,

                'description': question.description,

                'max_marks': question.marks,

                'weightage': question.weightage

            }

            for question in questions

        ],

        'total_questions': len(questions),

        'total_rubric_marks': sum(

            question.marks

            for question in questions

        ),

        'total_rubric_weightage': sum(

            question.weightage

            for question in questions

        )

    }), 200


# ==========================================================
# GET STUDENT EVALUATIONS FOR AN EXAMINATION
# ==========================================================

@app.route(
    '/api/admin/results/<int:exam_id>/evaluations',
    methods=['GET']
)
@admin_required
def get_admin_examination_evaluations(exam_id):

    exam = db.session.get(

        GradeXExam,

        exam_id

    )

    if not exam:

        return jsonify({

            'message': 'Examination not found.'

        }), 404

    search = request.args.get(

        'search', ''

    ).strip()

    evaluation_status = request.args.get(

        'evaluation_status', ''

    ).strip()

    allowed_statuses = [

        'Awaiting Completion',

        'Pending Evaluation',

        'Invalid Evaluation',

        'Evaluated',

        'Published',

        'Not Applicable'

    ]

    if (

        evaluation_status

        and evaluation_status not in allowed_statuses

    ):

        return jsonify({

            'message': 'Invalid evaluation status.'

        }), 400

    bookings = get_admin_result_bookings(exam.id)

    evaluations = [

        admin_student_evaluation_to_dict(

            booking,

            exam

        )

        for booking in bookings

    ]

    if search:

        search_value = search.casefold()

        evaluations = [

            evaluation

            for evaluation in evaluations

            if any(

                search_value in str(value).casefold()

                for value in [

                    evaluation['student_name'],

                    evaluation['student_email'],

                    evaluation['student_id'],

                    evaluation['examiner_name']

                ]

            )

        ]

    if evaluation_status:

        evaluations = [

            evaluation

            for evaluation in evaluations

            if evaluation['evaluation_status']
            == evaluation_status

        ]

    return jsonify({

        'exam_id': exam.id,

        'exam_name': exam.exam_name,

        'max_marks': exam.max_marks,

        'results_published': exam.results_published,

        'matching_evaluations': len(evaluations),

        'evaluations': evaluations

    }), 200


# ==========================================================
# PUBLISH EXAMINATION RESULTS
# ==========================================================

@app.route(
    '/api/admin/results/<int:exam_id>/publish',
    methods=['PATCH']
)
@admin_required
def publish_admin_examination_results(exam_id):

    try:

        begin_booking_transaction()

        exam = db.session.get(

            GradeXExam,

            exam_id

        )

        if not exam:

            db.session.rollback()

            return jsonify({

                'message': 'Examination not found.'

            }), 404

        progress = get_admin_result_progress(exam)

        allowed, message = (

            check_result_publication_permission(

                exam,

                progress

            )

        )

        if not allowed:

            db.session.rollback()

            return jsonify({

                'message': message

            }), 409

        bookings = get_admin_result_bookings(exam.id)

        # Publish Results

        exam.results_published = True

        exam.status = 'Completed'

        exam.slot_open = False

        exam.booking_open = False

        notified_students = set()

        # Notify Students with Completed Evaluations

        for booking in bookings:

            if booking.status != 'Completed':

                continue

            evaluation = get_valid_result_evaluation(

                booking

            )

            if not evaluation:

                raise ValueError(

                    'Evaluation missing during publication.'

                )

            if booking.user_id in notified_students:

                continue

            create_student_booking_alert(

                booking.user_id,

                f'Results for {exam.exam_name} have been '

                f'published. You can now view your marks, '

                f'percentage and examiner remarks in '

                f'the Results section.'

            )

            notified_students.add(booking.user_id)

        db.session.flush()

        result_data = admin_result_to_dict(exam)

        db.session.commit()

        return jsonify({

            'message': 'Examination results published successfully.',

            'published_results': progress['evaluated_bookings'],

            'notified_students': len(notified_students),

            'examination': result_data

        }), 200

    except IntegrityError:

        db.session.rollback()

        app.logger.exception(

            'Result publication integrity error.'

        )

        return jsonify({

            'message': 'Unable to publish due to conflicting records.'

        }), 409

    except OperationalError:

        db.session.rollback()

        app.logger.exception(

            'Database error during result publication.'

        )

        return jsonify({

            'message': 'Database temporarily unavailable. Please try again.'

        }), 503

    except Exception:

        db.session.rollback()

        app.logger.exception(

            'Unable to publish examination results.'

        )

        return jsonify({

            'message': 'Unable to publish examination results.'

        }), 500


# ==========================================================
# ADMIN REPORTS AND STATISTICS
# ==========================================================


# ==========================================================
# Calculate Percentage
# ==========================================================

def report_percentage(value, total):

    if not total:

        return 0.0

    return round(value / total * 100, 2)


# ==========================================================
# Calculate Published Result Statistics
# ==========================================================

def calculate_report_performance(records):

    percentages = []

    total_marks = 0

    total_max_marks = 0

    for evaluation, exam in records:

        if exam.max_marks <= 0:

            continue

        total_marks += evaluation.total_marks

        total_max_marks += exam.max_marks

        percentages.append(

            evaluation.total_marks / exam.max_marks * 100

        )

    return {

        'published_results': len(percentages),

        'total_marks_obtained': total_marks,

        'total_max_marks': total_max_marks,

        'average_percentage': (

            round(sum(percentages) / len(percentages), 2)

            if percentages else None

        ),

        'highest_percentage': (

            round(max(percentages), 2)

            if percentages else None

        ),

        'lowest_percentage': (

            round(min(percentages), 2)

            if percentages else None

        ),

        'overall_percentage': (

            report_percentage(total_marks, total_max_marks)

            if total_max_marks else None

        )

    }


# ==========================================================
# Retrieve Published Evaluation Records
# ==========================================================

def get_report_published_results():

    return db.session.query(

        GradeXEvaluation,

        GradeXExam

    ).join(

        GradeXBooking,

        GradeXEvaluation.booking_id == GradeXBooking.id

    ).join(

        GradeXSlot,

        GradeXBooking.slot_id == GradeXSlot.id

    ).join(

        GradeXExam,

        GradeXSlot.exam_id == GradeXExam.id

    ).filter(

        GradeXBooking.status == 'Completed',

        GradeXEvaluation.status == 'Submitted',

        GradeXEvaluation.student_id == GradeXBooking.user_id,

        GradeXExam.results_published.is_(True)

    )


# ==========================================================
# GET OVERALL PLATFORM REPORT
# ==========================================================

@app.route('/api/admin/reports/overview', methods=['GET'])
@admin_required
def get_admin_report_overview():

    total_students = GradeXUser.query.filter_by(

        role='student'

    ).count()

    active_students = GradeXUser.query.filter_by(

        role='student',

        is_blocked=False

    ).count()

    total_examiners = GradeXUser.query.filter_by(

        role='examiner'

    ).count()

    active_examiners = GradeXUser.query.filter_by(

        role='examiner',

        is_blocked=False

    ).count()

    total_courses = GradeXCourse.query.count()

    active_courses = GradeXCourse.query.filter_by(

        status='Active'

    ).count()

    total_examinations = GradeXExam.query.count()

    draft_examinations = GradeXExam.query.filter_by(

        status='Draft'

    ).count()

    active_examinations = GradeXExam.query.filter_by(

        status='Active'

    ).count()

    completed_examinations = GradeXExam.query.filter_by(

        status='Completed'

    ).count()

    published_examinations = GradeXExam.query.filter_by(

        results_published=True

    ).count()

    total_slots = GradeXSlot.query.count()

    available_slots = GradeXSlot.query.filter_by(

        status='Available'

    ).count()

    full_slots = GradeXSlot.query.filter_by(

        status='Full'

    ).count()

    total_bookings = GradeXBooking.query.count()

    active_bookings = GradeXBooking.query.filter_by(

        status='Booked'

    ).count()

    completed_bookings = GradeXBooking.query.filter_by(

        status='Completed'

    ).count()

    cancelled_bookings = GradeXBooking.query.filter_by(

        status='Cancelled'

    ).count()

    evaluated_bookings = GradeXBooking.query.join(

        GradeXEvaluation,

        GradeXBooking.id == GradeXEvaluation.booking_id

    ).filter(

        GradeXBooking.status == 'Completed',

        GradeXEvaluation.status == 'Submitted',

        GradeXEvaluation.student_id == GradeXBooking.user_id

    ).count()

    pending_evaluations = max(

        completed_bookings - evaluated_bookings,

        0

    )

    published_records = get_report_published_results().all()

    performance = calculate_report_performance(

        published_records

    )

    return jsonify({

        'total_students': total_students,

        'active_students': active_students,

        'blocked_students': total_students - active_students,

        'total_examiners': total_examiners,

        'active_examiners': active_examiners,

        'blocked_examiners': total_examiners - active_examiners,

        'total_courses': total_courses,

        'active_courses': active_courses,

        'inactive_courses': total_courses - active_courses,

        'total_examinations': total_examinations,

        'draft_examinations': draft_examinations,

        'active_examinations': active_examinations,

        'completed_examinations': completed_examinations,

        'published_examinations': published_examinations,

        'unpublished_examinations': (

            total_examinations - published_examinations

        ),

        'total_slots': total_slots,

        'available_slots': available_slots,

        'full_slots': full_slots,

        'total_bookings': total_bookings,

        'active_bookings': active_bookings,

        'completed_bookings': completed_bookings,

        'cancelled_bookings': cancelled_bookings,

        'evaluated_bookings': evaluated_bookings,

        'pending_evaluations': pending_evaluations,

        'examination_completion_rate': report_percentage(

            completed_examinations,

            total_examinations

        ),

        'booking_completion_rate': report_percentage(

            completed_bookings,

            total_bookings

        ),

        'cancellation_rate': report_percentage(

            cancelled_bookings,

            total_bookings

        ),

        'evaluation_completion_rate': report_percentage(

            evaluated_bookings,

            completed_bookings

        ),

        'performance': performance

    }), 200


# ==========================================================
# GET COURSE-WISE REPORT
# ==========================================================

@app.route('/api/admin/reports/courses', methods=['GET'])
@admin_required
def get_admin_course_reports():

    courses = GradeXCourse.query.order_by(

        GradeXCourse.course_name.asc()

    ).all()

    reports = []

    for course in courses:

        examinations = GradeXExam.query.filter_by(

            course_id=course.id

        ).all()

        exam_ids = [

            exam.id for exam in examinations

        ]

        slots = GradeXSlot.query.filter(

            GradeXSlot.exam_id.in_(exam_ids)

        ).all()

        slot_ids = [

            slot.id for slot in slots

        ]

        bookings = GradeXBooking.query.filter(

            GradeXBooking.slot_id.in_(slot_ids)

        ).all()

        completed_bookings = sum(

            booking.status == 'Completed'

            for booking in bookings

        )

        cancelled_bookings = sum(

            booking.status == 'Cancelled'

            for booking in bookings

        )

        active_bookings = sum(

            booking.status == 'Booked'

            for booking in bookings

        )

        unique_students = len({

            booking.user_id

            for booking in bookings

            if booking.status in ['Booked', 'Completed']

        })

        published_records = get_report_published_results().filter(

            GradeXExam.course_id == course.id

        ).all()

        performance = calculate_report_performance(

            published_records

        )

        total_capacity = sum(

            slot.capacity for slot in slots

        )

        occupied_seats = active_bookings + completed_bookings

        reports.append({

            'course_id': course.id,

            'course_code': course.course_code,

            'course_name': course.course_name,

            'course_status': course.status,

            'total_examinations': len(examinations),

            'active_examinations': sum(

                exam.status == 'Active'

                for exam in examinations

            ),

            'completed_examinations': sum(

                exam.status == 'Completed'

                for exam in examinations

            ),

            'published_examinations': sum(

                exam.results_published

                for exam in examinations

            ),

            'total_slots': len(slots),

            'total_capacity': total_capacity,

            'occupied_seats': occupied_seats,

            'total_bookings': len(bookings),

            'active_bookings': active_bookings,

            'completed_bookings': completed_bookings,

            'cancelled_bookings': cancelled_bookings,

            'unique_students': unique_students,

            'capacity_utilization': report_percentage(

                occupied_seats,

                total_capacity

            ),

            'performance': performance

        })

    return jsonify({

        'total_courses': len(reports),

        'courses': reports

    }), 200


# ==========================================================
# GET EXAMINER ACTIVITY REPORT
# ==========================================================

@app.route('/api/admin/reports/examiners', methods=['GET'])
@admin_required
def get_admin_examiner_reports():

    examiners = GradeXUser.query.filter_by(

        role='examiner'

    ).order_by(

        GradeXUser.name.asc()

    ).all()

    reports = []

    for examiner in examiners:

        profile = GradeXStaffProfile.query.filter_by(

            user_id=examiner.id

        ).first()

        assigned_examinations = GradeXExam.query.filter_by(

            examiner_id=examiner.id

        ).all()

        total_slots = GradeXSlot.query.filter_by(

            examiner_id=examiner.id

        ).count()

        bookings = get_examiner_booking_query(

            examiner.id

        ).all()

        completed_bookings = [

            booking

            for booking in bookings

            if booking.status == 'Completed'

        ]

        evaluated_bookings = 0

        pending_evaluations = 0

        for booking in completed_bookings:

            evaluation = get_valid_result_evaluation(

                booking

            )

            if evaluation:

                evaluated_bookings += 1

            else:

                pending_evaluations += 1

        submitted_evaluations = GradeXEvaluation.query.filter_by(

            examiner_id=examiner.id,

            status='Submitted'

        ).count()

        unique_students = len({

            booking.user_id

            for booking in completed_bookings

        })

        published_records = get_report_published_results().filter(

            GradeXEvaluation.examiner_id == examiner.id

        ).all()

        performance = calculate_report_performance(

            published_records

        )

        reports.append({

            'examiner_id': examiner.id,

            'examiner_name': examiner.name,

            'email': examiner.email,

            'department': (

                profile.department if profile else ''

            ),

            'is_blocked': examiner.is_blocked,

            'assigned_examinations': len(assigned_examinations),

            'active_examinations': sum(

                exam.status == 'Active'

                for exam in assigned_examinations

            ),

            'completed_examinations': sum(

                exam.status == 'Completed'

                for exam in assigned_examinations

            ),

            'total_slots': total_slots,

            'total_bookings': len(bookings),

            'active_bookings': sum(

                booking.status == 'Booked'

                for booking in bookings

            ),

            'completed_bookings': len(completed_bookings),

            'cancelled_bookings': sum(

                booking.status == 'Cancelled'

                for booking in bookings

            ),

            'evaluated_bookings': evaluated_bookings,

            'submitted_evaluations': submitted_evaluations,

            'pending_evaluations': pending_evaluations,

            'unique_students': unique_students,

            'evaluation_completion_rate': report_percentage(

                evaluated_bookings,

                len(completed_bookings)

            ),

            'performance': performance

        })

    reports.sort(

        key=lambda item: (

            -item['submitted_evaluations'],

            -item['completed_bookings'],

            item['examiner_name'].casefold()

        )

    )

    most_active_examiner = None

    if reports and reports[0]['submitted_evaluations'] > 0:

        most_active_examiner = reports[0]

    return jsonify({

        'total_examiners': len(reports),

        'most_active_examiner': most_active_examiner,

        'examiners': reports

    }), 200


# ==========================================================
# GET STUDENT PERFORMANCE REPORT
# ==========================================================

@app.route('/api/admin/reports/students', methods=['GET'])
@admin_required
def get_admin_student_reports():

    search = request.args.get(

        'search', ''

    ).strip()

    query = GradeXUser.query.filter_by(

        role='student'

    )

    students = query.order_by(

        GradeXUser.name.asc()

    ).all()

    reports = []

    for student in students:

        if search:

            search_value = search.casefold()

            if not any(

                search_value in str(value).casefold()

                for value in [

                    student.id,

                    student.name,

                    student.email

                ]

            ):

                continue

        bookings = GradeXBooking.query.filter_by(

            user_id=student.id

        ).all()

        completed_bookings = [

            booking

            for booking in bookings

            if booking.status == 'Completed'

        ]

        pending_evaluations = 0

        evaluated_bookings = 0

        for booking in completed_bookings:

            evaluation = get_valid_result_evaluation(

                booking

            )

            if evaluation:

                evaluated_bookings += 1

            else:

                pending_evaluations += 1

        published_records = get_report_published_results().filter(

            GradeXEvaluation.student_id == student.id

        ).all()

        performance = calculate_report_performance(

            published_records

        )

        reports.append({

            'student_id': student.id,

            'student_name': student.name,

            'email': student.email,

            'is_blocked': student.is_blocked,

            'total_bookings': len(bookings),

            'active_bookings': sum(

                booking.status == 'Booked'

                for booking in bookings

            ),

            'completed_bookings': len(completed_bookings),

            'cancelled_bookings': sum(

                booking.status == 'Cancelled'

                for booking in bookings

            ),

            'evaluated_bookings': evaluated_bookings,

            'pending_evaluations': pending_evaluations,

            'unpublished_results': max(

                evaluated_bookings

                - performance['published_results'],

                0

            ),

            'performance': performance

        })

    reports.sort(

        key=lambda item: (

            item['performance']['average_percentage'] is None,

            -(item['performance']['average_percentage'] or 0),

            item['student_name'].casefold()

        )

    )

    return jsonify({

        'matching_students': len(reports),

        'students': reports

    }), 200


# ==========================================================
# GET BOOKING AND SLOT UTILIZATION REPORT
# ==========================================================

@app.route('/api/admin/reports/bookings', methods=['GET'])
@admin_required
def get_admin_booking_reports():

    slots = GradeXSlot.query.all()

    bookings = GradeXBooking.query.all()

    total_capacity = sum(

        slot.capacity for slot in slots

    )

    active_bookings = sum(

        booking.status == 'Booked'

        for booking in bookings

    )

    completed_bookings = sum(

        booking.status == 'Completed'

        for booking in bookings

    )

    cancelled_bookings = sum(

        booking.status == 'Cancelled'

        for booking in bookings

    )

    occupied_seats = active_bookings + completed_bookings

    unused_seats = max(

        total_capacity - occupied_seats,

        0

    )

    slot_reports = []

    for slot in slots:

        slot_bookings = [

            booking

            for booking in bookings

            if booking.slot_id == slot.id

        ]

        booked_count = sum(booking.status in ['Booked', 'Completed'] for booking in slot_bookings)

        exam = db.session.get(GradeXExam,slot.exam_id)

        examiner = db.session.get(GradeXUser,slot.examiner_id)

        slot_reports.append({

            'slot_id': slot.id,

            'exam_id': slot.exam_id,

            'exam_name': exam.exam_name if exam else '',

            'examiner_name': examiner.name if examiner else '',

            'slot_date': slot.slot_date.isoformat(),

            'slot_time': slot.slot_time.isoformat(),

            'capacity': slot.capacity,

            'occupied_seats': booked_count,

            'unused_seats': max(slot.capacity - booked_count,0),

            'cancelled_bookings': sum(booking.status == 'Cancelled' for booking in slot_bookings),

            'status': slot.status,

            'utilization_percentage': report_percentage(booked_count, slot.capacity)})

    slot_reports.sort(key=lambda item: (-item['utilization_percentage'],item['slot_date'],item['slot_time']))

    return jsonify({

        'total_slots': len(slots),

        'total_capacity': total_capacity,

        'occupied_seats': occupied_seats,

        'unused_seats': unused_seats,

        'total_bookings': len(bookings),

        'active_bookings': active_bookings,

        'completed_bookings': completed_bookings,

        'cancelled_bookings': cancelled_bookings,

        'capacity_utilization': report_percentage(occupied_seats,total_capacity),

        'completion_rate': report_percentage(completed_bookings,len(bookings)),

        'cancellation_rate': report_percentage(cancelled_bookings, len(bookings)),

        'booking_status_distribution': [{'status': 'Booked', 'count': active_bookings},

            {'status': 'Completed', 'count': completed_bookings},

            {'status': 'Cancelled', 'count': cancelled_bookings}],'slots': slot_reports}), 200


# GET MONTHLY EXAMINATION ACTIVITY REPORT

@app.route('/api/admin/reports/monthly', methods=['GET'])
@admin_required
def get_admin_monthly_reports():

    year_value = request.args.get('year',str(student_current_ist().year)).strip()

    if (not year_value.isascii() or not year_value.isdigit() or len(year_value) != 4 or not 1900 <= int(year_value) <= 9998):

        return jsonify({'message': 'Invalid report year.'}), 400

    year = int(year_value)

    month_names = ['January', 'February', 'March', 'April', 'May', 'June',

        'July', 'August', 'September', 'October', 'November', 'December']

    monthly_reports = []

    for month in range(1, 13):

        start_date = date(year, month, 1)

        if month == 12:

            end_date = date(year + 1, 1, 1)

        else:

            end_date = date(year, month + 1, 1)

        # Examinations scheduled during the month

        examinations = GradeXExam.query.filter(GradeXExam.exam_start_date < end_date, GradeXExam.exam_end_date >= start_date).all()

        slots = GradeXSlot.query.filter(GradeXSlot.slot_date >= start_date,GradeXSlot.slot_date < end_date).all()

        slot_ids = [slot.id for slot in slots]

        bookings = GradeXBooking.query.filter(GradeXBooking.slot_id.in_(slot_ids)).all()

        completed_bookings = [booking for booking in bookings if booking.status == 'Completed']

        evaluated_bookings = 0

        examiner_activity = {}

        conducted_exam_ids = set()

        evaluated_student_ids = set()

        for booking in completed_bookings:

            slot = db.session.get(GradeXSlot,booking.slot_id)

            if slot:

                conducted_exam_ids.add(slot.exam_id)

            evaluation = get_valid_result_evaluation(booking)

            if not evaluation:

                continue

            evaluated_bookings += 1

            evaluated_student_ids.add(booking.user_id)

            examiner_id = evaluation.examiner_id

            examiner_activity[examiner_id] = (examiner_activity.get(examiner_id, 0) + 1)

        most_active_examiner = None

        if examiner_activity:

            examiner_id, evaluation_count = sorted(examiner_activity.items(), key=lambda item: (-item[1], item[0]))[0]

            examiner = db.session.get(GradeXUser, examiner_id)

            most_active_examiner = {

                'examiner_id': examiner_id,

                'examiner_name': examiner.name if examiner else '',

                'evaluated_bookings': evaluation_count}

        monthly_reports.append({

            'month': month,

            'month_name': month_names[month - 1],

            'scheduled_examinations': len(examinations),

            'conducted_examinations': len(conducted_exam_ids),

            'total_slots': len(slots),

            'total_bookings': len(bookings),

            'active_bookings': sum(booking.status == 'Booked' for booking in bookings),

            'completed_bookings': len(completed_bookings),

            'cancelled_bookings': sum(booking.status == 'Cancelled' for booking in bookings),

            'evaluated_bookings': evaluated_bookings,

            'evaluated_students': len(evaluated_student_ids),

            'pending_evaluations': (len(completed_bookings) - evaluated_bookings),

            'evaluation_completion_rate': report_percentage(evaluated_bookings, len(completed_bookings)),
            'most_active_examiner': most_active_examiner})

    return jsonify({'year': year, 'months': monthly_reports,

        'annual_summary': {'total_slots': sum(month['total_slots'] for month in monthly_reports),

            'total_bookings': sum(month['total_bookings'] for month in monthly_reports),

            'completed_bookings': sum(month['completed_bookings'] for month in monthly_reports),

            'cancelled_bookings': sum(month['cancelled_bookings'] for month in monthly_reports),

            'evaluated_bookings': sum(month['evaluated_bookings'] for month in monthly_reports),

            'pending_evaluations': sum(month['pending_evaluations'] for month in monthly_reports)}}), 200


# ==========================================================
# INTERNAL BACKGROUND SERVICE AUTHENTICATION
# ==========================================================

def internal_service_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        expected_key = os.environ.get(
            'GRADEX_INTERNAL_API_KEY', ''
        )

        supplied_key = request.headers.get(
            'X-Internal-API-Key', ''
        )

        # Reject requests if the server key is not configured
        if not expected_key:
            return jsonify({
                'message': 'Internal service is not configured.'
            }), 503

        # Verify internal authentication token
        if not supplied_key or not hmac.compare_digest(
            expected_key.encode('utf-8'),
            supplied_key.encode('utf-8')
        ):
            return jsonify({
                'message': 'Unauthorized internal service request.'
            }), 401

        response = app.make_response(
            function(*args, **kwargs)
        )

        response.headers['Cache-Control'] = 'no-store'

        return response

    return wrapper


# ==========================================================
# INTERNAL SERVICE HEALTH CHECK
# ==========================================================

@app.get('/api/internal/health')
@internal_service_required
def internal_service_health():

    return jsonify({
        'message': 'Internal service authentication successful.',
        'status': 'healthy',
        'service': 'GradeX'
    }), 200


# ==========================================================
# RETRIEVE UPCOMING EXAMINATION REMINDERS
# ==========================================================

@app.get('/api/internal/reminders/upcoming')
@internal_service_required
def get_upcoming_exam_reminders():

    now = student_current_ist()
    today = now.date()

    # Retrieve confirmed bookings scheduled for today
    bookings = (
        GradeXBooking.query
        .join(
            GradeXSlot,
            GradeXBooking.slot_id == GradeXSlot.id
        )
        .join(
            GradeXExam,
            GradeXSlot.exam_id == GradeXExam.id
        )
        .filter(
            GradeXBooking.status == 'Booked',
            GradeXSlot.slot_date == today,
            GradeXExam.status == 'Active',
            GradeXExam.results_published.is_(False)
        )
        .order_by(
            GradeXSlot.slot_time.asc(),
            GradeXBooking.id.asc()
        )
        .all()
    )

    reminders = []

    for booking in bookings:

        slot = db.session.get(
            GradeXSlot, booking.slot_id
        )

        if not slot:
            continue

        # Exclude examinations that have already started
        slot_start = datetime.combine(
            slot.slot_date,
            slot.slot_time
        )

        if slot_start <= now:
            continue

        exam = db.session.get(
            GradeXExam, slot.exam_id
        )

        student = db.session.get(
            GradeXUser, booking.user_id
        )

        if not exam or not student:
            continue

        # Verify student account
        if (
            student.role != 'student'
            or student.is_blocked
            or not student.email
        ):
            continue

        course = db.session.get(
            GradeXCourse, exam.course_id
        )

        # Respect administrative examiner reassignment
        examiner_id = (
            booking.assigned_examiner_id
            if booking.assigned_examiner_id is not None
            else slot.examiner_id
        )

        examiner = db.session.get(
            GradeXUser, examiner_id
        )

        if (
            not examiner
            or examiner.role != 'examiner'
            or examiner.is_blocked
        ):
            continue

        reminders.append({
            'booking_id': booking.id,
            'student_id': student.id,
            'student_name': student.name,
            'student_email': student.email,
            'exam_id': exam.id,
            'exam_name': exam.exam_name,
            'exam_type': exam.exam_type,
            'course_name': (
                course.course_name if course else ''
            ),
            'slot_id': slot.id,
            'exam_date': slot.slot_date.isoformat(),
            'start_time': slot.slot_time.strftime('%H:%M'),
            'end_time': slot.end_time.strftime('%H:%M'),
            'examiner_id': examiner.id,
            'examiner_name': examiner.name,
            'meeting_link': slot.meeting_link or '',
            'instructions': exam.exam_description or '',
            'booking_status': booking.status
        })

    return jsonify({
        'date': today.isoformat(),
        'timezone': 'Asia/Kolkata',
        'total_reminders': len(reminders),
        'reminders': reminders
    }), 200


# ==========================================================
# INTERNAL API - MONTHLY ACTIVITY REPORT
# ==========================================================

@app.route('/api/internal/reports/monthly', methods=['GET'])
@internal_service_required
def get_internal_monthly_report():

    today = student_current_ist().date()

    # Default to the previous calendar month
    previous_month = today.replace(day=1) - timedelta(days=1)

    year = request.args.get(
        'year', previous_month.year, type=int
    )

    month = request.args.get(
        'month', previous_month.month, type=int
    )

    # Validate report period
    if not 1900 <= year <= 9998 or not 1 <= month <= 12:
        return jsonify({
            'message': 'Invalid report period.'
        }), 400

    start_date = date(year, month, 1)

    if start_date > today:
        return jsonify({
            'message': 'Future reports are not available.'
        }), 400

    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    # Retrieve the administrator
    admin = GradeXUser.query.filter_by(
        role='admin',
        is_blocked=False
    ).first()

    if not admin:
        return jsonify({
            'message': 'Active administrator not found.'
        }), 404

    # Retrieve bookings scheduled during the selected month
    records = db.session.query(
        GradeXBooking,
        GradeXSlot
    ).join(
        GradeXSlot,
        GradeXBooking.slot_id == GradeXSlot.id
    ).filter(
        GradeXSlot.slot_date >= start_date,
        GradeXSlot.slot_date < end_date
    ).all()

    conducted_exam_ids = set()
    evaluated_student_ids = set()
    examiner_activity = {}

    completed_bookings = 0
    cancelled_bookings = 0
    active_bookings = 0
    evaluated_bookings = 0
    pending_evaluations = 0

    for booking, slot in records:

        if booking.status == 'Cancelled':
            cancelled_bookings += 1
            continue

        if booking.status == 'Booked':
            active_bookings += 1
            continue

        if booking.status != 'Completed':
            continue

        completed_bookings += 1
        conducted_exam_ids.add(slot.exam_id)

        # Reuse existing evaluation validation
        evaluation = get_valid_result_evaluation(booking)

        if not evaluation:
            pending_evaluations += 1
            continue

        evaluated_bookings += 1
        evaluated_student_ids.add(booking.user_id)

        examiner_id = evaluation.examiner_id

        examiner_activity[examiner_id] = (
            examiner_activity.get(examiner_id, 0) + 1
        )

    # Rank examiners by completed evaluations
    active_examiners = []

    for examiner_id, count in sorted(
        examiner_activity.items(),
        key=lambda item: (-item[1], item[0])
    ):

        examiner = db.session.get(
            GradeXUser, examiner_id
        )

        active_examiners.append({
            'examiner_id': examiner_id,
            'examiner_name': (
                examiner.name if examiner else 'Unknown'
            ),
            'evaluated_bookings': count
        })

    return jsonify({

        'year': year,
        'month': month,
        'month_name': start_date.strftime('%B'),

        'period_start': start_date.isoformat(),
        'period_end': (
            end_date - timedelta(days=1)
        ).isoformat(),

        'generated_at': (
            student_current_ist().isoformat()
        ),

        'timezone': 'Asia/Kolkata',

        'admin_name': admin.name,
        'admin_email': admin.email,

        'total_bookings': len(records),

        'conducted_examinations': len(
            conducted_exam_ids
        ),

        'evaluated_students': len(
            evaluated_student_ids
        ),

        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'active_bookings': active_bookings,
        'evaluated_bookings': evaluated_bookings,
        'pending_evaluations': pending_evaluations,

        'most_active_examiners': active_examiners[:5]

    }), 200

# ==========================================================
# STUDENT ASYNCHRONOUS CSV EXPORT
# ==========================================================

# Convert Export Job into Dictionary

def export_job_to_dict(job):

    return {

        'id': job.id,

        'status': job.status,

        'file_name': job.file_name,

        'message': job.message,

        'created_at': (
            job.created_at.isoformat()
            if job.created_at else None
        ),

        'download_available': (
            job.status == 'completed'
            and bool(job.file_name)
        )

    }


# REQUEST STUDENT CSV EXPORT

@app.route('/api/student/exports', methods=['POST'])
@student_required
def request_student_export():

    student_id = int(get_jwt_identity())

    # Prevent simultaneous export requests

    try:

        db.session.rollback()

        db.session.execute(
            text('BEGIN IMMEDIATE')
        )

        existing_job = GradeXExportJob.query.filter(

            GradeXExportJob.user_id == student_id,

            GradeXExportJob.status.in_(
                ['pending', 'processing']
            )

        ).first()

        if existing_job:

            response = export_job_to_dict(existing_job)

            db.session.rollback()

            return jsonify({

                'message': (
                    'An export request is already in progress.'
                ),

                'export_job': response

            }), 409

        # Verify examination history exists

        history_exists = (
            get_student_history_query(student_id)
            .first()
        )

        if not history_exists:

            db.session.rollback()

            return jsonify({

                'message': (
                    'No examination history is available '
                    'for export.'
                )

            }), 400

        # Create export job

        job = GradeXExportJob(

            user_id=student_id,

            status='pending',

            file_name='',

            message='Export request has been queued.'

        )

        db.session.add(job)

        db.session.commit()

        job_id = job.id

    except Exception:

        db.session.rollback()

        app.logger.exception(
            'Unable to create export job.'
        )

        return jsonify({

            'message': 'Unable to create export request.'

        }), 500

    # Send task to Celery

    try:

        celery_app.send_task(

            'gradex.generate_student_csv',

            args=[job_id]

        )

    except Exception:

        db.session.rollback()

        job = db.session.get(
            GradeXExportJob,
            job_id
        )

        if job and job.status == 'pending':

            job.status = 'failed'

            job.message = (
                'Unable to queue export. Please try again.'
            )

            db.session.commit()

        app.logger.exception(
            'Unable to queue CSV export.'
        )

        return jsonify({

            'message': (
                'Export service is temporarily unavailable.'
            )

        }), 503

    db.session.refresh(job)

    return jsonify({

        'message': (
            'Export requested successfully. '
            'You will be notified when it is ready.'
        ),

        'export_job': export_job_to_dict(job)

    }), 202


# ==========================================================
# INTERNAL CSV EXPORT MANAGEMENT
# ==========================================================

@app.route(
    '/api/internal/exports/<int:job_id>/data',
    methods=['POST']
)
@internal_service_required
def get_internal_export_data(job_id):

    db.session.execute(text('BEGIN IMMEDIATE'))

    job = db.session.get(GradeXExportJob, job_id)

    if not job:

        db.session.rollback()

        return jsonify({
            'message': 'Export job not found.'
        }), 404

    if job.status != 'pending':

        db.session.rollback()

        return jsonify({
            'message': 'Export job is not pending.'
        }), 409

    student = db.session.get(
        GradeXUser,
        job.user_id
    )

    if (
        not student
        or student.role != 'student'
        or student.is_blocked
    ):

        job.status = 'failed'

        job.message = (
            'Student account is unavailable.'
        )

        db.session.commit()

        return jsonify({
            'message': 'Student account is unavailable.'
        }), 403

    # Retrieve student examination history

    bookings = (
        get_student_history_query(student.id)
        .order_by(
            GradeXSlot.slot_date.desc(),
            GradeXSlot.slot_time.desc()
        )
        .all()
    )

    records = []

    for booking in bookings:

        history = student_history_to_dict(booking)

        records.append({

            'student_id': student.id,

            'exam_name': history['exam_name'],

            'course_name': history['course_name'],

            'exam_date': history['slot_date'],

            'examiner_name': history['examiner_name'],

            'marks': (
                history['total_marks']
                if history['result_available']
                else None
            ),

            'status': history['booking_status']

        })

    job.status = 'processing'

    job.message = 'CSV export is being generated.'

    db.session.commit()

    return jsonify({

        'job_id': job.id,

        'student_id': student.id,

        'total_records': len(records),

        'records': records

    }), 200


# MARK EXPORT AS COMPLETED

@app.route(
    '/api/internal/exports/<int:job_id>/complete',
    methods=['POST']
)
@internal_service_required
def complete_internal_export(job_id):

    db.session.execute(text('BEGIN IMMEDIATE'))

    job = db.session.get(GradeXExportJob, job_id)

    if not job:

        db.session.rollback()

        return jsonify({
            'message': 'Export job not found.'
        }), 404

    # Prevent duplicate completion notifications

    if job.status == 'completed':

        response = export_job_to_dict(job)

        db.session.rollback()

        return jsonify({
            'message': 'Export already completed.',
            'export_job': response
        }), 200

    if job.status != 'processing':

        db.session.rollback()

        return jsonify({
            'message': 'Export job is not processing.'
        }), 409

    # Generate expected filename on the server

    file_name = (
        f'student_{job.user_id}_export_{job.id}.csv'
    )

    export_directory = os.path.join(
        app.root_path,
        'exports'
    )

    file_path = os.path.join(
        export_directory,
        file_name
    )

    if not os.path.isfile(file_path):

        db.session.rollback()

        return jsonify({
            'message': 'Generated CSV file not found.'
        }), 404

    # Update export job

    job.status = 'completed'

    job.file_name = file_name

    job.message = (
        'Examination history exported successfully.'
    )

    # Create student notification

    notification = GradeXAlert(

        user_id=job.user_id,

        message=(
            'Your examination history CSV export '
            'is ready. Visit Examination History '
            'to download the file.'
        ),

        is_read=False

    )

    db.session.add(notification)

    db.session.commit()

    return jsonify({

        'message': 'CSV export completed successfully.',

        'export_job': export_job_to_dict(job)

    }), 200


# MARK EXPORT AS FAILED

@app.route(
    '/api/internal/exports/<int:job_id>/fail',
    methods=['POST']
)
@internal_service_required
def fail_internal_export(job_id):

    db.session.execute(text('BEGIN IMMEDIATE'))

    job = db.session.get(GradeXExportJob, job_id)

    if not job:

        db.session.rollback()

        return jsonify({
            'message': 'Export job not found.'
        }), 404

    if job.status not in ['pending', 'processing']:

        db.session.rollback()

        return jsonify({
            'message': 'Export job is already finalized.'
        }), 409

    job.status = 'failed'

    job.file_name = ''

    job.message = (
        'Unable to generate CSV export. '
        'Please try again.'
    )

    notification = GradeXAlert(

        user_id=job.user_id,

        message=(
            'Your examination history export failed. '
            'Please request a new export.'
        ),

        is_read=False

    )

    db.session.add(notification)

    db.session.commit()

    return jsonify({

        'message': 'Export failure recorded.',

        'export_job': export_job_to_dict(job)

    }), 200

# ==========================================================
# STUDENT CSV EXPORT STATUS AND DOWNLOAD
# ==========================================================

# GET ALL STUDENT EXPORT JOBS

@app.route('/api/student/exports', methods=['GET'])
@student_required
def get_student_exports():

    student_id = int(get_jwt_identity())

    jobs = (

        GradeXExportJob.query

        .filter_by(user_id=student_id)

        .order_by(
            GradeXExportJob.created_at.desc(),
            GradeXExportJob.id.desc()
        )

        .all()

    )

    return jsonify({

        'total_exports': len(jobs),

        'pending_exports': sum(
            job.status == 'pending'
            for job in jobs
        ),

        'processing_exports': sum(
            job.status == 'processing'
            for job in jobs
        ),

        'completed_exports': sum(
            job.status == 'completed'
            for job in jobs
        ),

        'failed_exports': sum(
            job.status == 'failed'
            for job in jobs
        ),

        'exports': [

            export_job_to_dict(job)

            for job in jobs

        ]

    }), 200


# GET INDIVIDUAL EXPORT JOB STATUS

@app.route(
    '/api/student/exports/<int:job_id>',
    methods=['GET']
)
@student_required
def get_student_export_status(job_id):

    student_id = int(get_jwt_identity())

    job = GradeXExportJob.query.filter_by(

        id=job_id,

        user_id=student_id

    ).first()

    if not job:

        return jsonify({

            'message': 'Export job not found.'

        }), 404

    return jsonify({

        'export_job': export_job_to_dict(job)

    }), 200


# DOWNLOAD STUDENT CSV FILE

@app.route(
    '/api/student/exports/<int:job_id>/download',
    methods=['GET']
)
@student_required
def download_student_export(job_id):

    student_id = int(get_jwt_identity())

    # Verify export ownership

    job = GradeXExportJob.query.filter_by(

        id=job_id,

        user_id=student_id

    ).first()

    if not job:

        return jsonify({

            'message': 'Export job not found.'

        }), 404

    # Verify export completion

    if job.status != 'completed':

        return jsonify({

            'message': 'CSV export is not ready.'

        }), 409

    # Verify expected filename

    expected_file_name = (

        f'student_{student_id}_export_{job.id}.csv'

    )

    if job.file_name != expected_file_name:

        return jsonify({

            'message': 'Invalid export file.'

        }), 404

    # Locate generated CSV

    export_directory = os.path.join(

        app.root_path,

        'exports'

    )

    file_path = os.path.join(

        export_directory,

        expected_file_name

    )

    if (

        not os.path.isfile(file_path)

        or os.path.islink(file_path)

    ):

        return jsonify({

            'message': (
                'Export file is unavailable. '
                'Please request a new export.'
            )

        }), 404

    # Send CSV as downloadable attachment

    response = send_from_directory(

        export_directory,

        expected_file_name,

        as_attachment=True,

        download_name=(
            f'examination_history_{job.id}.csv'
        ),

        mimetype='text/csv'

    )

    response.headers['Cache-Control'] = (
        'private, no-store'
    )

    response.headers['X-Content-Type-Options'] = (
        'nosniff'
    )

    return response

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
    app.run(debug=True)
