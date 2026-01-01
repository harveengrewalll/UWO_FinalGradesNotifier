#!/bin/bash
# StudentCentre Notifier Uninstallation Script

set -e

echo "=========================================="
echo "StudentCentre Notifier - Uninstall"
echo "=========================================="
echo ""

PLIST_PATH="$HOME/Library/LaunchAgents/com.studentcentre.notifier.plist"

if [ ! -f "$PLIST_PATH" ]; then
    echo "✓ Service is not installed (plist not found)"
    exit 0
fi

# Unload the service
echo "✓ Stopping service..."
launchctl unload "$PLIST_PATH" 2>/dev/null || true

# Remove the plist file
echo "✓ Removing LaunchAgent plist..."
rm -f "$PLIST_PATH"

echo ""
echo "✅ Uninstallation complete!"
echo ""
echo "The service has been removed and will no longer run on login."
echo "Your grades data and auth files have been preserved."
echo ""
