import random
import time
import subprocess
from datetime import datetime, timedelta

def generate_times():
    hours = sorted(random.sample(range(8, 22), 3))
    times = []
    base = datetime.now().replace(minute=0, second=0)
    for h in hours:
        times.append(base.replace(hour=h))
    return times

times = generate_times()
print("🕒 Scheduled checks:", times)

for t in times:
    sleep = (t - datetime.now()).total_seconds()
    if sleep > 0:
        time.sleep(sleep)
    subprocess.run(["python3", "check_grades.py"])
