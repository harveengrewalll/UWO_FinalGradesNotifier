import json
import os
import subprocess
import logging
import time
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# ---------------- CONFIG ----------------
AUTH_FILE = "auth_state.json"
STATE_FILE = "last_grades.json"
LOG_FILE = "notifier.log"

GRADES_URL = (
    "https://student.uwo.ca/psc/heprdweb/EMPLOYEE/SA/c/"
    "NUI_FRAMEWORK.PT_AGSTARTPAGE_NUI.GBL?CONTEXTIDPARAMS=TEMPLATE_ID%3aPTPPNAVCOL&scname=WSA_GRADES&PTPPB_GROUPLET_ID=WSA_GRADES&CRefName=WSA_NAVCOLL_2"
)

ACADEMICS_URL = "https://student.uwo.ca/psc/heprdweb/EMPLOYEE/SA/c/PT_FLDASHBOARD.PT_FLDASHBOARD.GBL?Page=PT_LANDINGPAGE&DB=WSA_ACADEMICS"

# ⚠️  TODO: REQUIRED CONFIGURATION - Set your phone number below
# Format: Use international format with country code (e.g., +1 for North America)
# Example: "+14161231234"
# Make sure your phone number is in your contacts for SMS to work
PHONE_NUMBER = "+1YOUR_PHONE_NUMBER_HERE"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# ⚠️  IMPORTANT SETUP REQUIREMENTS:
# 1. Update PHONE_NUMBER above with your actual phone number
# 2. Messages app must be configured to send SMS texts
# 3. Your phone number must exist in your contacts
# 4. Run save_session.py first to authenticate with Student Centre


# ---------------- SMS VIA macOS MESSAGES ----------------
def send_sms(message):
    """Send SMS via macOS Messages app"""
    try:
        applescript = f'''
        tell application "Messages"
            set smsService to first service whose service type is SMS
            set myBuddy to buddy "{PHONE_NUMBER}" of smsService
            send "{message}" to myBuddy
        end tell
        '''
        subprocess.run(["osascript", "-e", applescript], check=True)
        logging.info(f"SMS sent: {message}")
    except Exception as e:
        logging.error(f"Failed to send SMS: {e}")


def send_notification(title, message):
    """Send macOS notification"""
    try:
        applescript = f'''
        display notification "{message}" with title "{title}" sound name "default"
        '''
        subprocess.run(["osascript", "-e", applescript], check=True)
        logging.info(f"Notification sent: {title} - {message}")
    except Exception as e:
        logging.error(f"Failed to send notification: {e}")


# ---------------- STATE HELPERS ----------------
def load_previous():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return {}


