import os
import json
import hashlib
import redis


REMINDER_REDIS_URL = os.environ.get(
    "REMINDER_REDIS_URL",
    "redis://localhost:6379/3"
)

REMINDER_PREFIX = "gradex:reminder:"

REMINDER_TTL = 7 * 24 * 60 * 60

REMINDER_LOCK_TTL = 300


reminder_redis = redis.Redis.from_url(
    REMINDER_REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)


def check_reminder_redis():
    return reminder_redis.ping()


def generate_reminder_key(reminder, test_mode=True):

    mode = "test" if test_mode else "live"

    schedule = {
        "booking_id": reminder["booking_id"],
        "slot_id": reminder["slot_id"],
        "exam_date": reminder["exam_date"],
        "start_time": reminder["start_time"],
        "end_time": reminder["end_time"],
        "examiner_id": reminder["examiner_id"]
    }

    schedule_json = json.dumps(
        schedule,
        sort_keys=True
    )

    fingerprint = hashlib.sha256(
        schedule_json.encode("utf-8")
    ).hexdigest()

    return (
        f"{REMINDER_PREFIX}"
        f"{mode}:{fingerprint}"
    )


def is_reminder_sent(reminder_key):

    return bool(
        reminder_redis.exists(
            f"{reminder_key}:sent"
        )
    )


def acquire_reminder_lock(reminder_key):

    lock = reminder_redis.lock(
        name=f"{reminder_key}:lock",
        timeout=REMINDER_LOCK_TTL,
        blocking=False
    )

    if lock.acquire():
        return lock

    return None


def mark_reminder_sent(reminder_key, lock):

    script = """
    if redis.call('GET', KEYS[1]) == ARGV[1] then
        redis.call(
            'SET', KEYS[2], 'sent', 'EX', ARGV[2]
        )
        return 1
    end
    return 0
    """

    result = reminder_redis.eval(
        script,
        2,
        lock.name,
        f"{reminder_key}:sent",
        lock.local.token,
        REMINDER_TTL
    )

    if result != 1:
        raise RuntimeError(
            "Reminder lock ownership was lost."
        )

    return True


def release_reminder_lock(lock):

    if lock is None:
        return False

    try:
        lock.release()
        return True

    except redis.exceptions.LockNotOwnedError:
        return False