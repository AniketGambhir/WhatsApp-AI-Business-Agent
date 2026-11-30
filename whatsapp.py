import os, requests

def send_whatsapp_message(to, body):
    token = os.getenv("WHATSAPP_TOKEN")
    phone_id = os.getenv("PHONE_NUMBER_ID")
    version = os.getenv("META_API_VERSION", "v23.0")
    if not token or not phone_id:
        print("WhatsApp API credentials are not configured; message not sent.")
        return False
    url = f"https://graph.facebook.com/{version}/{phone_id}/messages"
    response = requests.post(url, headers={"Authorization": f"Bearer {token}",
        "Content-Type": "application/json"}, json={
        "messaging_product": "whatsapp", "to": to, "type": "text",
        "text": {"preview_url": False, "body": body}
    }, timeout=20)
    response.raise_for_status()
    return True
