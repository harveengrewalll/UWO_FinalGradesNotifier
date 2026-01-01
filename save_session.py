"""
StudentCentre Authentication Setup Script

This script handles the initial authentication with UWO Student Centre.
It opens a browser window where you can log in with your credentials,
complete Duo authentication, and then saves your session for automated access.

⚠️  IMPORTANT:
   - This generates auth_state.json which contains your session cookies
   - Keep this file private and secure
   - Run this script whenever your session expires
"""

from playwright.sync_api import sync_playwright
import time

AUTH_FILE = "auth_state.json"
ACADEMICS_URL = "https://student.uwo.ca/psc/heprdweb/EMPLOYEE/SA/c/PT_FLDASHBOARD.PT_FLDASHBOARD.GBL?Page=PT_LANDINGPAGE&DB=WSA_ACADEMICS"

print("=" * 60)
print("StudentCentre Authentication Setup")
print("=" * 60)
print()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    print("1. Opening Student Centre...")
    page.goto("https://student.uwo.ca")
    time.sleep(2)
    
    print()
    print("👉 INSTRUCTIONS:")
    print("   1. Log in with your credentials")
    print("   2. Complete Duo authentication")
    print("   3. Once at the dashboard, I'll navigate to Grades")
    print("   4. WAIT for the grades table to fully load")
    print("   5. Return to terminal and press ENTER")
    print()
    print("⚠️  IMPORTANT: Make sure you can see your actual grades table!")
    print()

    input("Press ENTER when you can see your grades table... ")

    print("\n2. Saving session...")
    context.storage_state(path=AUTH_FILE)
    print("✅ Session saved to auth_state.json!")
    
    print("\nYou can now:")
    print("  • Test: .venv/bin/python check_grades.py")
    print("  • Install service: ./install.sh")

    browser.close()


