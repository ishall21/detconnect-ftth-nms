# DETCONNECT FTTH NMS Dashboard (Streamlit)

## Run in GitHub Codespaces
Open the Codespaces terminal in the repository directory, then:

```bash
python -m pip install -r dashboard/requirements.txt
streamlit run dashboard/streamlit_app.py --server.address 0.0.0.0
```

Codespaces should detect port **8501**. In the **Ports** tab, set port 8501 visibility as appropriate (Private recommended), then click **Open in Browser**.

## Pages
Overview, OLT Monitoring, ONU/LOS, PPPoE Subscribers, Optical/Power, Events & Detection, Integration.

## Important
The UI currently shows clearly labeled sample data by default. It does not yet directly poll your BDCOM OLT or MikroTik routers. To use real telemetry, set `DET_NMS_API_URL` and optional `DET_NMS_API_TOKEN` to a secured backend implementing `GET /api/v1/dashboard` and returning the JSON sections described in the Integration page. Implement the backend with validated BDCOM SNMP MIB/OIDs and read-only RouterOS API access. Never commit secrets or expose network management ports publicly.
