import os

def make_reply(message, phone=""):
    name = os.getenv("BUSINESS_NAME", "Your Business")
    kind = os.getenv("BUSINESS_TYPE", "business")
    hours = os.getenv("BUSINESS_HOURS", "9 AM to 6 PM")
    address = os.getenv("BUSINESS_ADDRESS", "Please contact us for our address")
    services = os.getenv("BUSINESS_SERVICES", "Our services")
    prices = os.getenv("BUSINESS_PRICES", "Please contact our team for current prices")
    text = message.lower().strip()
    lead = None

    if any(x in text for x in ["book", "booking", "appointment", "table", "reservation"]):
        lead = {"name": "", "details": "Booking enquiry: " + message}
        reply = f"Thanks for contacting {name}! Please share your name, preferred date/time and number of people. This is a request; our team will confirm availability."
    elif any(x in text for x in ["price", "cost", "menu", "rate", "charge"]):
        reply = f"Our offerings: {services}. Pricing: {prices}. Would you like our team to help with anything else?"
    elif any(x in text for x in ["open", "timing", "hours", "close", "closed"]):
        reply = f"{name} is usually open {hours}. Please check with our team for holiday hours."
    elif any(x in text for x in ["address", "location", "where", "direction"]):
        reply = f"Our address: {address}"
    elif any(x in text for x in ["human", "owner", "staff", "person", "call", "agent"]):
        lead = {"name": "", "details": "Human follow-up requested: " + message}
        reply = "I've recorded your request for a team member. The business will follow up with you."
    elif any(x in text for x in ["hi", "hello", "hey", "namaste"]):
        reply = f"Hello! Welcome to {name}. I'm the automated assistant for this {kind}. Ask me about services, prices, timings, location or bookings."
    else:
        reply = f"Thanks for contacting {name}! I can help with services, prices, opening hours, location and booking enquiries. For other questions, ask me to connect you with our team."
    return reply, lead
