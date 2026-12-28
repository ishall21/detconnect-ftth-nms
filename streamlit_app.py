import os
import time
from datetime import datetime
import pandas as pd
import plotly.express as px
import streamlit as st
import requests

st.set_page_config(page_title="DETCONNECT FTTH NMS", page_icon="🌐", layout="wide")

st.markdown("""
<style>
.stApp {background:#0b1220;color:#e7edf7}
[data-testid="stMetric"] {background:#111c2e;border:1px solid #26364e;padding:14px;border-radius:12px}
section[data-testid="stSidebar"] {background:#101a2b}
h1,h2,h3 {color:#e7edf7}
</style>
""", unsafe_allow_html=True)

API_BASE = os.getenv("DET_NMS_API_URL", "").rstrip("/")
API_TOKEN = os.getenv("DET_NMS_API_TOKEN", "")

def get_live_payload():
    """Optional integration contract: GET {API_BASE}/api/v1/dashboard.
    Expected JSON keys: summary, olt, onu, pppoe, optical, power, events, history.
    This starter falls back to sample telemetry if no API URL is configured.
    """
    if not API_BASE:
        return None, "Demo telemetry (API endpoint not configured)"
    try:
        headers = {"Authorization": f"Bearer {API_TOKEN}"} if API_TOKEN else {}
        response = requests.get(f"{API_BASE}/api/v1/dashboard", headers=headers, timeout=5)
        response.raise_for_status()
        return response.json(), "Live API telemetry"
    except requests.RequestException as exc:
        return None, f"API unavailable; showing demo telemetry ({exc.__class__.__name__})"

def demo_payload():
    return {
        "summary": {"olts_online": 2, "olts_total": 2, "onu_online": 1248, "onu_down": 17,
                    "pppoe_active": 1196, "pppoe_down": 23, "critical_alerts": 3},
        "olt": [
            {"name":"BDCOM GP3600-16B-01","host":"OLT-01","status":"ONLINE","pon_ports":16,"onus":638,"cpu_pct":24,"uptime":"21d 04h"},
            {"name":"BDCOM GP3600-16B-02","host":"OLT-02","status":"ONLINE","pon_ports":16,"onus":627,"cpu_pct":31,"uptime":"8d 13h"},
        ],
        "onu": [
            {"onu_id":"ONU-002","subscriber":"DEMO Subscriber 002","pon":"0/1/3","nap_fat":"NAP-01 / FAT-03","status":"LOS","rx_dbm":-28.4},
            {"onu_id":"ONU-018","subscriber":"DEMO Subscriber 018","pon":"0/1/5","nap_fat":"NAP-02 / FAT-01","status":"OFFLINE","rx_dbm":None},
            {"onu_id":"ONU-101","subscriber":"DEMO Subscriber 101","pon":"0/2/1","nap_fat":"NAP-08 / FAT-02","status":"HIGH LOSS","rx_dbm":-25.8},
        ],
        "pppoe": [
            {"username":"demo_002","status":"DOWN","router":"CCR2116-EDGE","uptime":"—"},
            {"username":"demo_101","status":"ACTIVE","router":"CCR2216-CORE","uptime":"4d 02h"},
        ],
        "optical": [
            {"onu_id":"ONU-002","rx_dbm":-28.4,"threshold_dbm":-28.0,"severity":"CRITICAL"},
            {"onu_id":"ONU-101","rx_dbm":-25.8,"threshold_dbm":-25.0,"severity":"WARNING"},
            {"onu_id":"ONU-202","rx_dbm":-22.1,"threshold_dbm":-25.0,"severity":"NORMAL"},
        ],
        "power": [
            {"device":"OLT-01 DC Supply","voltage_v":45.1,"minimum_v":48.0,"status":"BROWNOUT"},
            {"device":"OLT-02 DC Supply","voltage_v":53.2,"minimum_v":48.0,"status":"NORMAL"},
        ],
        "events": [
            {"time":"2026-12-28 03:34:10","severity":"CRITICAL","type":"BROWNOUT","device":"OLT-01","detail":"DC voltage 45.1 V below configured minimum 48.0 V"},
            {"time":"2026-12-28 03:33:55","severity":"CRITICAL","type":"OPTICAL HIGH LOSS","device":"ONU-002","detail":"RX -28.4 dBm"},
            {"time":"2026-12-28 03:33:20","severity":"WARNING","type":"PPPoE SESSION DROP","device":"CCR2116-EDGE","detail":"Aggregate active sessions below baseline"},
        ],
        "history": [
            {"time":"03:00","onu_online":1261,"pppoe_active":1212},
            {"time":"03:05","onu_online":1260,"pppoe_active":1210},
            {"time":"03:10","onu_online":1258,"pppoe_active":1207},
            {"time":"03:15","onu_online":1254,"pppoe_active":1204},
            {"time":"03:20","onu_online":1251,"pppoe_active":1201},
            {"time":"03:25","onu_online":1248,"pppoe_active":1196},
        ],
    }

