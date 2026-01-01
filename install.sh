#!/bin/bash
# StudentCentre Notifier Installation Script
# This script sets up the LaunchAgent to run automatically on login

set -e  # Exit on error

echo "=========================================="
echo "StudentCentre Notifier - Installation"
echo "=========================================="
echo ""

# Get absolute paths
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
DAEMON_PATH="$SCRIPT_DIR/daemon.py"
PLIST_TEMPLATE="$SCRIPT_DIR/com.studentcentre.notifier.plist"
PLIST_DEST="$HOME/Library/LaunchAgents/com.studentcentre.notifier.plist"
LAUNCHAGENTS_DIR="$HOME/Library/LaunchAgents"

# Detect Python path
if [ -f "$SCRIPT_DIR/.venv/bin/python" ]; then
    PYTHON_PATH="$SCRIPT_DIR/.venv/bin/python"
    echo "✓ Found virtual environment Python: $PYTHON_PATH"
elif command -v python3 &> /dev/null; then
    PYTHON_PATH=$(command -v python3)
    echo "✓ Using system Python3: $PYTHON_PATH"
else
    echo "✗ Error: Python3 not found. Please install Python 3."
    exit 1
fi

# Verify Python version
PYTHON_VERSION=$("$PYTHON_PATH" --version 2>&1 | cut -d' ' -f2)
echo "  Python version: $PYTHON_VERSION"

# Check if required files exist
if [ ! -f "$DAEMON_PATH" ]; then
    echo "✗ Error: daemon.py not found at $DAEMON_PATH"
    exit 1
fi

if [ ! -f "$SCRIPT_DIR/check_grades.py" ]; then
    echo "✗ Error: check_grades.py not found"
    exit 1
fi

if [ ! -f "$SCRIPT_DIR/auth_state.json" ]; then
    echo ""
    echo "⚠️  Warning: auth_state.json not found"
    echo "   You need to run save_session.py first to authenticate:"
    echo "   $PYTHON_PATH $SCRIPT_DIR/save_session.py"
    echo ""
    read -p "Continue installation anyway? (y/n) " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$LAUNCHAGENTS_DIR"
echo "✓ LaunchAgents directory ready"

# Create plist file with correct paths
echo "✓ Creating plist file..."
sed -e "s|PYTHON_PATH_PLACEHOLDER|$PYTHON_PATH|g" \
    -e "s|DAEMON_PATH_PLACEHOLDER|$DAEMON_PATH|g" \
    -e "s|PROJECT_PATH_PLACEHOLDER|$SCRIPT_DIR|g" \
    -e "s|STDOUT_LOG_PLACEHOLDER|$SCRIPT_DIR/stdout.log|g" \
    -e "s|STDERR_LOG_PLACEHOLDER|$SCRIPT_DIR/stderr.log|g" \
    "$PLIST_TEMPLATE" > "$PLIST_DEST"

echo "✓ Plist file created at: $PLIST_DEST"

# Unload existing service if running
if launchctl list | grep -q "com.studentcentre.notifier"; then
    echo "✓ Stopping existing service..."
    launchctl unload "$PLIST_DEST" 2>/dev/null || true
fi

# Load the LaunchAgent
echo "✓ Loading LaunchAgent..."
launchctl load "$PLIST_DEST"

# Give it a moment to start
sleep 2

# Check if service is running
if launchctl list | grep -q "com.studentcentre.notifier"; then
    echo ""
    echo "=========================================="
    echo "✅ Installation successful!"
    echo "=========================================="
    echo ""
    echo "The StudentCentre Notifier is now running as a background service."
    echo "It will automatically start when you log in."
    echo ""
    echo "Useful commands:"
    echo "  • Check status:  launchctl list | grep studentcentre"
    echo "  • View logs:     tail -f $SCRIPT_DIR/daemon.log"
    echo "  • Stop service:  launchctl unload $PLIST_DEST"
    echo "  • Start service: launchctl load $PLIST_DEST"
    echo "  • Uninstall:     ./uninstall.sh"
    echo ""
    echo "Log files location:"
    echo "  • Daemon log: $SCRIPT_DIR/daemon.log"
    echo "  • Main log:   $SCRIPT_DIR/notifier.log"
    echo "  • Stdout:     $SCRIPT_DIR/stdout.log"
    echo "  • Stderr:     $SCRIPT_DIR/stderr.log"
    echo ""
else
    echo ""
    echo "⚠️  Warning: Service may not have started correctly."
    echo "   Check the error log: cat $SCRIPT_DIR/stderr.log"
    echo ""
    exit 1
fi
