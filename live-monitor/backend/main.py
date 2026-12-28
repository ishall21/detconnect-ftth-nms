import os
from datetime import datetime, timezone
from fastapi import FastAPI, Header, HTTPException
from mikrotik import RouterOSMonitor

app = FastAPI(title="DETCONNECT NMS RouterOS API", version="0.1.0")
monitor = RouterOSMonitor()

@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}

@app.get("/api/v1/dashboard")
def dashboard(authorization: str | None = Header(default=None)):
    expected = os.getenv("DET_NMS_API_TOKEN", "")
    if expected and authorization != f"Bearer {expected}":
        raise HTTPException(status_code=401, detail="Unauthorized")
    try:
        data = monitor.snapshot()
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"RouterOS polling failed ({type(exc).__name__})")
    sessions = data["pppoe"]
    return {
        "summary": {"olts_online": 0, "olts_total": 0, "onu_online": 0, "onu_down": 0,
                    "pppoe_active": len(sessions), "pppoe_down": 0,
                    "critical_alerts": len(data["alerts"])},
        "olt": [], "onu": [], "pppoe": sessions, "optical": [], "power": [],
        "events": data["alerts"], "history": [], "router": data["router"],
        "source": "MikroTik RouterOS API", "polled_at": data["polled_at"]
    }
