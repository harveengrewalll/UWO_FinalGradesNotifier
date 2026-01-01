# 🎓 StudentCentre Notifier (UWO)

Automated grade monitoring for the Western University (UWO) Student Centre, with macOS notifications and free SMS alerts.
Runs quietly in the background and notifies you the moment a new grade appears.

## ✨ Key Features

🔔 **Instant Grade Alerts** — Receive notifications as soon as a grade is posted — no manual refreshing.

📱 **Free SMS Notifications (No Twilio)** — Uses the macOS Messages app to send SMS at no cost.

🖥️ **macOS Native Notifications** — Local system notifications for immediate visibility.

🔐 **Duo-Compatible Authentication** — Reuses your authenticated browser session securely.

🚀 **Runs Automatically in the Background** — Installs as a macOS LaunchAgent and starts on login.

⏱️ **Smart & Randomized Checks** — Checks at random intervals within configurable bounds, only during active hours.

🧠 **Session Expiry Detection** — Automatically detects expired sessions and prompts re-authentication.

📝 **Detailed Logging** — Full visibility into checks, notifications, and errors.

## 🧩 How It Works (High-Level)

1. You authenticate once with the UWO Student Centre (including Duo).
2. Your authenticated browser session is saved locally.
3. A background service periodically checks the Grades page.
4. New grades trigger:
   - macOS notifications
   - SMS messages via Messages.app
5. If your session expires, you're notified to re-authenticate.
6. All processing happens locally on your machine.

## 🖥️ Requirements

- macOS 10.12+
- Python 3.8 or newer
- Google Chrome (recommended)
- Playwright
- Access to UWO Student Centre
- macOS Messages app configured for SMS

## 📦 Installation

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/UWO_FinalGradeNotifier.git
cd UWO_FinalGradeNotifier
```

### 2️⃣ Set Up Python Environment

```bash
python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

### 3️⃣ Configure Your Settings

Open `check_grades.py` and update:

```python
PHONE_NUMBER = "+1XXXXXXXXXX"   # Phone number to receive SMS
CHECK_INTERVAL_MIN = 120        # Minimum minutes between checks
CHECK_INTERVAL_MAX = 360        # Maximum minutes between checks
ACTIVE_HOURS_START = 8          # Start hour (24h)
ACTIVE_HOURS_END = 22           # End hour (24h)
```

### 4️⃣ Authenticate with Student Centre (One-Time)

```bash
python save_session.py
```

**What to do when the browser opens:**

1. Log in to UWO Student Centre
2. Complete Duo authentication
3. Navigate to the Grades page
4. Press ENTER in the terminal once grades are visible

This creates a local file: `auth_state.json`

⚠️ **This file contains session data and must never be committed to Git.**

### 5️⃣ Install the Background Service

```bash
chmod +x install.sh
./install.sh
```

This installs a macOS LaunchAgent that runs automatically on login.

## ▶️ Usage

Once installed, the notifier runs silently in the background.

### Check Service Status

```bash
launchctl list | grep studentcentre
```

### View Logs

```bash
tail -f Logs/daemon.log
tail -f Logs/notifier.log
tail -f Logs/stderr.log
```

### Common Commands

| Command | Description |
|---------|-------------|
| `python check_grades.py` | Run a manual grade check |
| `python save_session.py` | Re-authenticate session |
| `launchctl load ~/Library/LaunchAgents/com.studentcentre.notifier.plist` | Start service |
| `launchctl unload ~/Library/LaunchAgents/com.studentcentre.notifier.plist` | Stop service |
| `./uninstall.sh` | Fully remove the background service |

## 🔁 Re-Authentication

Your UWO session will eventually expire.

When notified:

```bash
python save_session.py
launchctl unload ~/Library/LaunchAgents/com.studentcentre.notifier.plist
launchctl load ~/Library/LaunchAgents/com.studentcentre.notifier.plist
```

## 📁 Project Structure

```
UWO_FinalGradeNotifier/
├── save_session.py           # Authentication setup script
├── check_grades.py           # Main grade checking script
├── daemon.py                 # Background service daemon
├── schedule.py               # Scheduling and timing logic
├── install.sh                # Installation script
├── uninstall.sh              # Uninstall script
├── com.studentcentre.notifier.plist  # LaunchAgent configuration
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── auth_state.json           # created locally (DO NOT COMMIT)
├── last_grades.json          # auto-generated
│
└── Logs/
    ├── daemon.log
    ├── notifier.log
    └── stderr.log
```

## 🛠️ Troubleshooting

### Service Not Running

```bash
tail -f Logs/stderr.log
python check_grades.py
```

### No SMS Received

- Ensure Messages.app can send SMS
- Verify phone number format (+1XXXXXXXXXX)
- Ensure macOS permissions allow Terminal → Messages automation

### Grades Not Detected

- Run `python check_grades.py` manually
- Confirm you are within active hours
- Check `Logs/notifier.log`

## 🔐 Privacy & Security

All data stays local — No third-party APIs — No cloud services — No passwords stored

Session data stored only in `auth_state.json`

Add this to `.gitignore`:

```
auth_state.json
last_grades.json
Logs/
```

## ⚙️ Configuration Summary

```python
PHONE_NUMBER = "+1XXXXXXXXXX"

CHECK_INTERVAL_MIN = 120
CHECK_INTERVAL_MAX = 360

ACTIVE_HOURS_START = 8
ACTIVE_HOURS_END = 22

BROWSER_TIMEOUT = 30000
```

## 🧪 Development & Extensions

Possible enhancements:

- Email notifications
- Support for other universities
- Per-course notification rules
- Discord / Slack notifications
- Cross-platform support

Contributions are welcome.

## 📄 License

MIT License — free to use, modify, and distribute.

## ⚠️ Disclaimer

This project is provided for educational purposes.
You are responsible for ensuring compliance with Western University's policies and terms of service.
