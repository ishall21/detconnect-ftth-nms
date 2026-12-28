# DETCONNECT FTTH NMS — GitHub Starter

Starter for FTTH monitoring, testing, integration, and detection.
Includes offline unit tests and GitHub Actions CI for ONU LOS, PPPoE drops,
optical high-loss, brownout telemetry, and OTDR/GIS kilometer estimate logic.

## Quick start
```bash
pip install -r requirements.txt
pytest -q
python -m app.demo
```

## Production notes
BDCOM GP3600-16B MIB/OIDs must be verified against the exact firmware. Use SNMPv3 authPriv.
Use a read-only MikroTik API account. Keep secrets in GitHub Secrets or a secure NOC vault.
Prefer a secured self-hosted runner inside the NOC network. SNMP alone does not localize a
fiber break by kilometer; OTDR data and calibrated GIS route chainage are required.
Live adapters in this starter are intentionally placeholders.
