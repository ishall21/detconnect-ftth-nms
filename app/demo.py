from app.detection import (
    detect_brownout,
    detect_onu_los,
    detect_optical_high_loss,
    detect_pppoe_drop,
    estimate_fault_km,
)


def main():
    alerts = detect_onu_los([
        {"onu_id": "ONU-001", "status": "ONLINE"},
        {"onu_id": "ONU-002", "status": "LOS", "nap_fat": "NAP-01/FAT-03"},
    ])
    for alert in [detect_pppoe_drop(900, 1000, 8),
                  detect_optical_high_loss(-28.4, subject="ONU-002"),
                  detect_brownout(45.1, 48.0, subject="OLT-01 DC supply")]:
        if alert:
            alerts.append(alert)
    for alert in alerts:
        print(f"[{alert.severity.upper()}] {alert.rule} | {alert.subject} | {alert.message}")
    print(f"OTDR event at 12400m => {estimate_fault_km(12400):.2f} km (demo)")

if __name__ == "__main__":
    main()
