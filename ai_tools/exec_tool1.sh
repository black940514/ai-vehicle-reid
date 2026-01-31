#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="/var/log/vhno"
VENV_DIR="$SCRIPT_DIR/.venv"
PYTHON_FILE="$SCRIPT_DIR/tool1_main.py"
PID_FILE="$LOG_DIR/.vhno_tool1.pid"
LOG_FILE="$LOG_DIR/vhno_console_tool1.log"

start() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "Tool1 is already running (PID: $PID)"
            return 1
        fi
    fi

    if [ ! -d "$VENV_DIR" ]; then
        echo "Error: Virtual environment not found at $VENV_DIR"
        return 1
    fi

    source "$VENV_DIR/bin/activate"

    nohup python "$PYTHON_FILE" > "$LOG_FILE" 2>&1 &
    PID=$!
    echo $PID > "$PID_FILE"

    sleep 1
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "Tool1 started successfully (PID: $PID)"
    else
        echo "Failed to start Tool1"
        rm -f "$PID_FILE"
        return 1
    fi
}

stop() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            kill "$PID"
            sleep 1
            if ps -p "$PID" > /dev/null 2>&1; then
                kill -9 "$PID"
            fi
            rm -f "$PID_FILE"
            echo "Tool1 stopped (PID: $PID)"
            return 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    PID=$(ps aux | grep "[p]ython.*tool1_main.py" | awk '{print $2}')
    if [ -n "$PID" ]; then
        kill "$PID"
        sleep 1
        if ps -p "$PID" > /dev/null 2>&1; then
            kill -9 "$PID"
        fi
        echo "Tool1 stopped (PID: $PID)"
    else
        echo "Tool1 is not running"
    fi
}

status() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "Tool1 is running (PID: $PID)"
            return 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    PID=$(ps aux | grep "[p]ython.*tool1_main.py" | awk '{print $2}')
    if [ -n "$PID" ]; then
        echo "Tool1 is running (PID: $PID)"
    else
        echo "Tool1 is not running"
    fi
}

restart() {
    echo "Restarting Tool1..."
    stop
    sleep 1
    start
}

case "$1" in
    start)
        start
        ;;
    stop)
        stop
        ;;
    status)
        status
        ;;
    restart)
        restart
        ;;
    *)
        echo "Usage: $0 {start|stop|status|restart}"
        exit 1
        ;;
esac
