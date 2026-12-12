# SQ△D

An interactive Streamlit prototype for building festival squads, reserving tickets, and unlocking shared festival rewards. The demo features **Beach, Please! 2027** in Costinești, Romania.

## Features

- **Create a squad:** create a named squad with yourself as its first paid member.
- **Squad Meter:** manage a six-person roster, reserve a ticket for 72 hours, confirm payments, and track paid members with a progress ring. A reservation keeps the ticket price in effect when it was made.
- **Member roles:** roster labels identify the owner, the signed-in guest, and other guests.
- **Join links:** generate a general invite from the Vibe Card (guests enter a ticket code) or reserve a ticket from the roster to create a guest link. The roster shows its copyable reserved-ticket link until the ticket is paid.
- **Milestone perks:** claim rewards at 2, 4, and 6 paid members.
- **Vibe Card:** view shared artist preferences and copy a squad invite URL.
- **Mystery Drops:** unlock festival quests and reveal demo pass codes as the paid squad grows.
- **Memory Capsule:** upload squad photos and videos and preview the post-festival memory capsule.
- **English and Romanian:** switch language from the control beside Login in the top bar.

## Run locally

Requirements: Python 3.10+ and Streamlit.

```bash
pip install streamlit
streamlit run app.py
```

Open the **Local URL** printed in the terminal (currently `http://localhost:8502`). The project config uses port 8502 because port 8501 is unavailable in this environment. The app binds to `127.0.0.1`; invite links use `localhost` and the same port as the running app.

The demo also includes the owner login code `OWNER-0000` and ticket codes `TICKET-0000` through `TICKET-0005`.

## Project files

- `app.py` — Streamlit interface, styling, session state, and demo flows.
- `.streamlit/config.toml` — local-only Streamlit server configuration.
- `README.md` — project overview and run instructions.

The prototype stores squad members, payments, reservations, and other demo state in Streamlit session state. It does not connect to a payment provider, database, or music-streaming service.
