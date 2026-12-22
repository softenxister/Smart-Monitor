
import pandas as pd

FILE_NAME = "environment_labeled.csv"

df = pd.read_csv(FILE_NAME)

print("\n========== DATASET OVERVIEW ==========")

print("\nTotal samples:", len(df))

print("\nSamples per condition:")
print(df["label"].value_counts())

print("\n========== SENSOR STATISTICS ==========")

columns = [
    "temperature",
    "humidity",
    "light",
    "sound_raw",
    "flame_raw",
    "vibration_raw"
]

for column in columns:
    print(f"\n{column}:")
    print(df.groupby("label")[column].agg(
        ["count", "mean", "min", "max"]
    ).round(2))

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\nDataset inspection complete!")
