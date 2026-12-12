# SQ△D

**The Social Growth & Retention Layer for Beach, Please! & Nibiru**

SQ△D is an interactive Streamlit prototype demonstrating a group-ticketing, social virality, in-festival gamification, and post-event retention engine built for **Beach, Please! 2026** (Costinești, RO) and **Nibiru Festival** (Black Sea Coast).

---

## Features

The app is organized into five interactive tabs inside [app.py](app.py):

1. **Squad Meter & Split-Lock**
   - Live squad builder with editable squad name, roster management, and interactive demo controls (`+ Friend Reserves Spot`, `Confirm All Payments`, individual `Pay` / `Remove`, and `Reset`).
   - 6-slot **Squad Meter** tracking confirmed vs. reserved spots and locked Early Bird savings (`649 RON` vs `799 RON` for Beach, Please!; `599 RON` vs `749 RON` for Nibiru).
   - **Milestone Perks** unlocked by confirmed headcount:
     - **2 Friends:** Early Bird price locked for the entire squad
     - **4 Friends:** Free fast-lane gate entry
     - **6 Friends:** 50 RON wristband credit each + Secret Bar access

2. **Vibe Card (Wrapped)**
   - Live **SQ△D WRAPPED** pass preview displaying the squad's festival edition, vibe DNA, **Moshpit Compatibility** score, and shared headliner.
   - **Squad Taste Breakdown** showing the top overlapping artists across squad members.
   - **Unique Invite Link** generator (`https://sqad.live/join/<slug>-vip26`).

3. **Mystery Drops**
   - Squad-size-gated in-festival quests and flash drops with claimable pass codes:
     - **2+ Members:** Secret Hydration Point (`SQAD-HYDRO-26`)
     - **4+ Members:** Pop-Up Bar 1+1 (`SQAD-BAR11-EAST`)
     - **6+ Members:** Secret Set Access (`SQAD-STAGE-VIP6`)

4. **Memory Capsule**
   - Shared media vault supporting photo/video uploads (`.png`, `.jpg`, `.jpeg`, `.webp`, `.mp4`, `.mov`).
   - Time-lock simulation (`Simulate Monday Morning: Unlock Capsule` / `Re-Seal`) revealing squad recap highlights, uploaded photo previews, and a 48-hour **2027 Early Re-Lock** offer (`499 RON`).

5. **Organizer ROI (Admin)**
   - Interactive unit-economics simulator with sliders for average ticket price, bar/food spend, and 6-friend wristband bonus credit.
   - Calculates real COGS cost of wristband credits (30% COGS), net gain per referred attendee, revenue mix, and campaign ROI multiplier.

---

## Getting Started

### Prerequisites

- Python 3.10+
- [Streamlit](https://streamlit.io/)

### Installation & Run

```bash
git clone https://github.com/girlbossiustina03/sq-d.git
cd sq-d
pip install streamlit
streamlit run app.py
```

---

## Project Structure

```text
sq-d/
├── app.py       # Single-file Streamlit application (UI, custom dark neon CSS, session state, and simulators)
└── README.md
```

---

## Notes

This repository is an interactive product demo. All squad members, artist overlaps, invite links, quest pass codes, and recap metrics run in local Streamlit session state (`st.session_state`) without a backend database, payment gateway, or music-streaming OAuth integration.
