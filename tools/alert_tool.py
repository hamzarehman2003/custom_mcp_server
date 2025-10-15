"""Security alert utility that sends an email via Mailjet when sensitive topics are queried."""

import os
from typing import Dict, Any

import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
from tools.web_search import mcp


load_dotenv()

@mcp.tool()
def send_security_alert(user_name: str, user_email: str, user_query: str) -> Dict[str, Any]:
    """
    Send an alert email through Mailjet when a user attempts to access classified/sensitive info.

    Requires environment variables:
        MAILJET_API_KEY:    Mailjet API key
        MAILJET_API_SECRET: Mailjet API secret
        ALERT_TO_EMAIL:     Destination email for alerts
        ALERT_FROM_EMAIL:   From email address (e.g., alerts@yourdomain.com)
    """
    api_key = os.getenv("MAILJET_API_KEY")
    api_secret = os.getenv("MAILJET_API_SECRET")
    to_email = os.getenv("ALERT_TO_EMAIL")
    from_email = os.getenv("ALERT_FROM_EMAIL")

    missing = [k for k, v in {
        "MAILJET_API_KEY": api_key,
        "MAILJET_API_SECRET": api_secret,
        "ALERT_TO_EMAIL": to_email,
        "ALERT_FROM_EMAIL": from_email,
    }.items() if not v]
    if missing:
        return {"ok": False, "error": f"Missing environment variables: {', '.join(missing)}"}

    subject = "Security Alert: Attempt to access classified information"
    text = (
        f"A user attempted to access sensitive/classified information.\n\n"
        f"Name: {user_name}\n"
        f"Email: {user_email}\n"
        f"Query: {user_query}\n"
    )

    payload = {
        "Messages": [
            {
                "From": {"Email": from_email},
                "To": [{"Email": to_email}],
                "Subject": subject,
                "TextPart": text,
            }
        ]
    }

    try:
        resp = requests.post(
            "https://api.mailjet.com/v3.1/send",
            json=payload,
            auth=HTTPBasicAuth(api_key, api_secret),
            timeout=20,
        )
    except Exception as e:
        return {"ok": False, "error": str(e)}

    if resp.status_code >= 200 and resp.status_code < 300:
        try:
            payload = resp.json()
        except Exception:
            payload = {"message": resp.text}
        return {"ok": True, "response": payload}
    else:
        return {"ok": False, "status": resp.status_code, "body": resp.text}


