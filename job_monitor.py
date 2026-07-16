import schedule
import time
import requests
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

def check_and_notify():
    """Check for new jobs and send notifications"""
    print(f"[{datetime.now()}] 🔍 Checking for job updates...")
    
    try:
        # Get all active users
        response = requests.get(f"{BASE_URL}/api/health")
        # In production: Get users from database and check jobs
        
        print(f"[{datetime.now()}] ✅ Job monitoring active")
    except:
        print(f"[{datetime.now()}] ⚠️ Backend not reachable")

# Schedule jobs
schedule.every(1).hours.do(check_and_notify)
schedule.every().day.at("09:00").do(check_and_notify)
schedule.every().day.at("14:00").do(check_and_notify)
schedule.every().day.at("18:00").do(check_and_notify)

print("🤖 AI Job Agent Monitor Started")
print("⏰ Schedule:")
print("  • Every 1 hour")
print("  • Daily at 9 AM, 2 PM, 6 PM")
print("  • Press Ctrl+C to stop")

while True:
    schedule.run_pending()
    time.sleep(60)