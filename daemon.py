#!/usr/bin/env python3
"""
StudentCentre Notifier Daemon

This is the main background service that runs continuously and periodically
checks for grade updates. It's designed to be run as a macOS LaunchAgent.

Key Features:
- Runs in the background automatically on login
- Checks grades at random intervals (2-6 hours apart)
- Only checks during active hours (8 AM - 10 PM)
- Logs all activity for debugging
- Handles errors gracefully and continues running

Configuration:
- MIN_CHECK_INTERVAL: Minimum time between checks (seconds)
- MAX_CHECK_INTERVAL: Maximum time between checks (seconds)
- Active hours: 8 AM to 10 PM

⚠️  IMPORTANT:
   - Make sure check_grades.py is properly configured with your phone number
   - Run save_session.py first to authenticate
   - Logs are saved to daemon.log
"""
import random
import time
import logging
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from check_grades import check_grades

# ============= CONFIGURATION =============
# Adjust these values to customize the daemon behavior

LOG_FILE = "daemon.log"

# Minimum time between grade checks (in seconds)
# Default: 2 hours
MIN_CHECK_INTERVAL = 2 * 60 * 60

# Maximum time between grade checks (in seconds)
# Default: 6 hours
MAX_CHECK_INTERVAL = 6 * 60 * 60

# Target number of checks per day (approximately)
CHECKS_PER_DAY = 3

# =========================================

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)


def calculate_next_check_time():
    """Calculate when the next check should occur (random time between min and max interval)"""
    interval = random.randint(MIN_CHECK_INTERVAL, MAX_CHECK_INTERVAL)
    next_check = datetime.now() + timedelta(seconds=interval)
    return next_check, interval


def is_active_hours():
    """Check if current time is within active hours (8 AM - 10 PM)"""
    current_hour = datetime.now().hour
    return 8 <= current_hour < 22


def main():
    """Main daemon loop"""
    logging.info("=" * 60)
    logging.info("StudentCentre Notifier Daemon Started")
    logging.info(f"PID: {os.getpid()}")
    logging.info(f"Working directory: {os.getcwd()}")
    logging.info("=" * 60)
    
    # Perform initial check after a short delay
    logging.info("Waiting 30 seconds before first check...")
    time.sleep(30)
    
    while True:
        try:
            # Only check during active hours
            if is_active_hours():
                logging.info("Starting grade check...")
                success = check_grades()
                
                if success:
                    logging.info("Grade check completed successfully")
                else:
                    logging.warning("Grade check failed or session expired")
            else:
                current_time = datetime.now().strftime("%I:%M %p")
                logging.info(f"Outside active hours ({current_time}). Skipping check.")
            
            # Calculate next check time
            next_check, interval = calculate_next_check_time()
            hours = interval / 3600
            logging.info(f"Next check scheduled in {hours:.1f} hours at {next_check.strftime('%I:%M %p')}")
            
            # Sleep until next check
            time.sleep(interval)
            
        except KeyboardInterrupt:
            logging.info("Daemon stopped by user")
            break
        except Exception as e:
            logging.error(f"Unexpected error in daemon loop: {e}")
            logging.info("Waiting 10 minutes before retrying...")
            time.sleep(600)  # Wait 10 minutes before retrying


if __name__ == "__main__":
    main()
