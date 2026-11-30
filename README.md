# WhatsApp AI Business Agent

A Flask starter project for an Indian small-business WhatsApp assistant.

## Current features
- Browser-based simulated chat demo (no WhatsApp connection required).
- Rule-based FAQ replies for hours, address, prices, services and booking requests.
- SQLite message and lead capture.
- Basic owner dashboard protected by a query-string key.
- Meta WhatsApp Cloud API webhook endpoints (credentials required).

## Run locally (Windows)
1. Install Python 3.10+.
2. Open this repository in VS Code.
3. In the terminal run:
   `python -m venv venv`
   `venv\Scripts\activate`
   `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and edit the business details.
5. Run `python app.py`.
6. Visit http://127.0.0.1:5000

Dashboard: http://127.0.0.1:5000/dashboard?key=YOUR_DASHBOARD_KEY

## Render
- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Add environment variables from `.env.example` in Render.
- For durable lead/message storage use managed PostgreSQL or a paid persistent disk; local SQLite on ephemeral hosting is for demo only.

## WhatsApp setup
Create a Meta app, add the WhatsApp product, configure the webhook URL as
`https://YOUR-SERVICE.onrender.com/webhook`, use the same VERIFY_TOKEN,
subscribe to the `messages` webhook field, and configure WHATSAPP_TOKEN and
PHONE_NUMBER_ID. Test with Meta's test number first.

This starter uses deterministic FAQ logic, not a generative LLM. Connect a model
provider only after choosing an API and understanding its pricing. Never commit
real access tokens or secrets to GitHub.
