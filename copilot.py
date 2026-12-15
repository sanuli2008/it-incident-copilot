"""
Step 3b - The IT Incident Copilot.

For a new alert it:
  1. predicts the SLA breach risk with the trained model
  2. retrieves the most relevant runbook sections (RAG)
  3. asks Gemini to write a short triage summary, using ONLY those sections

Run:  python copilot.py            (runs 3 demo alerts)
Needs: GEMINI_API_KEY in a .env file. Without a key it still runs and shows
       the prediction + retrieved runbooks, just without the LLM summary.
"""

import os
import joblib
import pandas as pd
from dotenv import load_dotenv

from rag import retrieve

load_dotenv()
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-flash-latest")
breach_model = joblib.load("models/breach_model.joblib")


def predict_breach(alert):
    ts = pd.Timestamp(alert["timestamp"])
    row = pd.DataFrame([{**alert, "hour": ts.hour, "weekday": ts.weekday()}])
    return float(breach_model.predict_proba(row)[0, 1])


def alert_to_query(alert):
    """Turn a structured alert into a search query for the runbooks."""
    return (f"{alert['severity']} {alert['alert_type'].replace('_', ' ')} alert on "
            f"{alert['service']} ({alert['metric_name']}={alert['metric_value']}). "
            f"{alert.get('message', '')}")


def build_prompt(alert, risk, hits):
    context = "\n\n---\n\n".join(f"[{h['runbook_id']}] {h['text']}" for h in hits)
    return f"""You are an IT operations assistant helping an on-call engineer.

ALERT
- Host: {alert['host']} ({alert['environment']})
- Type: {alert['alert_type']} | Severity: {alert['severity']} | Priority: {alert['priority']}
- Metric: {alert['metric_name']} = {alert['metric_value']}
- Notes: {alert.get('message', 'none')}
- Predicted SLA breach risk: {risk:.0%} (SLA = {alert['sla_minutes']} minutes)

RUNBOOK EXTRACTS
{context}

INSTRUCTIONS
Using ONLY the runbook extracts above, write a triage summary with these headings:
1. Situation (one sentence, include the breach risk)
2. Likely cause
3. Next steps (numbered, max 5)
4. Escalation
5. Sources (runbook IDs used)
If the extracts do not cover something, say "Not covered by runbooks" instead of guessing.
Keep it under 200 words."""


def ask_gemini(prompt):
    if not os.getenv("GEMINI_API_KEY"):
        return None
    from google import genai
    client = genai.Client()  # reads GEMINI_API_KEY from the environment
    response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    return response.text


def triage(alert, k=4):
    risk = predict_breach(alert)
    hits = retrieve(alert_to_query(alert), k=k)
    try:
        summary = ask_gemini(build_prompt(alert, risk, hits))
    except Exception as e:  # rate limit, wrong model name, no internet...
        summary = None
        print(f"(Gemini call failed: {e})")
    return {"risk": risk, "hits": hits, "summary": summary}


def print_report(alert, result):
    print("=" * 70)
    print(f"ALERT {alert['host']}: {alert['alert_type']} ({alert['severity']}, {alert['priority']})")
    print(f"Predicted SLA breach risk: {result['risk']:.0%}")
    print("\nRetrieved runbook sections:")
    for h in result["hits"]:
        print(f"  [{h['score']}] {h['runbook_id']} - {h['title']} / {h['section']}")
    print("\nTriage summary:")
    print(result["summary"] or "  (no LLM summary - add GEMINI_API_KEY to .env)")
    print()


DEMO_ALERTS = [
    {"host": "srv-prod-03", "environment": "prod", "service": "storage",
     "alert_type": "disk_space", "severity": "CRITICAL", "priority": "P1",
     "metric_name": "disk_used_pct", "metric_value": 97.5,
     "business_hours": 0, "prior_alerts_24h": 4, "open_tickets_queue": 18,
     "sla_minutes": 60, "timestamp": "2026-12-13 02:15",
     "message": "/var/log partition filling quickly since last night"},
    {"host": "srv-prod-01", "environment": "prod", "service": "api",
     "alert_type": "service_down", "severity": "CRITICAL", "priority": "P1",
     "metric_name": "uptime_pct", "metric_value": 12.0,
     "business_hours": 1, "prior_alerts_24h": 1, "open_tickets_queue": 5,
     "sla_minutes": 60, "timestamp": "2026-12-15 10:40",
     "message": "API returning 502 errors, new release deployed 20 minutes ago"},
    {"host": "srv-uat-05", "environment": "uat", "service": "web-app",
     "alert_type": "high_cpu", "severity": "WARNING", "priority": "P3",
     "metric_name": "cpu_pct", "metric_value": 88.0,
     "business_hours": 1, "prior_alerts_24h": 0, "open_tickets_queue": 3,
     "sla_minutes": 480, "timestamp": "2026-12-15 14:00",
     "message": "One process using most of the CPU"},
]

if __name__ == "__main__":
    for alert in DEMO_ALERTS:
        print_report(alert, triage(alert))
