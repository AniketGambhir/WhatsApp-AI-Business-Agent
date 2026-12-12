import os
import threading
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler

from database import (
    init_db, save_message, save_lead, get_messages, get_leads,
    create_reminder, list_reminders, cancel_reminder, get_due_reminders,
    mark_reminder_sent, mark_reminder_failed
)
from ai_agent import make_reply
from whatsapp import send_whatsapp_message

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET", "change-this-secret")
init_db()

IST = ZoneInfo("Asia/Kolkata")

def process_due_reminders():
    for reminder in get_due_reminders():
        try:
            sent = send_whatsapp_message(reminder["phone"], reminder["message"])
            if sent:
                mark_reminder_sent(reminder["id"])
            else:
                mark_reminder_failed(reminder["id"], "WhatsApp API credentials are missing.")
        except Exception as exc:
            app.logger.exception("Reminder %s failed", reminder["id"])
            mark_reminder_failed(reminder["id"], str(exc)[:500])

scheduler = BackgroundScheduler(timezone=IST)
scheduler.add_job(process_due_reminders, "interval", seconds=30, id="reminder_sender", max_instances=1)
scheduler.start()

@app.get("/")
def home():
    return render_template("reminders.html")

@app.get("/business-demo")
def business_demo():
    return render_template("index.html")

@app.get("/reminders")
def reminders_page():
    return render_template("reminders.html")

@app.get("/health")
def health():
    return jsonify(ok=True, app="WhatsApp Reminder Dashboard")

def dashboard_authorized():
    expected = os.getenv("DASHBOARD_KEY", "")
    supplied = request.headers.get("X-Dashboard-Key", "")
    return bool(expected and supplied and supplied == expected)

@app.get("/api/reminders")
def api_list_reminders():
    if not dashboard_authorized():
        return jsonify(error="Enter the dashboard access key configured in Render."), 401
    return jsonify(reminders=[dict(x) for x in list_reminders()])

@app.post("/api/reminders")
def api_create_reminder():
    if not dashboard_authorized():
        return jsonify(error="Invalid dashboard access key."), 401
    data = request.get_json(silent=True) or {}
    phone = "".join(ch for ch in str(data.get("phone", "")) if ch.isdigit())
    message = str(data.get("message", "")).strip()
    scheduled = str(data.get("scheduled_at", "")).strip()
    if len(phone) < 10 or len(phone) > 15:
        return jsonify(error="Enter a valid phone number with country code, e.g. 918XXXXXXXXX."), 400
    if not message or len(message) > 1000:
        return jsonify(error="Message is required and must be under 1000 characters."), 400
    try:
        when = datetime.fromisoformat(scheduled)
        if when.tzinfo is None:
            when = when.replace(tzinfo=IST)
        when = when.astimezone(IST)
        if when <= datetime.now(IST):
            return jsonify(error="Choose a future date and time."), 400
    except ValueError:
        return jsonify(error="Choose a valid date and time."), 400
    reminder_id = create_reminder(phone, message, when.isoformat())
    return jsonify(ok=True, id=reminder_id), 201

@app.post("/api/reminders/<int:reminder_id>/cancel")
def api_cancel_reminder(reminder_id):
    if not dashboard_authorized():
        return jsonify(error="Invalid dashboard access key."), 401
    if not cancel_reminder(reminder_id):
        return jsonify(error="Reminder not found or already processed."), 404
    return jsonify(ok=True)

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
    if request.args.get("key", "") != os.getenv("DASHBOARD_KEY", "") or not os.getenv("DASHBOARD_KEY"):
        return "Unauthorized. Configure DASHBOARD_KEY in Render.", 401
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
