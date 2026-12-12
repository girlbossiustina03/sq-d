# SQ△D

**The Social Growth & Retention Layer for Beach, Please! & Nibiru**

SQ△D is an interactive Streamlit prototype showcasing a group-ticketing, social virality, in-festival gamification, and post-event retention engine designed for **Beach, Please! 2026** (Costinești, RO) and **Nibiru Festival** (Black Sea Coast).

---

## Features

- **Squad entry flow:** visitors choose **Join a squad** or **See my squad**. Joining uses the demo ticket code `TICKET-0000`, then asks for a name and up to three favorite artists before opening the shared squad dashboard.

The application is organized into five centered navigation categories inside [app.py](app.py):

1. **Squad Meter & Split-Lock**
   - Live squad builder with editable squad name, artist taste tags, and interactive demo controls (`+ Friend Reserves Spot`, `Confirm All Payments`, individual `Pay` / `Remove`, and `Reset`).
   - 6-slot **Squad Meter** tracking paid vs. reserved spots and locked Early Bird pricing (`649 RON` vs. `799 RON` for Beach, Please!; `599 RON` vs. `749 RON` for Nibiru).
   - **Vertical Milestone Tier Locks**: interactive vertical tier progression with pressable lock buttons (`🔓` / `🔒`) to inspect each tier's reward and view unlocked tiers:
     - **Tier 1 · 2 Friends:** Early Bird price locked for the entire squad
     - **Tier 2 · 4 Friends:** Free fast-lane entry at festival gates
     - **Tier 3 · 6 Friends:** 50 RON wristband credit each + Secret Bar access

2. **Vibe Card (Wrapped)**
   - Live **SQ△D WRAPPED** pass preview displaying the selected festival edition, vibe DNA, **Moshpit Compatibility** score, and shared headliner.
   - **Squad Taste Breakdown** ranking overlapping artists across squad members.
   - **Unique Invite Link** generator (`https://sqad.live/join/<slug>-vip26`).

3. **Mystery Drops**
   - Squad-size-gated in-festival quests and flash drops with revealable QR pass codes:
     - **2+ Members:** Secret Hydration Point (`SQAD-HYDRO-26`)
     - **4+ Members:** Pop-Up Bar 1+1 (`SQAD-BAR11-EAST`)
     - **6+ Members:** Secret Set Access (`SQAD-STAGE-VIP6`)

4. **Memory Capsule**
   - Shared squad media vault supporting photo and video uploads (`.png`, `.jpg`, `.jpeg`, `.webp`, `.mp4`, `.mov`).
   - Time-lock toggle (`Simulate Monday Morning: Unlock Capsule` / `Re-Seal`) revealing aftermovie highlights, uploaded image previews, and a 48-hour **2027 Early Re-Lock** offer (`499 RON`).

5. **Organizer ROI (Admin)**
   - Interactive unit-economics simulator with sliders for average ticket price, average bar/food spend, and 6-friend wristband bonus credit.
   - Computes real COGS cost of wristband credits (30% COGS), net gain per referred attendee, revenue mix, and campaign ROI multiplier.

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
├── app.py       # Streamlit application (theme, CSS, state management, and 5 interactive tabs)
└── README.md    # Project overview and usage guide
```

---

## Notes

This repository is an interactive product demo. All squad members, artist overlaps, invite links, quest pass codes, and recap metrics run locally in Streamlit session state (`st.session_state`) without an external database, payment gateway, or music-streaming OAuth integration.
