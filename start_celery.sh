#!/usr/bin/env bash

set -e

echo ""
echo "========================================"
echo " GradeX Celery Worker Startup"
echo "========================================"

# --------------------------------------------------
# Step 1: Locate project directory
# --------------------------------------------------

echo "[1/5] Locating project directory..."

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

echo "[2/5] Preparing Ubuntu environment..."

source ./start_ubuntu.sh || exit 1

# --------------------------------------------------
# Step 3: Verify Celery installation
# --------------------------------------------------

echo "[3/5] Checking Celery installation..."

python -m celery --version

if [ ! -f "celery_config.py" ]; then
    echo "ERROR: celery_config.py was not found."
    exit 1
fi

if [ ! -f "tasks.py" ]; then
    echo "ERROR: tasks.py was not found."
    exit 1
fi

python -c "
from celery_config import celery_app
import tasks

required_tasks = [
    'gradex.test_task',
    'gradex.send_daily_reminders'
]

for task_name in required_tasks:
    if task_name not in celery_app.tasks:
        raise RuntimeError(f'Missing task: {task_name}')

    print(f'Task registered: {task_name}')
"

# --------------------------------------------------
# Step 4: Check for existing Celery Worker
# --------------------------------------------------

echo "[4/5] Checking existing Celery Worker..."

if pgrep -f '[c]elery.*celery_config[.]celery_app.*worker' > /dev/null
then

    echo "A GradeX Celery Worker appears to be running."
    echo "Stop the existing worker before starting another."

    exit 1

fi

echo "No existing GradeX Celery Worker detected."

# --------------------------------------------------
# Step 5: Start Celery Worker
# --------------------------------------------------

echo "[5/5] Starting Celery Worker..."

echo ""
echo "========================================"
echo " GradeX Celery Worker Starting"
echo "========================================"

echo "Broker       : Redis DB 1"
echo "Results      : Redis DB 2"
echo "Worker pool  : prefork"
echo "Concurrency  : 1"
echo "Reminder mode: Test"
echo ""
echo "Press Ctrl+C to stop the worker."
echo ""

exec python -m celery \
    -A celery_config.celery_app \
    worker \
    --loglevel=info \
    --pool=prefork \
    --concurrency=1