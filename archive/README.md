# Historical reference only

`legacy_dashboard/app.py` is the original Streamlit + Plotly dashboard, preserved
byte-for-byte. Its old model/report paths and root-level training instruction are
historical and are not active commands for this layout. Do not launch it as the
NetSentinels final dashboard. Future reuse is limited to CSV upload, schema alignment,
metrics display and export ideas after the shared inference protocol is implemented.

`legacy_environment/requirements-lock.txt` preserves the original full environment
snapshot, including Plotly. The root requirements files describe the installed
environment; native-library policy restrictions are documented in the root README.
The original top-level `requirements.txt` remains in Git history.

For the exact old source tree, inspect commit
`bad77971d75ec770412a40e8b4c01cbe678e321c` in this repository's Git history.
Nothing here is imported by active code.
