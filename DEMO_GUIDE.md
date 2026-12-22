# Smart Environment Monitor: Demo Guide

## What the project does

The ESP32 sends environmental readings to a Python program. A Random Forest model uses temperature and light to classify the room as Normal, Low Light, or High Temperature. The monitor can upload sensor readings and AI results to ThingSpeak, show them on a Streamlit dashboard, and send Discord alerts for repeated non-normal predictions.

## System flow

```mermaid
flowchart LR
    A[ESP32 sensors] -->|USB serial: six values| B[Python live monitor]
    C[Saved Random Forest] -->|temperature and light| B
    B -->|readings, class, confidence| D[ThingSpeak]
    D --> E[Streamlit dashboard]
    B -->|repeated alert class| F[Discord]
```

## Suggested demo order

1. Show the ESP32 serial readings and explain that the Python monitor reads six values per line.
2. Start `live_ai.py` and point out the temperature, humidity, light, AI prediction, and confidence.
3. Show a successful ThingSpeak upload in the monitor output.
4. Open the dashboard and point out its latest update, current readings, and history.
5. If a safe Low Light or High Temperature condition is available, show the predicted class and the Discord alert after the monitor sees three consecutive predictions. Alerts have a five-minute cooldown.

Do not send credentials in screenshots or console logs. Keep sound and flame sensor verification out of the demonstration. The model does not use those sensors. Treat vibration as an unverified raw diagnostic reading.

## Independent AI evaluation

The evaluation used 361 independently collected samples: 100 High Temperature, 123 Low Light, and 138 Normal. Accuracy was 83%.

| Actual class | Precision | Recall | F1 | Samples |
| --- | ---: | ---: | ---: | ---: |
| High Temperature | 0.77 | 0.89 | 0.82 | 100 |
| Low Light | 0.77 | 0.78 | 0.77 | 123 |
| Normal | 0.97 | 0.84 | 0.90 | 138 |

The confusion matrix below uses actual classes as rows and predicted classes as columns.

| Actual \\ Predicted | High Temperature | Low Light | Normal |
| --- | ---: | ---: | ---: |
| High Temperature | 89 | 7 | 4 |
| Low Light | 27 | 96 | 0 |
| Normal | 0 | 22 | 116 |

The largest errors were Low Light samples classified as High Temperature and Normal samples classified as Low Light. Keep this evaluation file separate from training data.

## Closing summary

The prototype combines ESP32 sensing, Python inference, cloud logging, a live dashboard, and alert delivery. Independent evaluation covers all three AI classes at 83% accuracy. Sound and flame sensing are outside the current scope, and vibration remains a raw, unverified diagnostic channel.
