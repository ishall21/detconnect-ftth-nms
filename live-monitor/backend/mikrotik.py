import os
from datetime import datetime, timezone
from librouteros import connect

class RouterOSMonitor:
    """Read-only active PPPoE session poller."""
    def snapshot(self):
        host = os.environ["MIKROTIK_HOST"]
        api = connect(
            host=host,
            username=os.environ["MIKROTIK_USERNAME"],
            password=os.environ["MIKROTIK_PASSWORD"],
            port=int(os.getenv("MIKROTIK_PORT", "8729")),
            ssl=os.getenv("MIKROTIK_SSL", "true").lower() == "true",
            ssl_verify=os.getenv("MIKROTIK_SSL_VERIFY", "true").lower() == "true",
            timeout=float(os.getenv("MIKROTIK_TIMEOUT", "8")),
        )
        try:
            rows = list(api.path("ppp", "active").select(
                "name", "service", "caller-id", "address", "uptime", "session-id"
            ))
            rows = [r for r in rows if str(r.get("service", "pppoe")).lower() == "pppoe"]
            sessions = [{
                "username": r.get("name", "unknown"), "status": "ACTIVE",
                "router": os.getenv("MIKROTIK_LABEL", "DETCONNECT-CCR2116"),
                "uptime": r.get("uptime", "—"), "caller_id": r.get("caller-id", ""),
                "address": r.get("address", ""), "session_id": r.get("session-id", ""),
                "service": r.get("service", "pppoe")
            } for r in rows]
            alerts = []
            if not sessions:
                alerts.append({"time": datetime.now(timezone.utc).isoformat(),
                    "severity": "WARNING", "type": "PPPoE ACTIVE SESSIONS EMPTY",
                    "device": os.getenv("MIKROTIK_LABEL", "DETCONNECT-CCR2116"),
                    "detail": "No PPPoE active sessions returned; verify router/API access."})
            return {"router": {"name": os.getenv("MIKROTIK_LABEL", "DETCONNECT-CCR2116"),
                    "host": host, "status": "ONLINE", "pppoe_active": len(sessions)},
                    "pppoe": sessions, "alerts": alerts,
                    "polled_at": datetime.now(timezone.utc).isoformat()}
        finally:
            api.close()
