"""Laptop demo with made-up data. No AWS, no partner API. Run: python demo/demo.py"""
import sqlite3

print("1. Duplicate protection")
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE sent (notification_id TEXT PRIMARY KEY)")
for attempt in (1, 2, 3):
    new = db.execute("INSERT OR IGNORE INTO sent VALUES ('order-101-shipped')").rowcount
    print(f"   attempt {attempt}: {'SEND' if new else 'SKIP (already sent)'}")

print("\n2. Retry delays in seconds (before random jitter)")
print("  ", [min(30 * 2 ** n, 900) for n in range(7)])

print("\n3. Can the queue drain? (35 arrive per second, about 27,000 waiting)")
for workers in (20, 30, 40, 45):
    change = workers - 35   # assumes one message per worker per second, no 429s
    result = f"empty in about {27000 / change / 60:.0f} min" if change > 0 else f"grows by {-change}/s"
    print(f"   {workers} workers: {result}")