st.sidebar.title("🌐 DETCONNECT NMS")
st.sidebar.caption("FTTH Network Operations Center")
page = st.sidebar.radio("Navigation", ["Overview", "OLT Monitoring", "ONU / LOS", "PPPoE Subscribers", "Optical / Power", "Events & Detection", "Integration"])
refresh = st.sidebar.slider("Refresh interval (seconds)", 10, 120, 30)
auto_refresh = st.sidebar.checkbox("Auto-refresh", value=False)
st.sidebar.caption(f"Last UI render: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

payload, source_label = get_live_payload()
if payload is None:
    payload = demo_payload()

st.title("DETCONNECT FTTH NMS")
st.caption(f"Telemetry source: **{source_label}**  •  Refresh setting: {refresh}s")

if source_label.startswith("Demo") or source_label.startswith("API unavailable"):
    st.warning(
        "DEMO MODE: Dashboard values are sample telemetry "
        "unless a compatible API endpoint is configured.",
        icon="⚠️",
    )
else:
    st.success("Connected to dashboard API")


summary = payload.get("summary", {})
if page == "Overview":
    a,b,c,d,e = st.columns(5)
    a.metric("OLTs Online", f"{summary.get('olts_online',0)} / {summary.get('olts_total',0)}")
    b.metric("ONU Online", f"{summary.get('onu_online',0):,}")
    c.metric("ONU Down", f"{summary.get('onu_down',0):,}")
    d.metric("PPPoE Active", f"{summary.get('pppoe_active',0):,}")
    e.metric("Critical Alerts", f"{summary.get('critical_alerts',0)}")

    left,right = st.columns([1.25,1])
    with left:
        st.subheader("Subscriber trend")
        hist = pd.DataFrame(payload.get("history", []))
        if not hist.empty and "time" in hist:
            fig = px.line(hist, x="time", y=["onu_online","pppoe_active"], markers=True,
                          labels={"value":"Subscribers","variable":"Series","time":"Time"})
            fig.update_layout(template="plotly_dark", paper_bgcolor="#0b1220", plot_bgcolor="#0b1220")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("History data not supplied by API.")
    with right:
        st.subheader("OLT health")
        olt_df = pd.DataFrame(payload.get("olt", []))
        if not olt_df.empty:
            st.dataframe(olt_df, use_container_width=True, hide_index=True)
        else:
            st.info("No OLT records.")
    st.subheader("Latest events")
    st.dataframe(pd.DataFrame(payload.get("events", [])), use_container_width=True, hide_index=True)

elif page == "OLT Monitoring":
    st.subheader("OLT inventory and health")
    st.dataframe(pd.DataFrame(payload.get("olt", [])), use_container_width=True, hide_index=True)

elif page == "ONU / LOS":
    st.subheader("ONU subscriber status")
    onu_df = pd.DataFrame(payload.get("onu", []))
    if not onu_df.empty:
        choice = st.selectbox("Filter status", ["ALL"] + sorted(onu_df["status"].dropna().unique().tolist()))
        view = onu_df if choice == "ALL" else onu_df[onu_df["status"] == choice]
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.metric("Records shown", len(view))
    else:
        st.info("No ONU data returned.")

elif page == "PPPoE Subscribers":
    st.subheader("PPPoE session inventory")
    pppoe_df = pd.DataFrame(payload.get("pppoe", []))
    if not pppoe_df.empty:
        choice = st.selectbox("Filter session", ["ALL"] + sorted(pppoe_df["status"].dropna().unique().tolist()))
        view = pppoe_df if choice == "ALL" else pppoe_df[pppoe_df["status"] == choice]
        st.dataframe(view, use_container_width=True, hide_index=True)
    else:
        st.info("No PPPoE session data returned.")

elif page == "Optical / Power":
    col1,col2 = st.columns(2)
    with col1:
        st.subheader("Optical receive levels")
        optical_df = pd.DataFrame(payload.get("optical", []))
        if not optical_df.empty:
            fig = px.bar(optical_df, x="onu_id", y="rx_dbm", color="severity",
                         labels={"rx_dbm":"RX level (dBm)","onu_id":"ONU"})
            fig.update_layout(template="plotly_dark", paper_bgcolor="#0b1220", plot_bgcolor="#0b1220")
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(optical_df, use_container_width=True, hide_index=True)
        else:
            st.info("No optical telemetry.")
    with col2:
        st.subheader("Power telemetry / brownout")
        power_df = pd.DataFrame(payload.get("power", []))
        if not power_df.empty:
            st.dataframe(power_df, use_container_width=True, hide_index=True)
        else:
            st.info("Power telemetry requires supported sensor/UPS data.")

elif page == "Events & Detection":
    st.subheader("NOC event feed")
    events_df = pd.DataFrame(payload.get("events", []))
    if not events_df.empty:
        st.dataframe(events_df, use_container_width=True, hide_index=True)
        csv = events_df.to_csv(index=False).encode("utf-8")
        st.download_button("Export events CSV", csv, "detconnect-nms-events.csv", "text/csv")
    else:
        st.info("No events.")

elif page == "Integration":
    st.subheader("API integration status")
    st.write("Dashboard reads a JSON endpoint at `/api/v1/dashboard` from the configured API base URL.")
    st.code("DET_NMS_API_URL=https://your-nms-api.example\nDET_NMS_API_TOKEN=your-token", language="bash")
    st.markdown("""
**Required JSON sections:** `summary`, `olt`, `onu`, `pppoe`, `optical`, `power`, `events`, `history`.

This UI is ready for API integration, but does not directly poll the OLT or MikroTik. Configure a secured backend that polls BDCOM SNMP and RouterOS API. Validate OIDs and access policy for the exact equipment/firmware before production.
""")

if auto_refresh:
    time.sleep(refresh)
    st.rerun()
