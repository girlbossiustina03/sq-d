# SQ△D

An interactive Streamlit prototype for building festival squads, reserving tickets, and unlocking shared festival rewards. The demo features **Beach, Please! 2027** in Costinești, Romania.

## Features

- **Create a squad:** enter a squad name, your name, and a required demo ticket code. Pick up to five favorite artists from square, selectable tiles before creating the squad.
- **Join a squad:** join with a demo ticket or through an invite link. New members enter their details first, then select up to five artists.
- **Squad Meter:** manage a six-person roster, reserve a ticket for 72 hours, confirm payments, and track paid members with a progress ring. A reservation keeps the ticket price in effect when it was made.
- **Member roles:** roster labels identify the owner, the signed-in guest, and other guests.
- **Join links:** generate a general invite from the Vibe Card or reserve a ticket from the roster. Reserved-ticket links disappear after payment.
- **Milestone perks:** claim rewards at 2, 4, and 6 paid members.
- **Vibe Card:** view shared artist preferences and copy a squad invite URL.
- **Mystery Drops:** unlock festival quests and reveal demo pass codes as the paid squad grows.
- **Memory Capsule:** upload photos and videos to a shared squad capsule. When unlocked, photos play as an animated collage with each uploader's name; uploaded videos can be played in the app.
- **English and Romanian:** switch language from the control beside Login in the top bar.

## Rendering and cached work

The artist picker, Squad Meter, and active squad dashboard render as Streamlit fragments, so interactions in those areas can update their component without rebuilding the entire page. The dashboard does not poll on a timer; use **Refresh squad** to load roster changes made in another browser session. The reservation countdown has its own one-second fragment while a ticket is reserved.

Squad summary calculations and the generated Memory Capsule photo reel use Streamlit's data cache. Repeated renders with unchanged roster or image data reuse the cached result. Uploaded capsule media and squad records remain in the app process's in-memory shared registry, as described below.

## Run locally

Requirements: Python 3.10+.

```bash
pip install streamlit pillow
streamlit run app.py
```

Open the **Local URL** printed in the terminal. The project config binds Streamlit to `127.0.0.1` on port `8502`, usually `http://localhost:8502`. Invite links use `localhost` and the same port as the running app, so they work on the same computer.

Demo credentials:

- Owner login: `OWNER-0000`
- Ticket codes: `TICKET-0000` through `TICKET-0005`

Each ticket code can be used or reserved once in the running app.

## Project files

- `app.py` — Streamlit interface, styling, in-memory squad state, and demo flows.
- `.streamlit/config.toml` — local-only Streamlit server configuration.
- `README.md` — project overview and run instructions.

The prototype does not connect to a payment provider, database, or music-streaming service. Squad records, ticket usage, reservations, and capsule uploads are held in memory and reset when the app process stops.
