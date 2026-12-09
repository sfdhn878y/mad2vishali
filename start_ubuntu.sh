#!/usr/bin/env bash

gradex_startup() {

    echo ""
    echo "========================================"
    echo " GradeX Ubuntu Environment Startup"
    echo "========================================"

    # --------------------------------------------------
    # Step 1: Locate project directory
    # --------------------------------------------------

    echo "[1/7] Locating project directory..."

    PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    cd "$PROJECT_DIR" || return 1

    if [ ! -f "app.py" ]; then
        echo "ERROR: app.py was not found."
        return 1
    fi

    echo "Project: $PROJECT_DIR"

    # --------------------------------------------------
    # Step 2: Activate virtual environment
    # --------------------------------------------------

    echo "[2/7] Activating Python virtual environment..."

    if [ ! -f "$HOME/gradex_env/bin/activate" ]; then
        echo "ERROR: GradeX virtual environment not found."
        return 1
    fi

    source "$HOME/gradex_env/bin/activate" || return 1

    python --version || return 1

    # --------------------------------------------------
    # Step 3: Load saved credentials
    # --------------------------------------------------

    echo "[3/7] Loading saved credentials..."

    if [ ! -f "$HOME/.gradex/credentials.env" ]; then
        echo "ERROR: Saved credentials file not found."
        return 1
    fi

    source "$HOME/.gradex/credentials.env" || return 1

    for variable in \
        SMTP_EMAIL \
        SMTP_PASSWORD \
        GRADEX_INTERNAL_API_KEY
    do

        if [ -z "${!variable}" ]; then
            echo "ERROR: $variable is missing."
            return 1
        fi

    done

    echo "Saved credentials loaded successfully."

    # --------------------------------------------------
    # Step 4: Start Redis
    # --------------------------------------------------

    echo "[4/7] Starting Redis server..."

    if [ "$(redis-cli ping 2>/dev/null)" != "PONG" ]; then

        sudo service redis-server start || return 1

    else

        echo "Redis is already running."

    fi

    if [ "$(redis-cli ping 2>/dev/null)" != "PONG" ]; then
        echo "ERROR: Redis server is unavailable."
        return 1
    fi

    echo "Redis server: PONG"

    # Verify all four Redis databases

    for database in 0 1 2 3
    do

        if [ "$(redis-cli -n "$database" ping 2>/dev/null)" != "PONG" ]; then
            echo "ERROR: Redis DB $database is unavailable."
            return 1
        fi

        echo "Redis DB $database: PONG"

    done

    # --------------------------------------------------
    # Step 5: Detect Windows gateway
    # --------------------------------------------------

    echo "[5/7] Detecting Windows gateway..."

    WINDOWS_HOST="$(ip -4 route show default | awk '{print $3; exit}')"

    if [ -z "$WINDOWS_HOST" ]; then
        echo "ERROR: Unable to detect Windows gateway."
        return 1
    fi

    export GRADEX_INTERNAL_API_URL="http://${WINDOWS_HOST}:5000"

    echo "Windows gateway: $WINDOWS_HOST"
    echo "Internal API URL: $GRADEX_INTERNAL_API_URL"

    # --------------------------------------------------
    # Step 6: Enable safe reminder testing
    # --------------------------------------------------

    echo "[6/7] Configuring safe reminder mode..."

    export GRADEX_REMINDER_TEST_MODE="${GRADEX_REMINDER_TEST_MODE:-true}"

    if [[ "$GRADEX_REMINDER_TEST_MODE" == "false" ]]; then
        echo "Reminder test mode: Disabled (Actual email delivery)"
    else
        echo "Reminder test mode: Enabled (Safe testing)"
    fi

    # --------------------------------------------------
    # Step 7: Verify internal API connectivity
    # --------------------------------------------------

    echo "[7/7] Verifying internal API connectivity..."

    if ! python -c "
from tasks import fetch_internal_api

result = fetch_internal_api('/api/internal/health')

if result.get('status') != 'healthy':
    raise RuntimeError('Internal API is unhealthy.')

print(result)
"
    then

        echo ""
        echo "ERROR: Internal API connectivity failed."
        echo "Verify that start_network.ps1 has completed."
        echo "Verify that the Flask backend is running."
        return 1

    fi

    echo ""
    echo "========================================"
    echo " GradeX Ubuntu Environment Ready"
    echo "========================================"

    echo "Python environment : Activated"
    echo "Saved credentials  : Loaded"
    echo "Redis server       : Running"
    echo "Internal API       : Healthy"
    if [[ "$GRADEX_REMINDER_TEST_MODE" == "false" ]]; then
        echo "Reminder test mode : Disabled (Actual email delivery)"
    else
        echo "Reminder test mode : Enabled (Safe testing)"
    fi
    echo ""
    echo "Celery Worker and Beat have not been started."

    return 0

}

# This script must be sourced so that environment
# variables remain available in the current terminal.

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then

    echo "Please execute this script using:"
    echo "source ./start_ubuntu.sh"
    exit 1

fi

gradex_startup