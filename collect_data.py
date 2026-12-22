
import serial
import csv
import time
import os
from datetime import datetime

ESP32_PORT = os.getenv("ESP32_PORT", "COM3")
BAUD_RATE = 115200

CSV_FILE = "environment_data.csv"

print("Connecting to ESP32...")

esp32 = serial.Serial(
    ESP32_PORT,
    BAUD_RATE,
    timeout=2
)

time.sleep(2)

print("Connected!")
print("Collecting sensor data...")
print("Press Ctrl+C to stop.\n")

# Create CSV file and write its header
with open(CSV_FILE, "a", newline="") as file:
    writer = csv.writer(file)

    if file.tell() == 0:
        writer.writerow([
            "timestamp",
            "temperature",
            "humidity",
            "light",
            "sound_raw",
            "flame_raw",
            "vibration_raw"
        ])

    try:
        while True:
            line = esp32.readline().decode(
                "utf-8", errors="ignore"
            ).strip()

            if not line:
                continue

            values = line.split(",")

            # Accept only valid six-value sensor rows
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

            timestamp = datetime.now().isoformat(
                timespec="seconds"
            )

            writer.writerow([
                timestamp,
                temperature,
                humidity,
                light,
                sound,
                flame,
                vibration
            ])

            file.flush()

            print(
                f"{timestamp} | "
                f"Temp: {temperature} C | "
                f"Humidity: {humidity}% | "
                f"Light: {light} | "
                f"Sound: {sound} | "
                f"Flame: {flame} | "
                f"Vibration: {vibration}"
            )

    except KeyboardInterrupt:
        print("\nData collection stopped.")

    finally:
        esp32.close()
        print(f"Data saved to {CSV_FILE}")
