"""Daily schedule engine — determines what to run based on time and calendar."""
import json
from datetime import datetime, timedelta
from pathlib import Path

BUSINESS_OS = Path(r"C:\Users\tnduk\Business-OS")
QUEUE_DIR = BUSINESS_OS / "Businesses" / "Digital-Products-Business" / "Queue"
SCHEDULE_FILE = QUEUE_DIR / "posting-times-every-platform-every-day.md"

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

def load_posting_schedule():
    """Parse the posting schedule for today."""
    from dateutil import parser as dateparser
    today_name = WEEKDAYS[datetime.now().weekday()]

    schedule_file = QUEUE_DIR / "posting-times-every-platform-every-day.md"
    if not schedule_file.exists():
        print(f"[schedule] No schedule file found at {schedule_file}")
        return {"day": today_name, "slots": []}

    # Read the schedule file and extract today's grid
    content = schedule_file.read_text(encoding="utf-8")

    # Find today's section
    lines = content.split("\n")
    in_today = False
    today_section = []
    for line in lines:
        if line.strip().startswith("###") and today_name.capitalize() in line:
            in_today = True
            continue
        if in_today:
            if line.strip().startswith("###") and today_name.capitalize() not in line:
                break
            today_section.append(line)

    # Parse posting slots from the grid
    slots = []
    for line in today_section:
        if "|" in line and ":" in line and "AM" in line or "PM" in line:
            parts = [p.strip() for p in line.split("|")]
            if len(parts) >= 3:
                time_part = parts[1] if parts[1] else parts[0]
                platform_part = parts[2] if len(parts) > 2 else ""
                content_part = parts[3] if len(parts) > 3 else ""
                if ":" in time_part and any(p in time_part for p in ["AM", "PM"]):
                    slots.append({
                        "time": time_part,
                        "platform": platform_part,
                        "content": content_part,
                        "done": False
                    })

    return {"day": today_name, "slots": slots}

def get_current_task(schedule):
    """Find the current/next task based on time."""
    now = datetime.now()
    current_time = now.strftime("%I:%M %p").lstrip("0")

    pending = [s for s in schedule["slots"] if not s["done"]]
    if not pending:
        return None

    # Return the next pending slot
    return pending[0]

def get_day_queue():
    """Get the content queue for today."""
    today_name = WEEKDAYS[datetime.now().weekday()]
    day_file = QUEUE_DIR / f"day-queue-{today_name}.json"
    if day_file.exists():
        return json.loads(day_file.read_text(encoding="utf-8"))
    return {"day": today_name, "posts": []}

def save_day_queue(queue_data):
    """Save the content queue for today."""
    today_name = WEEKDAYS[datetime.now().weekday()]
    day_file = QUEUE_DIR / f"day-queue-{today_name}.json"
    day_file.write_text(json.dumps(queue_data, indent=2), encoding="utf-8")
    print(f"[schedule] Saved queue → {day_file.name}")

if __name__ == "__main__":
    schedule = load_posting_schedule()
    print(f"Today: {schedule['day']}")
    print(f"Slots: {len(schedule['slots'])}")
    for s in schedule["slots"]:
        status = "⏳" if not s["done"] else "✅"
        print(f"  {status} {s['time']} → {s['platform']}: {s['content'][:60] if s['content'] else '(no content)'}")
