
import os
import json
import redis


# ==================================================
# Redis Configuration
# ==================================================

REDIS_URL = os.environ.get(
    'REDIS_CACHE_URL',
    'redis://localhost:6379/0'
)

CACHE_PREFIX = 'gradex:cache:'

COURSE_CACHE_TTL = 300
EXAM_CACHE_TTL = 120
SLOT_CACHE_TTL = 60
RUBRIC_CACHE_TTL = 300


redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2
)


# ==================================================
# Check Redis Connection
# ==================================================

def check_redis_connection():

    return redis_client.ping()


# ==================================================
# Generate Cache Key
# ==================================================

def generate_cache_key(*parts):

    return CACHE_PREFIX + ':'.join(
        str(part) for part in parts
    )


# ==================================================
# Retrieve Cached Data
# ==================================================

def get_cached_data(key):

    cached_value = redis_client.get(key)

    if cached_value is None:
        print(f'[CACHE MISS] {key}')
        return None

    data = json.loads(cached_value)

    print(f'[CACHE HIT] {key}')

    return data


# ==================================================
# Store Data in Cache
# ==================================================

def set_cached_data(key, data, ttl=120):

    serialized_data = json.dumps(data)

    redis_client.set(
        key,
        serialized_data,
        ex=ttl
    )

    print(f'[CACHE SET] {key} | TTL: {ttl}s')

    return True


# ==================================================
# Delete a Specific Cache Key
# ==================================================

def delete_cached_data(key):

    deleted = redis_client.delete(key)

    print(f'[CACHE DELETE] {key}')

    return deleted


# ==================================================
# Invalidate Cache Using a Pattern
# ==================================================

def invalidate_cache(pattern='*'):

    full_pattern = CACHE_PREFIX + pattern

    deleted_count = 0

    for key in redis_client.scan_iter(
        match=full_pattern,
        count=100
    ):

        deleted_count += redis_client.delete(key)

    print(
        f'[CACHE INVALIDATED] {full_pattern} | '
        f'Deleted: {deleted_count}'
    )

    return deleted_count


# ==================================================
# Clear GradeX Application Cache
# ==================================================

def clear_application_cache():

    return invalidate_cache('*')
