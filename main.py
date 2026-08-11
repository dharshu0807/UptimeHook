import json
import os
import time
import requests

# Load settings from config.json
with open("config.json", "r") as f:
    config = json.load(f)

DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
MAX_LATENCY_MS = config.get("max_allowed_latency_ms", 2000)

def send_discord_alert(message: str):
    if not DISCORD_WEBHOOK_URL:
        print("⚠️ No DISCORD_WEBHOOK_URL environment variable found. Printing alert to terminal:")
        print(message)
        return

    payload = {"content": message}
    try:
        requests.post(DISCORD_WEBHOOK_URL, json=payload, timeout=5)
        print("Alert sent to Discord successfully.")
    except Exception as e:
        print(f"Failed to send Discord alert: {e}")

def check_website(site: dict):
    name = site["name"]
    url = site["url"]

    try:
        start_time = time.time()
        response = requests.get(url, timeout=10)
        latency_ms = round((time.time() - start_time) * 1000, 2)

        if response.status_code != 200:
            send_discord_alert(
                f"🔴 **ALERT:** [{name}]({url}) is DOWN!\n"
                f"• **Status Code:** `{response.status_code}`\n"
                f"• **Response Time:** `{latency_ms}ms`"
            )
        elif latency_ms > MAX_LATENCY_MS:
            send_discord_alert(
                f"⚠️ **WARNING:** [{name}]({url}) is responding SLOWLY!\n"
                f"• **Response Time:** `{latency_ms}ms` (Threshold: `{MAX_LATENCY_MS}ms`)"
            )
        else:
            print(f"✅ {name} is operational ({latency_ms}ms)")

    except requests.exceptions.RequestException as e:
        send_discord_alert(
            f"🚨 **CRITICAL FAIL:** Could not reach [{name}]({url})!\n"
            f"• **Error:** `{str(e)}`"
        )

if __name__ == "__main__":
    print("Starting Uptime Check...")
    for site in config["sites_to_monitor"]:
        check_website(site)
    print("Check complete.")