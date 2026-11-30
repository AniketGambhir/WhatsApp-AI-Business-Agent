import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from database import init_db, save_message, save_lead, get_messages, get_leads
from ai_agent import make_reply
from whatsapp import send_whatsapp_message

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "change-this-secret")
init_db()

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/health")
def health():
    return jsonify(ok=True, app="WhatsApp AI Business Agent")

@app.post("/api/demo-chat")
def demo_chat():
    data = request.get_json(silent=True) or {}
    phone = (data.get("phone") or "DEMO-CUSTOMER").strip()[:40]
    message = (data.get("message") or "").strip()[:1000]
    if not message:
        return jsonify(error="Please enter a message."), 400
    reply, lead = make_reply(message, phone)
    save_message(phone, "user", message)
    save_message(phone, "assistant", reply)
    if lead:
        save_lead(phone, lead.get("name", ""), lead.get("details", message))
    return jsonify(reply=reply)

@app.get("/dashboard")
def dashboard():
    if request.args.get("key", "") != os.getenv("DASHBOARD_KEY", "demo123"):
        return "Unauthorized. Configure DASHBOARD_KEY and visit /dashboard?key=YOUR_KEY", 401
    return render_template("dashboard.html", messages=get_messages(), leads=get_leads())

@app.get("/webhook")
def verify_webhook():
    if (request.args.get("hub.mode") == "subscribe"
        and request.args.get("hub.verify_token") == os.getenv("VERIFY_TOKEN")):
        return request.args.get("hub.challenge", ""), 200
    return "Verification failed", 403

@app.post("/webhook")
def receive_webhook():
    payload = request.get_json(silent=True) or {}
    try:
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                for msg in change.get("value", {}).get("messages", []):
                    sender = msg.get("from", "")
                    body = msg.get("text", {}).get("body", "")
                    if sender and body:
                        save_message(sender, "user", body)
                        reply, lead = make_reply(body, sender)
                        send_whatsapp_message(sender, reply)
                        save_message(sender, "assistant", reply)
                        if lead:
                            save_lead(sender, lead.get("name", ""), lead.get("details", body))
    except Exception:
        app.logger.exception("Webhook processing failed")
    return jsonify(status="received"), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)
