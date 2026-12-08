import os
import json
import urllib.request

from celery_config import celery_app
from email_service import send_email

from reminder_service import (
    check_reminder_redis,
    generate_reminder_key,
    is_reminder_sent,
    acquire_reminder_lock,
    mark_reminder_sent,
    release_reminder_lock
)


# --------------------------------------------------
# Celery Test Task
# --------------------------------------------------

@celery_app.task(name="gradex.test_task")
def test_task(a, b):

    result = a + b

    return {
        "message": "GradeX background task executed successfully",
        "a": a,
        "b": b,
        "result": result
    }


# --------------------------------------------------
# Protected Internal API Communication
# --------------------------------------------------

def fetch_internal_api(endpoint):

    base_url = os.environ.get(
        "GRADEX_INTERNAL_API_URL", ""
    ).rstrip("/")

    api_key = os.environ.get(
        "GRADEX_INTERNAL_API_KEY", ""
    )

    if not base_url or not api_key:
        raise RuntimeError(
            "Internal API configuration is missing."
        )

    request = urllib.request.Request(
        base_url + endpoint,
        headers={
            "X-Internal-API-Key": api_key,
            "Accept": "application/json"
        },
        method="GET"
    )

    with urllib.request.urlopen(
        request,
        timeout=15
    ) as response:

        return json.load(response)


# --------------------------------------------------
# Examination Reminder Email
# --------------------------------------------------

def build_reminder_email(reminder):

    subject = (
        "GradeX Examination Reminder - "
        f"{reminder['exam_name']}"
    )

    meeting_link = (
        reminder.get("meeting_link")
        or "Not provided"
    )

    instructions = (
        reminder.get("instructions")
        or "Please attend the examination on time."
    )

    body = f"""
Dear {reminder['student_name']},

This is a reminder regarding your upcoming examination.

Examination Details
----------------------------

Examination: {reminder['exam_name']}
Course: {reminder['course_name']}
Examination Type: {reminder['exam_type']}
Date: {reminder['exam_date']}
Start Time: {reminder['start_time']} IST
End Time: {reminder['end_time']} IST
Examiner: {reminder['examiner_name']}
Booking ID: {reminder['booking_id']}

Meeting Link:
{meeting_link}

Instructions:
{instructions}

Please ensure that you are available at the scheduled time.

Regards,
GradeX Examination Portal

This is an automatically generated email.
""".strip()

    return subject, body


# --------------------------------------------------
# Daily Examination Reminder Task
# --------------------------------------------------

@celery_app.task(name="gradex.send_daily_reminders")
def send_daily_reminders():

    data = fetch_internal_api(
        "/api/internal/reminders/upcoming"
    )

    reminders = data["reminders"]

    test_mode = (
        os.environ.get(
            "GRADEX_REMINDER_TEST_MODE",
            "true"
        ).lower() != "false"
    )

    test_email = os.environ.get(
        "SMTP_EMAIL", ""
    ).strip()

    if test_mode and not test_email:
        raise RuntimeError(
            "Test email configuration is missing."
        )

    # Do not send reminders without Redis protection.

    if not check_reminder_redis():
        raise RuntimeError(
            "Reminder Redis service is unavailable."
        )

    sent_count = 0
    failed_count = 0
    duplicate_count = 0
    locked_count = 0
    tracking_error_count = 0

    failures = []
    tracking_errors = []

    for reminder in reminders:

        lock = None
        email_accepted = False

        try:

            reminder_key = generate_reminder_key(
                reminder,
                test_mode=test_mode
            )

            # First duplicate check

            if is_reminder_sent(reminder_key):

                duplicate_count += 1
                continue

            # Acquire exclusive processing lock

            lock = acquire_reminder_lock(
                reminder_key
            )

            if lock is None:

                locked_count += 1
                continue

            # Second duplicate check after locking

            if is_reminder_sent(reminder_key):

                duplicate_count += 1
                continue

            # Select recipient

            if test_mode:
                recipient = test_email
            else:
                recipient = reminder["student_email"]

            subject, body = build_reminder_email(
                reminder
            )

            if test_mode:
                subject = "[TEST] " + subject

            # Send email

            send_email(
                recipient=recipient,
                subject=subject,
                body=body
            )

            email_accepted = True
            sent_count += 1

            # Record successful SMTP submission

            mark_reminder_sent(
                reminder_key,
                lock
            )

        except Exception as error:

            if email_accepted:

                tracking_error_count += 1

                tracking_errors.append({
                    "booking_id": reminder["booking_id"],
                    "stage": "mark_sent",
                    "error_type": type(error).__name__
                })

            else:

                failed_count += 1

                failures.append({
                    "booking_id": reminder["booking_id"],
                    "error_type": type(error).__name__
                })

        finally:

            if lock is not None:

                try:

                    released = release_reminder_lock(lock)

                    if not released:

                        tracking_error_count += 1

                        tracking_errors.append({
                            "booking_id": reminder["booking_id"],
                            "stage": "release_lock",
                            "error_type": "LockNotOwned"
                        })

                except Exception as error:

                    tracking_error_count += 1

                    tracking_errors.append({
                        "booking_id": reminder["booking_id"],
                        "stage": "release_lock",
                        "error_type": type(error).__name__
                    })

    return {
        "message": "Daily examination reminder task completed.",
        "date": data["date"],
        "test_mode": test_mode,
        "total_reminders": len(reminders),
        "emails_sent": sent_count,
        "emails_failed": failed_count,
        "duplicates_skipped": duplicate_count,
        "locked_reminders_skipped": locked_count,
        "tracking_error_count": tracking_error_count,
        "failures": failures,
        "tracking_errors": tracking_errors
    }