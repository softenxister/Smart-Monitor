# Smart Environment Monitor

An ESP32 streams six comma-separated sensor readings to a Python monitor. The monitor predicts one of three conditions with a saved Random Forest model, can upload readings to ThingSpeak, and can send Discord alerts. The Streamlit dashboard reads the cloud channel.

## What the current model covers

- AI classes: `Normal`, `Low_Light`, and `High_Temperature`.
- AI features: temperature and light. Sound, flame, and vibration are currently displayed as raw diagnostic readings and are not classified.
- `environment_test.csv` contains 361 independently collected samples: 100 High Temperature, 123 Low Light, and 138 Normal. The saved model scored 83% accuracy on this set. Per-class precision/recall/F1: High Temperature 0.77/0.89/0.82; Low Light 0.77/0.78/0.77; Normal 0.97/0.84/0.90.
- The largest errors were 27 Low Light samples predicted as High Temperature and 22 Normal samples predicted as Low Light. Keep this test set held out; use new labeled training data if the model is revised, then collect another independent set to evaluate the revision.
- `sound_raw`, `flame_raw`, and `vibration_raw` are not AI inputs. Sound and flame sensor verification are outside the current project scope. Vibration remains an unverified raw diagnostic reading.

## Start the local monitor

Use Windows PowerShell from this folder. The project already has a `venv` directory; activate it if needed:

```powershell
.\venv\Scripts\Activate.ps1
$env:ESP32_PORT = "COM3"
$env:THINGSPEAK_WRITE_API_KEY = "your-new-write-key"
$env:DISCORD_WEBHOOK_URL = "your-new-discord-webhook"
python live_ai.py
```

Change `COM3` to the port shown for the ESP32 in Device Manager. The serial format expected by the Python scripts is:

```text
temperature,humidity,light,sound,flame,vibration
```

To run the dashboard, open another PowerShell window, activate the same environment, then run:

```powershell
streamlit run dashboard.py
```

The dashboard uses `.streamlit/secrets.toml` with `THINGSPEAK_CHANNEL_ID` and `THINGSPEAK_READ_API_KEY`. Keep that file local; it is ignored by Git. ThingSpeak free channels require a delay between writes, so the monitor uploads every 16 seconds.

## Collect independent evaluation data

Run `python collect_test_data.py` once per condition. Collect Normal, Low_Light, and High_Temperature during separate, clearly labeled board sessions. Include ordinary room lighting variation in the Normal samples. Do not use flames or unsafe heat sources; use controlled, safe conditions and stop if hardware becomes hot.

Then run:

```powershell
python evaluate_model.py
```

The report prints class counts, per-class metrics, and a confusion matrix. A class with no collected samples is clearly marked as not evaluated. The current result is 83% accuracy across all three classes. Keep evaluation samples out of the training CSV so this remains an independent measurement.

## Final board observation checklist

1. Confirm the ESP32 serial output has six numeric values per line and the readings change when the environment changes.
2. Run the independent collector for each condition and check that each CSV row receives the intended label.
3. Start `live_ai.py`; confirm predictions and confidence print, and check that ThingSpeak receives one entry at least every 16 seconds.
4. Open the dashboard and confirm its latest timestamp, sensor metrics, and history update.
5. Under a safe High Temperature or Low Light condition, observe whether three consecutive predictions trigger one Discord alert. Avoid repeatedly triggering alerts; the monitor has a five-minute cooldown.
6. Keep sound and flame sensor verification outside the demo. Do not claim the raw diagnostic channels have been verified or classified by the AI.

## Credentials

Credentials were removed from the Python source and are read from local environment variables or Streamlit secrets. Rotate any ThingSpeak write key or Discord webhook that was previously placed in source code, then set the replacement only in local configuration. Never commit `.env` or `.streamlit/secrets.toml`.
