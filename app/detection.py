from app.models import Alert


def detect_onu_los(onus: list[dict]) -> list[Alert]:
    alerts = []
    for onu in onus:
        if str(onu.get("status", "")).upper() in {"LOS", "OFFLINE", "DOWN"}:
            alerts.append(Alert("ONU_LOS", "warning", str(onu.get("onu_id", "unknown-onu")),
                "ONU reports LOS/offline; correlate with PON and NAP/FAT inventory.",
                {"status": onu.get("status"), "nap_fat": onu.get("nap_fat")}))
    return alerts

def detect_pppoe_drop(session_count: int, baseline_count: int, threshold_pct: float = 10.0) -> Alert | None:
    if baseline_count <= 0:
        return None
    drop_pct = max(0.0, (baseline_count - session_count) / baseline_count * 100)
    if drop_pct >= threshold_pct:
        severity = "critical" if drop_pct >= 30 else "warning"
        return Alert("PPPOE_SESSION_DROP", severity, "PPPoE aggregate",
            f"Sessions dropped by {drop_pct:.1f}% (baseline {baseline_count}, current {session_count}).",
            {"drop_pct": round(drop_pct, 2), "baseline": baseline_count, "current": session_count})
    return None

def detect_optical_high_loss(rx_dbm: float, warning_threshold_dbm: float = -25.0,
                             critical_threshold_dbm: float = -28.0, subject: str = "ONU") -> Alert | None:
    if rx_dbm <= critical_threshold_dbm:
        severity = "critical"
    elif rx_dbm <= warning_threshold_dbm:
        severity = "warning"
    else:
        return None
    return Alert("OPTICAL_HIGH_LOSS", severity, subject,
        f"Optical receive level {rx_dbm:.1f} dBm crosses configured threshold.",
        {"rx_dbm": rx_dbm, "warning_threshold_dbm": warning_threshold_dbm,
         "critical_threshold_dbm": critical_threshold_dbm})

def detect_brownout(voltage_v: float, min_voltage_v: float, subject: str = "OLT power") -> Alert | None:
    if voltage_v >= min_voltage_v:
        return None
    return Alert("BROWNOUT", "critical", subject,
        f"Voltage {voltage_v:.2f} V is below configured minimum {min_voltage_v:.2f} V.",
        {"voltage_v": voltage_v, "min_voltage_v": min_voltage_v})

def estimate_fault_km(otdr_distance_m: float, route_chainage_offset_m: float = 0.0) -> float:
    if otdr_distance_m < 0 or route_chainage_offset_m < 0:
        raise ValueError("Distances must be non-negative.")
    return (otdr_distance_m + route_chainage_offset_m) / 1000.0
