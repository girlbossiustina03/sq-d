# SQ△D

An interactive Streamlit prototype for building festival squads, tracking ticket reservations, and unlocking shared festival rewards. The demo currently features **Beach, Please! 2027** in Costinești, Romania.

## Features

- **Squad entry:** create a squad and become its first paid member. Share the generated Vibe Card invite URL so friends can join with their ticket code.
- **Squad Meter:** manage a six-person roster, reserve a friend's spot for 72 hours, confirm payments, and track paid members with a circular progress indicator. A reservation keeps the ticket price in effect when it was made.
- **Milestone perks:** claim rewards as the squad reaches 2, 4, and 6 paid members.
- **Vibe Card:** view shared artist preferences and generate a copyable squad invite link that opens the friend join form.
- **Mystery Drops:** unlock festival quests and reveal demo pass codes as the paid squad grows.
- **Memory Capsule:** upload squad photos and videos and preview the post-festival memory capsule.
- **English and Romanian:** switch language from the control beside the login button in the top bar.

## Run locally

Requirements: Python 3.10+ and Streamlit.

```bash
pip install streamlit
streamlit run app.py --server.address 0.0.0.0 --server.port 8502
```

Open the **Local URL** printed in the terminal (currently `http://localhost:8502`). Invite links use the port of the running app. Port 8501 is unavailable in this environment.

## Project files

- `app.py` — Streamlit interface, styling, session state, and demo flows.
- `README.md` — project overview and run instructions.

The prototype stores squad members, payments, reservations, and other demo state in Streamlit session state. It does not connect to a payment provider, database, or music-streaming service.

## Sharing invite links

Streamlit listens on the network so another device on the same Wi-Fi can open an invite link. For a hosted deployment, set `SQAD_PUBLIC_URL` to the public app URL so generated invite links use that address. A public deployment or tunnel is required for friends outside your local network.
