# SQ△D

An interactive Streamlit prototype for building festival squads, tracking ticket reservations, and unlocking shared festival rewards. The demo currently features **Beach, Please! 2027** in Costinești, Romania.

## Features

- **Squad entry:** join with the demo ticket code `TICKET-0000`, or open the demo squad directly.
- **Squad Meter:** manage a six-person roster, reserve a friend's spot for 48 hours, confirm payments, and track paid members with a circular progress indicator. Reserved tickets show a live countdown; each member can be marked paid individually.
- **Milestone perks:** claim rewards as the squad reaches 2, 4, and 6 paid members.
- **Vibe Card:** view shared artist preferences and generate a squad invite link.
- **Mystery Drops:** unlock festival quests and reveal demo pass codes as the paid squad grows.
- **Memory Capsule:** upload squad photos and videos and preview the post-festival memory capsule.
- **English and Romanian:** switch language from the control beside the login button in the top bar.

## Run locally

Requirements: Python 3.10+ and Streamlit.

```bash
pip install streamlit
streamlit run app.py
```

## Project files

- `app.py` — Streamlit interface, styling, session state, and demo flows.
- `README.md` — project overview and run instructions.

The prototype stores squad members, payments, reservations, and other demo state in Streamlit session state. It does not connect to a payment provider, database, or music-streaming service.
