
import serial
import csv
import time
import os
from datetime import datetime

PORT = os.getenv("ESP32_PORT", "COM3")
BAUD_RATE = 115200

OUTPUT_FILE = "environment_test.csv"

print("Connecting to ESP32...")

esp32 = serial.Serial(
    PORT,
    BAUD_RATE,
    timeout=3
)

time.sleep(2)

print("\n========== INDEPENDENT TEST DATA ==========")

print("Select the condition:")
print("1. Normal")
print("2. Low_Light")
print("3. High_Temperature")

choice = input("\nEnter choice (1-3): ")

labels = {
    "1": "Normal",
    "2": "Low_Light",
    "3": "High_Temperature"
}

if choice not in labels:
    print("Invalid choice.")
    esp32.close()
    raise SystemExit

label = labels[choice]

duration = int(input("Collection duration (seconds): ") or "60")

columns = [
    "timestamp",
    "temperature",
    "humidity",
    "light",
    "sound_raw",
    "flame_raw",
    "vibration_raw",
    "label"
]

file_exists = False

try:
    with open(OUTPUT_FILE, "r", encoding="utf-8"):
        file_exists = True
except FileNotFoundError:
    pass

count = 0
start_time = time.time()

try:

    with open(
        OUTPUT_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(columns)

        print(f"\nCollecting {label} data...")

        while time.time() - start_time < duration:

            line = esp32.readline().decode(
                "utf-8",
                errors="ignore"
            ).strip()

            values = line.split(",")

            if len(values) != 6:
                continue

            try:
                temperature = float(values[0])
                humidity = float(values[1])
                light = int(values[2])
                sound = int(values[3])
                flame = int(values[4])
                vibration = int(values[5])

            except ValueError:
                continue

            timestamp = datetime.now().isoformat()

            writer.writerow([
                timestamp,
                temperature,
                humidity,
                light,
                sound,
                flame,
                vibration,
                label
            ])

            file.flush()
            count += 1

            print(
                f"{label} | "
                f"Temp: {temperature:.1f} C | "
                f"Light: {light}"
            )

except KeyboardInterrupt:
    print("\nCollection interrupted.")

finally:
    esp32.close()

print(f"\nFinished! Collected {count} samples.")
print(f"Saved to {OUTPUT_FILE}")
