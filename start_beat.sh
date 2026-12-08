#!/usr/bin/env bash

set -e

echo ""
echo "========================================"
echo " GradeX Celery Beat Startup"
echo "========================================"

# --------------------------------------------------
# Step 1: Locate project directory
# --------------------------------------------------

echo "[1/6] Locating project directory..."

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$PROJECT_DIR"

if [ ! -f "start_ubuntu.sh" ]; then
    echo "ERROR: start_ubuntu.sh was not found."
    exit 1
fi

echo "Project: $PROJECT_DIR"

# --------------------------------------------------
# Step 2: Prepare Ubuntu environment
# --------------------------------------------------

echo "[2/6] Preparing Ubuntu environment..."

source ./start_ubuntu.sh || exit 1

# --------------------------------------------------
# Step 3: Verify Celery configuration
# --------------------------------------------------

echo "[3/6] Checking Celery configuration..."

python -m celery --version

if [ ! -f "celery_config.py" ]; then
    echo "ERROR: celery_config.py was not found."
    exit 1
fi

python -c "
from celery_config import celery_app

schedule = celery_app.conf.beat_schedule

print('Timezone:', celery_app.conf.timezone)
print('Scheduled tasks:', len(schedule))

if not schedule:
    print('No periodic tasks are currently configured.')
else:
    for name, details in schedule.items():
        print('Schedule:', name)
        print('Task:', details.get('task'))
        print('Timing:', details.get('schedule'))
"

# --------------------------------------------------
# Step 4: Check existing Celery Beat
# --------------------------------------------------

echo "[4/6] Checking existing Celery Beat..."

if pgrep -f '[c]elery.*celery_config[.]celery_app.*beat' > /dev/null
then

    echo "A GradeX Celery Beat instance appears to be running."
    echo "Stop the existing scheduler before starting another."

    exit 1

fi

echo "No existing GradeX Celery Beat detected."

# --------------------------------------------------
# Step 5: Prepare scheduler storage
# --------------------------------------------------

echo "[5/6] Preparing scheduler storage..."

SCHEDULE_FILE="$HOME/gradex-celerybeat-schedule"

echo "Schedule file: $SCHEDULE_FILE"

# --------------------------------------------------
# Step 6: Start Celery Beat
# --------------------------------------------------

echo "[6/6] Starting Celery Beat..."

echo ""
echo "========================================"
echo " GradeX Celery Beat Starting"
echo "========================================"

echo "Broker       : Redis DB 1"
echo "Timezone     : Asia/Kolkata"
echo "Schedule file: $SCHEDULE_FILE"
echo ""
echo "Press Ctrl+C to stop Celery Beat."
echo ""

exec python -m celery \
    -A celery_config.celery_app \
    beat \
    --loglevel=info \
    --schedule="$SCHEDULE_FILE"