def save_current(data):
    with open(STATE_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ---------------- MAIN LOGIC ----------------
def check_grades():
    """
    Main function to check grades from UWO Student Centre.
    
    Returns:
        True if grades checked successfully
        False if session expired or error occurred
        
    Process:
    1. Loads authenticated browser session from auth_state.json
    2. Navigates to UWO Student Centre grades page
    3. Extracts current grades from the page
    4. Compares with previous grades (stored in last_grades.json)
    5. Sends SMS and notifications for new/updated grades
    6. Detects and alerts if session has expired
    """
    if not os.path.exists(AUTH_FILE):
        logging.error("Auth file not found. Please run save_session.py first.")
        send_notification("Student Centre Notifier", "Auth file not found. Please run save_session.py")
        return False
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(storage_state=AUTH_FILE)
            page = context.new_page()

            # Navigate to academics page where grades are
            logging.info("Loading Student Centre Academics...")
            page.goto(ACADEMICS_URL, timeout=60000, wait_until="networkidle")
            
            # Add stealth headers to avoid detection
            page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => false,
                });
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3],
                });
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en'],
                });
            """)
            
            time.sleep(2)
            
            # Navigate directly to the grades URL
            logging.info("Navigating to Grades page...")
            page.goto(GRADES_URL, timeout=60000, wait_until="networkidle")
            time.sleep(3)
            
            # Find and access the iframe containing grades
            frames = page.frames
            iframe_frame = None
            for frame in frames:
                if frame.name == "main_target_win0":
                    iframe_frame = frame
                    break
            
            # Make content visible in iframe (remove CSS hiding)
            if iframe_frame:
                try:
                    iframe_frame.evaluate("""() => {
                        // Remove display:none and hidden classes
                        const hiddenElements = document.querySelectorAll("[style*='display:none'], [style*='display: none']");
                        hiddenElements.forEach(el => {
                            el.style.display = '';
                        });
                        
                        // Unhide any elements with hidden class
                        document.querySelectorAll(".hidden, [hidden]").forEach(el => {
                            el.removeAttribute("hidden");
                            el.classList.remove("hidden");
                        });
                    }""")
                except Exception as e:
                    logging.debug(f"Visibility adjustment failed: {e}")
            
            # Extract grades from iframe
            rows_data = []
            if iframe_frame:
                try:
                    # Try Playwright extraction first
                    rows = iframe_frame.query_selector_all("tr[id*='ENROLMNT']")
                    if rows:
                        for row in rows:
                            try:
                                all_spans = row.query_selector_all("span")
                                if len(all_spans) >= 6:
                                    subject = all_spans[0].inner_text().strip()
                                    catalog = all_spans[1].inner_text().strip()
                                    grade = all_spans[5].inner_text().strip()
                                    if subject:
                                        rows_data.append({
                                            "subject": subject,
                                            "catalog": catalog,
                                            "grade": grade if grade else ""
                                        })
                            except Exception as e:
                                logging.debug(f"Error parsing row: {e}")
                    
                    # Fallback to JavaScript extraction if Playwright extraction fails
                    if not rows_data:
                        data = iframe_frame.evaluate("""() => {
                            const rows = [];
                            const trs = document.querySelectorAll("tr[id*='ENROLMNT']");
                            trs.forEach(tr => {
                                const subject = tr.querySelector("span[id*='WSA_ENROLMNT_SUBJECT']");
                                const catalog = tr.querySelector("span[id*='WSA_ENROLMNT_CATALOG_NBR']");
                                const grade = tr.querySelector("span[id*='WSA_ENROLMNT_CRSE_GRADE_OFF']");
                                if (subject && catalog) {
                                    rows.push({
                                        subject: subject.innerText.trim(),
                                        catalog: catalog.innerText.trim(),
                                        grade: grade ? grade.innerText.trim() : ""
                                    });
                                }
                            });
                            return rows;
                        }""")
                        rows_data = data
                except Exception as e:
                    logging.error(f"Error extracting grades from iframe: {e}")
            
            if not rows_data:
                logging.warning("No grade data found")
                # Try to detect login form
                login_elements = page.query_selector_all("input[type='password']")
                if login_elements:
                    logging.error("Login form detected - session expired")
                    send_sms("⚠️ Student Centre session expired! Please run save_session.py to re-authenticate.")
                    send_notification("Session Expired", "Student Centre login required")
                    browser.close()
                    return False
            
            previous = load_previous()
            current = {}

            for row_data in rows_data:
                try:
                    subject = row_data.get("subject", "")
                    catalog = row_data.get("catalog", "")
                    grade = row_data.get("grade", "")
                    
                    # Skip empty grades
                    if not grade or grade == "&nbsp;" or grade.isspace():
                        continue

                    course = f"{subject} {catalog}"
                    current[course] = grade
                    old_grade = previous.get(course, "")

                    # 🔔 Notify when:
                    # 1. Grade first appears (empty -> has value)
                    # 2. Grade changes (different value)
                    if old_grade == "" and grade != "":
                        send_sms(f"🎉 New Grade: {course} → {grade}")
                        send_notification("New Grade Posted!", f"{course} → {grade}")
                        logging.info(f"New grade posted: {course} → {grade}")
                    elif old_grade != "" and old_grade != grade:
                        send_sms(f"📝 Grade Updated: {course} {old_grade} → {grade}")
                        send_notification("Grade Updated!", f"{course}: {old_grade} → {grade}")
                        logging.info(f"Grade updated: {course} {old_grade} → {grade}")
                except Exception as e:
                    logging.debug(f"Error processing grade: {e}")

            save_current(current)
            browser.close()
            logging.info(f"Successfully checked grades. Found {len(current)} courses.")
            return True
            
    except PlaywrightTimeoutError:
        logging.error("Timeout loading grades page - possible session expiry")
        send_notification("Session Issue", "Unable to load grades page")
        return False
    except Exception as e:
        logging.error(f"Error checking grades: {e}")
        return False


if __name__ == "__main__":
    check_grades()
