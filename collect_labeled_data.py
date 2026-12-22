
import serial
import csv
import time
from datetime import datetime
from pathlib import Path

ESP32_PORT = "COM3"
BAUD_RATE = 115200
CSV_FILE = "environment_labeled.csv"

LABELS = [
    "Normal",
    "High_Temperature",
    "Low_Light",
    "Sound_Detected",
    "Flame_Detected",
    "Vibration_Detected"
]

print("\n===== AI DATA COLLECTION =====")

print("\nChoose the condition to record:")

for i, label in enumerate(LABELS, start=1):
    print(f"{i}. {label}")

choice = input("\nEnter number: ").strip()

if not choice.isdigit() or not 1 <= int(choice) <= len(LABELS):
    print("Invalid choice.")
    raise SystemExit

selected_label = LABELS[int(choice) - 1]

duration = input(
    "How many seconds should we collect? (default 60): "
).strip()

duration = int(duration) if duration.isdigit() else 60

print(f"\nSelected condition: {selected_label}")
print(f"Collection duration: {duration} seconds")

input("\nPress ENTER when you are ready...")

esp32 = serial.Serial(
    ESP32_PORT,
    BAUD_RATE,
    timeout=2
)

time.sleep(2)

file_exists = Path(CSV_FILE).exists()

with open(CSV_FILE, "a", newline="") as file:
    writer = csv.writer(file)

    if not file_exists or Path(CSV_FILE).stat().st_size == 0:
        writer.writerow([
            "timestamp",
            "temperature",
            "humidity",
            "light",
            "sound_raw",
            "flame_raw",
            "vibration_raw",
            "label"
        ])

    start = time.time()
    count = 0

    try:
        while time.time() - start < duration:
            line = esp32.readline().decode(
                "utf-8", errors="ignore"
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

            writer.writerow([
                datetime.now().isoformat(
                    timespec="seconds"
                ),
                temperature,
                humidity,
                light,
                sound,
                flame,
                vibration,
                selected_label
            ])

            file.flush()
            count += 1

            print(
                f"Collected {count} samples | "
                f"Temp: {temperature} | "
                f"Light: {light} | "
                f"Label: {selected_label}"
            )

    except KeyboardInterrupt:
        print("\nCollection interrupted.")

    finally:
        esp32.close()

print(f"\nFinished! Collected {count} samples.")
print(f"Saved to {CSV_FILE}")
