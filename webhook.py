
import requests
import os

WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "").strip()
if not WEBHOOK_URL:
    raise SystemExit("Set DISCORD_WEBHOOK_URL before sending a Discord test message.")

message = {
    "content": (
        "🤖 **Smart Environment Monitor**\n"
        "Discord connection successful!\n"
        "Your AI monitoring system is online."
    )
}

response = requests.post(
    WEBHOOK_URL,
    json=message,
    timeout=10
)

if response.status_code in (200, 204):
    print("Discord notification sent successfully!")
else:
    print("Discord error:", response.status_code)
    print(response.text)
