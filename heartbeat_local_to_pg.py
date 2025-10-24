import psycopg2
import random
import time
import schedule
from datetime import datetime

# ====== STEP 1: Database connection info ======
DB_CONFIG = {
    'dbname': 'heartbeat',
    'user': 'postgres',
    'password': 'raghul@18',   # replace with your real password
    'host': '127.0.0.1',
    'port': '5432'
}

# ====== STEP 2: Local storage (temporary memory) ======
local_data = []

# ====== STEP 3: Generate random heartbeat & oxygen ======
def generate_data():
    data = {
        'timestamp': datetime.now(),
        'heart_rate': random.randint(60, 120),
        'oxygen_level': random.randint(90, 100)
    }
    local_data.append(data)
    print(f"[LOCAL] Stored: {data}")

# ====== STEP 4: Push to PostgreSQL ======
def push_to_postgres():
    if not local_data:
        print("[INFO] No data to push.")
        return

    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        for entry in local_data:
            cur.execute(
                "INSERT INTO heartbeat_data (timestamp, heart_rate, oxygen_level) VALUES (%s, %s, %s)",
                (entry['timestamp'], entry['heart_rate'], entry['oxygen_level'])
            )

        conn.commit()
        cur.close()
        conn.close()

        print(f"[UPLOAD] {len(local_data)} records pushed to PostgreSQL ✅")
        local_data.clear()  # clear local data after upload

    except Exception as e:
        print("[ERROR] Failed to push data:", e)

# ====== STEP 5: Scheduling ======
schedule.every(1).minutes.do(push_to_postgres)  # push every 1 minutes

print("⏱️ Generating random heartbeat data. Uploads every 5 minutes...")

# ====== STEP 6: Continuous data generation ======
try:
    while True:
        generate_data()     # generate random data
        schedule.run_pending()
        time.sleep(10)      # new data every 10 seconds

except KeyboardInterrupt:
    print("\n🛑 Program stopped by user.")
