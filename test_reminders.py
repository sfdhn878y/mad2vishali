
import unittest
import uuid
from unittest.mock import patch

from tasks import send_daily_reminders

from reminder_service import (
    reminder_redis,
    generate_reminder_key,
    acquire_reminder_lock,
    release_reminder_lock
)


class TestDailyReminders(unittest.TestCase):

    def setUp(self):

        self.reminder = {
            "booking_id": uuid.uuid4().int,
            "student_id": 1,
            "student_name": "Test Student",
            "student_email": "student@example.com",
            "exam_id": 1,
            "exam_name": "Digital Electronics",
            "exam_type": "Viva",
            "course_name": "Electronics",
            "slot_id": 1,
            "exam_date": "2026-12-09",
            "start_time": "10:00",
            "end_time": "10:30",
            "examiner_id": 2,
            "examiner_name": "Test Examiner",
            "meeting_link": "",
            "instructions": "Attend on time",
            "booking_status": "Booked"
        }

        self.keys = set()

        self.register_keys(self.reminder)

        self.env_patch = patch.dict(
            "os.environ",
            {
                "GRADEX_REMINDER_TEST_MODE": "true",
                "SMTP_EMAIL": "test@example.com"
            }
        )

        self.env_patch.start()
        self.addCleanup(self.env_patch.stop)

        self.api_patch = patch(
            "tasks.fetch_internal_api",
            return_value={
                "date": "2026-12-09",
                "timezone": "Asia/Kolkata",
                "total_reminders": 1,
                "reminders": [self.reminder]
            }
        )

        self.mock_api = self.api_patch.start()
        self.addCleanup(self.api_patch.stop)

        self.email_patch = patch(
            "tasks.send_email",
            return_value=True
        )

        self.mock_email = self.email_patch.start()
        self.addCleanup(self.email_patch.stop)

    def register_keys(self, reminder):

        for test_mode in (True, False):

            key = generate_reminder_key(
                reminder,
                test_mode
            )

            self.keys.add(key)

    def tearDown(self):

        for key in self.keys:

            reminder_redis.delete(
                key + ":sent",
                key + ":lock"
            )

    # Test 1: First reminder is sent

    def test_first_reminder(self):

        result = send_daily_reminders()

        self.assertEqual(result["emails_sent"], 1)
        self.assertEqual(result["emails_failed"], 0)
        self.assertEqual(result["duplicates_skipped"], 0)

        self.mock_email.assert_called_once()

    # Test 2: Duplicate reminder is prevented

    def test_duplicate_reminder(self):

        first = send_daily_reminders()
        second = send_daily_reminders()

        self.assertEqual(first["emails_sent"], 1)
        self.assertEqual(second["emails_sent"], 0)
        self.assertEqual(second["duplicates_skipped"], 1)

        self.mock_email.assert_called_once()

    # Test 3: Locked reminder is skipped

    def test_simultaneous_lock(self):

        key = generate_reminder_key(
            self.reminder,
            True
        )

        lock = acquire_reminder_lock(key)

        self.assertIsNotNone(lock)

        try:

            result = send_daily_reminders()

            self.assertEqual(result["emails_sent"], 0)

            self.assertEqual(
                result["locked_reminders_skipped"],
                1
            )

            self.mock_email.assert_not_called()

        finally:

            release_reminder_lock(lock)

    # Test 4: Failed email can be retried

    def test_failed_email_recovery(self):

        self.mock_email.side_effect = RuntimeError(
            "Simulated email failure"
        )

        first = send_daily_reminders()

        self.assertEqual(first["emails_sent"], 0)
        self.assertEqual(first["emails_failed"], 1)

        self.mock_email.side_effect = None
        self.mock_email.return_value = True

        second = send_daily_reminders()

        self.assertEqual(second["emails_sent"], 1)
        self.assertEqual(second["emails_failed"], 0)

        self.assertEqual(self.mock_email.call_count, 2)

    # Test 5: Test and live reminders are independent

    def test_test_live_separation(self):

        first = send_daily_reminders()

        self.assertEqual(first["emails_sent"], 1)

        with patch.dict(
            "os.environ",
            {"GRADEX_REMINDER_TEST_MODE": "false"}
        ):

            second = send_daily_reminders()

        self.assertEqual(second["emails_sent"], 1)
        self.assertEqual(second["duplicates_skipped"], 0)

        self.assertEqual(self.mock_email.call_count, 2)

    # Test 6: Rescheduled examination gets a new reminder

    def test_rescheduled_examination(self):

        first = send_daily_reminders()

        self.assertEqual(first["emails_sent"], 1)

        updated_reminder = self.reminder.copy()

        updated_reminder["start_time"] = "11:00"
        updated_reminder["end_time"] = "11:30"

        self.register_keys(updated_reminder)

        self.mock_api.return_value = {
            "date": "2026-12-09",
            "timezone": "Asia/Kolkata",
            "total_reminders": 1,
            "reminders": [updated_reminder]
        }

        second = send_daily_reminders()

        self.assertEqual(second["emails_sent"], 1)
        self.assertEqual(second["duplicates_skipped"], 0)

        self.assertEqual(self.mock_email.call_count, 2)

    # Test 7: Redis failure prevents unsafe email sending

    def test_redis_unavailable(self):

        with patch(
            "tasks.check_reminder_redis",
            side_effect=ConnectionError(
                "Simulated Redis failure"
            )
        ):

            with self.assertRaises(ConnectionError):

                send_daily_reminders()

        self.mock_email.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
