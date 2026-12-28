# CCR2116 read-only PPPoE monitor backend

Install and run on a secured NOC host reachable to CCR2116 over management LAN/VPN:
```bash
cd backend
python -m pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```
Set dashboard env values `DET_NMS_API_URL=http://<backend-host>:8000` and
`DET_NMS_API_TOKEN=<same token>`.

RouterOS: configure dedicated read-only user; restrict API-SSL service (TCP 8729)
and firewall to the backend/VPN source only. Never expose management ports publicly.
Use certificate verification where feasible. No router config is changed by this poller.

It reads current PPP active entries. Detecting DOWN subscribers requires comparing
against an authoritative provisioned subscriber list or billing system; active-session
table alone cannot identify all expected-but-disconnected customers.
