<div align="center">

<img src="assets/sqad-logo.svg" alt="SQ△D! site logo" width="300">

**Plan your Beach, Please! 2027 festival squad.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=plastic&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Built_with-Streamlit-FF4B4B?style=plastic&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Open issues](https://img.shields.io/github/issues/girlbossiustina03/sq-d?style=plastic)](https://github.com/girlbossiustina03/sq-d/issues)

[Why SQ△D](#why-sqd) · [Features](#features) · [Run the app](#run-the-app) · [Try the demo](#try-the-demo) · [Button guide](#button-and-section-guide) · [Invite links](#how-the-invite-link-generator-works) · [Roadmap](#future-roadmap) · [Limitations](#data-and-limitations)

</div>

---

## About

SQ△D is an interactive Streamlit prototype for building a festival group, picking favorite artists, managing demo ticket reservations, and collecting shared memories. The demo is themed around **Beach, Please! 2027** in Costinești, Romania.

SQ△D is designed as an **extension to the existing official Beach, Please! app**, not a replacement for it. The official app stays the place for tickets, lineup, and festival information. SQ△D adds a social layer on top, aimed at fans and audience engagement: friends form a squad, unlock rewards together, share a card, take part in on-site quests, and keep their memories afterwards.

## Why SQ△D

The idea is to give fans a reason to open the official app before, during, and after the festival, and a reason to bring friends with them. These are the design goals. This prototype has no real usage data, so none of the effects below are measured results.

| Fan behavior | SQ△D feature | Intended effect for the official app |
|---|---|---|
| Buying tickets alone or at the last minute | **Group ticketing** with 72-hour holds and tiered rewards at 2, 4, and 6 paid friends | Friends commit together and earlier, which supports the early sales wave |
| Telling friends about the festival | **Vibe Card** (9:16 story or 1:1 post) with a personal join link | Fans post something they want to share, and each link can bring a new user into the app (organic referrals) |
| Opening the app once and forgetting it | **Mystery Drops** and secret quests that unlock as the squad grows | A reason to open the app during the festival, together with friends |
| Leaving the festival and disconnecting | **Memory Capsule** that stays sealed until Monday morning | A reason to come back after the festival and to re-lock for 2027 |
| Never reviewing the app | Shared moments (rewards claimed, card posted, capsule opened) | More happy, engaged users at the moments when they are most likely to leave a good rating or review |

In short: social group-ticketing, interactive cards, on-site quests, and post-festival memories should raise retention, drive referrals, and, through that, support better ratings and reviews for the official app.

> [!NOTE]
> Everything in this demo is an example. The perks, mystery drops, ticket tiers, prices, thresholds, rewards, artists, and all other content are placeholders for illustration. Any of it can be changed, rethought, or replaced as the concept develops.

> [!IMPORTANT]
> There is no public hosted app link configured yet. To open the page, run it locally using the steps below. GitHub Pages cannot host this Python Streamlit app.

## Contents

- [Why SQ△D](#why-sqd)
- [Features](#features)
- [Run the app](#run-the-app)
  - [Windows](#windows-powershell)
  - [macOS and Linux](#macos-and-linux)
  - [Open the page](#open-the-page)
- [Try the demo](#try-the-demo)
- [How to use it](#how-to-use-it)
- [Button and section guide](#button-and-section-guide)
- [How the invite link generator works](#how-the-invite-link-generator-works)
- [How it works](#how-it-works)
- [Future roadmap](#future-roadmap)
- [Known demo notes and mobile compatibility](#known-demo-notes-and-mobile-compatibility)
- [Project files](#project-files)
- [Data and limitations](#data-and-limitations)

## Features

| Area | What you can do |
|---|---|
| **Squads** | Create a squad or join the default demo squad. Add your name and choose up to five favorite artists. Squads have up to six members. |
| **Invites** | Share a general squad invite or reserve a ticket and send its reserved-ticket invite link to a guest. |
| **Squad Meter** | View members, roles, paid status, reservation countdown, and progress toward a full squad. Owners can reserve demo tickets; guests can confirm a reserved ticket with **Pay**. |
| **Ticket tiers** | See the demo ticket price saved with a reservation. New reservations use the lower demo price after two members have paid. |
| **Milestone perks** | Unlock and claim squad rewards at 2, 4, and 6 paid members. |
| **Vibe Card** | See the squad's shared artist preferences, pick a card format and colors, generate an invite link, and share or download the card as a PNG. |
| **Mystery Drops** | Unlock demo festival quests and reveal pass codes as the paid squad grows. |
| **Memory Capsule** | Upload photos and videos to a shared squad vault. Unlock the capsule to view its gallery and generated recap when available; seal it again to hide the contents. |
| **Language** | Switch the interface between English and Romanian from the top bar. |

## Run the app

You need **Python 3.10 or later**. Clone the repository and move into its folder, or download the ZIP from GitHub and open a terminal in the extracted folder:

```bash
git clone https://github.com/girlbossiustina03/sq-d.git
cd sq-d
```

Then run the commands for your operating system below.

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

If PowerShell prevents environment activation, use the environment's Python directly:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

### Open the page

After Streamlit starts, the terminal prints a **Local URL**, usually [`http://localhost:8501`](http://localhost:8501). Open that address in your browser. The app binds to `127.0.0.1` by default. Keep the terminal open while using the app; press **Ctrl+C** there to stop it.

To access it from another device on your local network, start Streamlit with a network address and use your computer's LAN IP:

```bash
streamlit run app.py --server.address 0.0.0.0
```

Invite links currently use `localhost`, so they are intended for browser sessions on the same computer. Both sessions must use the same running app process to share squad changes. Use **Refresh squad** in Squad Meter to load changes made by another session.

## Try the demo

The app starts on a welcome screen. Click **Create Squad** to make a new group, or use **Login** and the owner code to open the preloaded demo squad.

| Demo access | Value |
|---|---|
| Owner access code | `OWNER-0000` |
| Demo ticket codes | `TICKET-0000` through `TICKET-0005` |
| Preloaded squad | `COSTINESTI BOYZ` |

Ticket codes can only be used or reserved once during the current app process. **Reset demo** on the welcome screen clears the demo registry and releases tickets. Restarting the process also clears demo data.

## How to use it

```mermaid
flowchart LR
    A[Open the app] --> B{Choose a path}
    B -->|New group| C[Create squad and choose artists]
    B -->|Existing group| D[Join with ticket or invite]
    C --> E[Squad dashboard]
    D --> E
    E --> F[Squad Meter]
    E --> G[Vibe Card and invites]
    E --> H[Mystery Drops]
    E --> I[Memory Capsule]
```

1. **Create or join.** For a new squad, enter its name, your name, and an unused demo ticket code. Choose up to five artists. To join, use a ticket through the welcome flow or open an invite link and provide your name and artist picks.
2. **Manage the squad.** Use the dashboard's section selector to switch between **Squad Meter**, **Vibe Card**, **Mystery Drops**, and **Memory Capsule**.
3. **Invite a guest.** As owner, choose **Reserve** in Squad Meter and share the generated reserved-ticket link. Reservations last 72 hours in the running demo. A guest opens the link and uses **Pay** to confirm.
4. **Save memories.** Upload photos or videos in Memory Capsule. **Simulate Monday Morning: Unlock Capsule** previews the gallery and recap; **Re-Seal** hides the capsule again.

## Button and section guide

### Welcome screen and top bar

| Control | What it does |
|---|---|
| **Create Squad** | Starts a new squad. Enter the squad name, your name, and an unused demo ticket code, then press **Continue to artists** and pick up to five artists. |
| **Login** | Opens the owner login. Enter the owner access code `OWNER-0000` and press **Log in** to open the preloaded `COSTINESTI BOYZ` squad as its owner. |
| **EN / RO** | Switches the whole interface between English and Romanian. Names, codes, and tokens are not translated. |
| **Reset demo (free all tickets)** | Clears the shared demo registry and releases all ticket codes. |
| **Back / Back to details** | Returns to the previous step of the sign-up flow. |

### Squad Meter

| Control | What it does |
|---|---|
| **Your Squad Name** | A text field for the squad name (up to 28 characters). Press **Enter** to rename. A status line confirms the new name or warns if the field is empty. |
| **Reserve** | Owner only. Reserves a ticket slot for a guest and holds it for **72 hours**. Disabled when the squad already has six members. The price saved is the lower demo price once two members have paid. |
| **Share join link** | Appears on a reserved member. Opens a panel with **Copy link**, **Instagram**, **WhatsApp**, and **Facebook** to send that guest their reserved-ticket invite. |
| **Pay** | Used by the guest to confirm a reserved ticket. The member becomes paid, which moves the squad toward the next tier. |
| **Refresh squad** | Owner only. Reloads the squad from the shared registry so changes made in another browser session appear. |
| **Tier 1 / 2 / 3 lock buttons** | Tiers unlock at **2, 4, and 6 paid members**. A lock stays disabled and shows how many more paid friends are needed. Once a tier is unlocked, press its lock to reveal the reward text. A revealed tier stays revealed. A progress timeline and an "Unlocked Tiers" summary show where the squad stands. |

### Vibe Card

| Control | What it does |
|---|---|
| **Card format** | **Story 9:16** is the full card with vibe tags and tier progress. **Post 1:1** is a compact square without those two blocks. |
| **Card colors** | **Neon Pink**, **Beach Sun**, **Ocean**, or **Lime**. The choice recolors the card and the Squad Taste Breakdown (LINEUP OVERLAP) on the right. It is not saved between sessions. |
| **Generate Unique Invite Link** | Creates a general squad invite and puts the real link on the card. See [the next section](#how-the-invite-link-generator-works). |
| **Copy link, Instagram, WhatsApp, Facebook** | Appear after the link is generated. **Copy link** copies the invite URL. The social buttons share the card image with the link where the browser allows it. **Instagram** copies the image and opens Instagram, because there is no direct story-sharing API. |
| **Download card as PNG** | Saves the card as `sqad-vibe-card-story.png` or `sqad-vibe-card-post.png`. It depends on the browser allowing downloads from the embedded frame. |

### Mystery Drops

| Control | What it does |
|---|---|
| **Reveal QR Pass** | Appears on a drop once the squad has enough paid members (2, 4, or 6). It shows an "Active quest pass" code to show to festival staff at the drop point. Locked drops show how many more members are needed. |

### Memory Capsule

| Control | What it does |
|---|---|
| **File uploader** | Adds photos (png, jpg, jpeg, webp) and clips (mp4, mov) to the shared squad vault. Files stay in memory while the app runs. |
| **Simulate Monday Morning: Unlock Capsule** | Demo shortcut that unlocks the capsule for the whole squad and shows the gallery and generated recap. |
| **Re-Seal** | Locks the capsule again and hides its contents. |

## How the invite link generator works

The Vibe Card first shows only a vanity slug, `sqad.app/<squad>`, which is a placeholder and not a working link.

After you press **Generate Unique Invite Link**:

1. The app creates a new general invite token for your squad and stores it in the shared registry.
2. It builds the link in this format:

   ```text
   <app origin>/?invite=<token>
   ```

   The origin is read from the request headers (`Host` and `X-Forwarded-Proto`). Run locally it is `http://localhost:<port>`; deployed it is `https://<your-app>.streamlit.app`. If the headers are missing, the `APP_URL` secret is used, then `http://localhost:8517`.
3. The real link replaces the vanity slug on the card, so the picture you share or download carries the same link that **Copy link** copies.
4. Opening that link in a browser takes a guest to the join flow for your squad.

When the app runs locally the link starts with `localhost` and only works on the same computer. Once deployed at a public address, the same code produces shareable links. In the share panel, **Copy link** and the share buttons rebuild the link from the browser's current address, so it always matches the page you are on. Each press of the button creates a new token.

## How it works

- `app.py` contains the Streamlit interface, demo flows, styles, and application logic.
- Streamlit reruns the script as users interact with controls. Fragments isolate areas such as artist selection and the squad dashboard, and cached functions reuse calculations and generated media.
- The shared registry stores squad state, invite tokens, reservations, and uploaded capsule files in the running Python process. It is shared by browser sessions connected to that process.
- Pillow prepares capsule images. `imageio-ffmpeg` is used when available to generate recap media; the app has a browser-based fallback when a local FFmpeg binary is unavailable.

## Future roadmap

These features are planned and are **not** in the current prototype.

- **Music options in the Memory Capsule collage.** Let users pick a background track from Beach, Please! artists and festival anthems for their photo collage.
- **AI-generated Beach, Please! style collages and reels.** An AI generator that builds recaps in the official Beach, Please! look, blending squad photos with official festival clips and stage highlights.
- **Interactive Beach, Please! festival map.** A mini-map of the festival grounds that shows where to find active Mystery Drops and secret spots in real time.
- **Expanded group perks.** More squad incentives, such as **6+1 free tickets** (buy 6, get the 7th free), group drink and merch bundles, and multi-year loyalty rewards.

## Project files

| File | Purpose |
|---|---|
| [`app.py`](app.py) | Streamlit UI, demo logic, styling, and in-memory state |
| [`assets/`](assets) | Logo files used by this README |
| [`requirements.txt`](requirements.txt) | Python dependencies |
| [`.streamlit/config.toml`](.streamlit/config.toml) | Local Streamlit server configuration |

## Known demo notes and mobile compatibility

### Ticket state and resetting the demo

The demo keeps squads, ticket usage, reservations, and invite tokens in a shared registry inside the running app process. If you do not reset it, a ticket code that was already used can stay locked after you select artists, even if you log out, or close and reopen the app on the same device. The next person to try that code may then see a message that the spot is already claimed.

To avoid this, always press **Reset demo (free all tickets)** on the welcome screen after logging out. If you are stuck on the login or artist selection page, refresh it, go back to the welcome screen, and press **Reset**. This frees the demo ticket codes `TICKET-0000` through `TICKET-0005` for the next test run. Restarting the app process also clears everything.

### Mobile functionality and responsiveness

SQ△D works on mobile devices as well. Streamlit renders layout spacing, modals, and scrolling slightly differently in mobile browsers, so some screens can look less polished than on desktop. Further mobile UI polish is planned for future iterations.

## Data and limitations

This is a demo prototype, and all of its content (perks, drops, tiers, prices, and rewards) is example material that can be changed or redesigned. It does not connect to a real ticketing or payment service, database, authentication provider, or music-streaming service. Ticket codes and the owner access code are demo credentials, not secure authentication.

Squads, ticket usage, reservations, invite tokens, and uploaded capsule files remain in memory and are cleared when the app process stops. The default local invite links use `localhost`; they are not public internet links. Uploaded media also consumes memory while the process runs.

---

<div align="center">

Made for the Beach, Please! squad experience · [Report a bug or request a feature](https://github.com/girlbossiustina03/sq-d/issues)

</div>
