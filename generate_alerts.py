"""
Step 1 - Generate a synthetic monitoring-alert dataset for the IT Incident Copilot.

No real company data is used. Hosts, services and alert types are generic.
Run:  python generate_alerts.py
Output: data/alerts.csv
"""

import os
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N_ALERTS = 5000

ALERT_TYPES = {
    # alert_type: (service, base resolve minutes, metric name)
    "high_cpu":          ("web-app",   45,  "cpu_pct"),
    "disk_space":        ("storage",   60,  "disk_used_pct"),
    "memory_pressure":   ("app-server", 50, "mem_used_pct"),
    "service_down":      ("api",       90,  "uptime_pct"),
    "network_latency":   ("network",   40,  "latency_ms"),
    "db_connections":    ("database",  70,  "active_conns"),
    "ssl_expiry":        ("security",  120, "days_to_expiry"),
    "backup_failed":     ("backup",    100, "failed_jobs"),
}

PRIORITY_SLA_MIN = {"P1": 60, "P2": 240, "P3": 480, "P4": 1440}
HOSTS = [f"srv-{env}-{i:02d}" for env in ("prod", "uat", "dev") for i in range(1, 9)]


def metric_value(alert_type, severity):
    crit = severity == "CRITICAL"
    if alert_type in ("high_cpu", "memory_pressure", "disk_space"):
        return round(RNG.uniform(92, 100) if crit else RNG.uniform(80, 92), 1)
    if alert_type == "service_down":
        return round(RNG.uniform(0, 60) if crit else RNG.uniform(60, 95), 1)
    if alert_type == "network_latency":
        return round(RNG.uniform(500, 2000) if crit else RNG.uniform(150, 500), 0)
    if alert_type == "db_connections":
        return int(RNG.integers(450, 600) if crit else RNG.integers(300, 450))
    if alert_type == "ssl_expiry":
        return int(RNG.integers(0, 3) if crit else RNG.integers(3, 14))
    return int(RNG.integers(3, 10) if crit else RNG.integers(1, 3))  # backup_failed


def main():
    start = pd.Timestamp("2025-01-01")
    rows = []
    for i in range(N_ALERTS):
        alert_type = RNG.choice(list(ALERT_TYPES))
        service, base_resolve, metric_name = ALERT_TYPES[alert_type]
        host = RNG.choice(HOSTS)
        env = host.split("-")[1]
        severity = RNG.choice(["WARNING", "CRITICAL"], p=[0.65, 0.35])

        # Priority depends on environment and severity
        if env == "prod":
            priority = "P1" if severity == "CRITICAL" else RNG.choice(["P2", "P3"])
        elif env == "uat":
            priority = RNG.choice(["P2", "P3"]) if severity == "CRITICAL" else "P3"
        else:
            priority = "P4"

        ts = start + pd.Timedelta(minutes=int(RNG.integers(0, 365 * 24 * 60)))
        business_hours = int(ts.weekday() < 5 and 8 <= ts.hour < 17)
        prior_alerts_24h = int(RNG.poisson(1.5 if severity == "WARNING" else 3))
        open_tickets_queue = int(RNG.integers(0, 25))

        # Time to resolve: driven by type, severity, out-of-hours, queue load, repeat alerts
        resolve = base_resolve
        # Higher-priority alerts get faster attention from the team
        resolve *= {"P1": 0.22, "P2": 0.9, "P3": 1.3, "P4": 2.0}[priority]
        resolve *= 1.4 if severity == "CRITICAL" else 1.0
        resolve *= 1.0 if business_hours else 1.8
        resolve *= 1 + open_tickets_queue / 30
        resolve *= 1 + prior_alerts_24h * 0.08
        resolve *= RNG.lognormal(mean=0, sigma=0.5)  # noise
        resolve = int(max(5, resolve))

        sla = PRIORITY_SLA_MIN[priority]
        rows.append({
            "alert_id": f"ALT-{i:05d}",
            "timestamp": ts,
            "host": host,
            "environment": env,
            "service": service,
            "alert_type": alert_type,
            "severity": severity,
            "priority": priority,
            "metric_name": metric_name,
            "metric_value": metric_value(alert_type, severity),
            "business_hours": business_hours,
            "prior_alerts_24h": prior_alerts_24h,
            "open_tickets_queue": open_tickets_queue,
            "sla_minutes": sla,
            "time_to_resolve_min": resolve,
            "sla_breached": int(resolve > sla),
        })

    df = pd.DataFrame(rows).sort_values("timestamp").reset_index(drop=True)
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/alerts.csv", index=False)

    print(f"Saved {len(df)} alerts to data/alerts.csv")
    print(f"Overall breach rate: {df.sla_breached.mean():.1%}")
    print("\nBreach rate by priority:")
    print(df.groupby("priority").sla_breached.mean().round(3))


if __name__ == "__main__":
    main()
