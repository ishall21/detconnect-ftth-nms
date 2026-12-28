# DETCONNECT CCR2116 live monitoring add-on

Deploy `backend` on a NOC host or Codespace that can reach the CCR2116 management address
over private LAN/VPN. Configure a dedicated read-only RouterOS API-SSL account and environment
variables; never commit credentials. The backend provides GET `/api/v1/dashboard`, compatible
with the previously built Streamlit dashboard integration contract. Dashboard remains demo mode
until it can reach this backend.

Important: Do not expose RouterOS API ports publicly. Session usernames, caller IDs, and IPs
are operationally sensitive.
