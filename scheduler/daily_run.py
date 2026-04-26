"""
daily_run.py — Scheduled Daily Report Runner
Usage: python scheduler/daily_run.py
Or run with a cron job: 0 11 * * * python /path/to/scheduler/daily_run.py
"""
import os, sys, schedule, time
from dotenv import load_dotenv
load_dotenv()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.memory import MemoryManager
from agent.email_sender import EmailSender

def run_daily_report():
    print(f"[{__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M')}] Running daily career report...")
    memory = MemoryManager()
    email_sender = EmailSender()
    profile = memory.get_profile()
    email = profile.get("email","")
    if not email:
        print("No email configured in profile. Skipping.")
        return
    content = email_sender.generate_report_content(profile, memory)
    result = email_sender.send_report(email, profile, content)
    if result["success"]:
        print(f"✅ Report sent to {email}")
    else:
        print(f"❌ Failed: {result['error']}")

if __name__ == "__main__":
    schedule.every().day.at("11:00").do(run_daily_report)
    print("📅 Daily Career Report Scheduler running. Reports send at 11:00 AM.")
    print("   Press Ctrl+C to stop.")
    run_daily_report()  # Run immediately on start
    while True:
        schedule.run_pending()
        time.sleep(60)
