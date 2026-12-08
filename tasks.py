import os
import json
import urllib.request

from celery_config import celery_app
from email_service import send_email


# ==========================================================
# CELERY CONNECTION TEST TASK
# ==========================================================

@celery_app.task(name='gradex.test_task')
def test_task(a, b):

    result = a + b

    return {
        'message': 'GradeX background task executed successfully',
        'a': a,
        'b': b,
        'result': result
    }


# ==========================================================
# INTERNAL API REQUEST HELPER
# ==========================================================

def fetch_internal_api(endpoint):

    base_url = os.environ.get(
        'GRADEX_INTERNAL_API_URL', ''
    ).rstrip('/')

    api_key = os.environ.get(
        'GRADEX_INTERNAL_API_KEY', ''
    )

    if not base_url or not api_key:
        raise RuntimeError(
            'Internal API configuration is missing.'
        )

    request = urllib.request.Request(
        base_url + endpoint,
        headers={
            'X-Internal-API-Key': api_key,
            'Accept': 'application/json'
        },
        method='GET'
    )

    with urllib.request.urlopen(
        request, timeout=15
    ) as response:

        return json.load(response)


# ==========================================================
# PREPARE EXAMINATION REMINDER EMAIL
# ==========================================================

def build_reminder_email(reminder):

    subject = (
        f"GradeX Examination Reminder - "
        f"{reminder['exam_name']}"
    )

    body = f"""
Dear {reminder['student_name']},

This is a reminder regarding your upcoming examination.

EXAMINATION DETAILS
------------------------------
Examination: {reminder['exam_name']}
Course: {reminder['course_name']}
Examination Type: {reminder['exam_type']}
Date: {reminder['exam_date']}
Start Time: {reminder['start_time']} IST
End Time: {reminder['end_time']} IST
Examiner: {reminder['examiner_name']}
Booking ID: {reminder['booking_id']}

Meeting Link:
{reminder['meeting_link'] or 'Please check the GradeX portal.'}

Instructions:
{reminder['instructions'] or 'Please follow the examination guidelines.'}

Kindly be available before your scheduled examination time.

Best wishes for your examination!

Regards,
GradeX Examination Portal

This is an automatically generated email.
"""

    return subject, body.strip()


# ==========================================================
# DAILY EXAMINATION REMINDER TASK
# ==========================================================

@celery_app.task(name='gradex.send_daily_reminders')
def send_daily_reminders():

    # Retrieve upcoming examination bookings
    data = fetch_internal_api(
        '/api/internal/reminders/upcoming'
    )

    reminders = data['reminders']

    # Safe testing mode is enabled by default
    test_mode = (
        os.environ.get(
            'GRADEX_REMINDER_TEST_MODE', 'true'
        ).lower() != 'false'
    )

    test_email = os.environ.get(
        'SMTP_EMAIL', ''
    ).strip()

    if test_mode and not test_email:
        raise RuntimeError(
            'Test recipient email is not configured.'
        )

    sent_count = 0
    failed_count = 0
    failures = []

    for reminder in reminders:

        try:

            # Redirect emails to our own Gmail during testing
            recipient = (
                test_email
                if test_mode
                else reminder['student_email']
            )

            subject, body = build_reminder_email(
                reminder
            )

            if test_mode:
                subject = '[TEST] ' + subject

            send_email(
                recipient=recipient,
                subject=subject,
                body=body
            )

            sent_count += 1

        except Exception as error:

            failed_count += 1

            failures.append({
                'booking_id': reminder['booking_id'],
                'error_type': type(error).__name__
            })

    return {
        'message': 'Daily examination reminder task completed.',
        'date': data['date'],
        'test_mode': test_mode,
        'total_reminders': len(reminders),
        'emails_sent': sent_count,
        'emails_failed': failed_count,
        'failures': failures
    }