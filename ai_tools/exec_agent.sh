#!/bin/bash

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="/var/log/vhno"
VENV_DIR="$SCRIPT_DIR/.venv"
PYTHON_FILE="$SCRIPT_DIR/agent_main.py"
PID_FILE="$LOG_DIR/.vhno_agent.pid"
LOG_FILE="$LOG_DIR/vhno_console_agent.log"

start() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "Agent is already running (PID: $PID)"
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
        echo "Agent started successfully (PID: $PID)"
    else
        echo "Failed to start Agent"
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
            echo "Agent stopped (PID: $PID)"
            return 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    PID=$(ps aux | grep "[p]ython.*agent_main.py" | awk '{print $2}')
    if [ -n "$PID" ]; then
        kill "$PID"
        sleep 1
        if ps -p "$PID" > /dev/null 2>&1; then
            kill -9 "$PID"
        fi
        echo "Agent stopped (PID: $PID)"
    else
        echo "Agent is not running"
    fi
}

status() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if ps -p "$PID" > /dev/null 2>&1; then
            echo "Agent is running (PID: $PID)"
            return 0
        else
            rm -f "$PID_FILE"
        fi
    fi

    PID=$(ps aux | grep "[p]ython.*agent_main.py" | awk '{print $2}')
    if [ -n "$PID" ]; then
        echo "Agent is running (PID: $PID)"
    else
        echo "Agent is not running"
    fi
}

restart() {
    echo "Restarting Agent..."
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
