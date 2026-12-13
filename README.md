<div align="center">

<img src="assets/sqad-logo.jpg" alt="SQ△D! site logo" width="360">

**Plan your Beach, Please! 2027 festival squad.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=plastic&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Built_with-Streamlit-FF4B4B?style=plastic&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Open issues](https://img.shields.io/github/issues/girlbossiustina03/sq-d?style=plastic)](https://github.com/girlbossiustina03/sq-d/issues)

[Features](#features) · [Run the app](#run-the-app) · [Try the demo](#try-the-demo) · [How to use it](#how-to-use-it) · [Data and limitations](#data-and-limitations)

</div>

---

## About

SQ△D is an interactive Streamlit prototype for building a festival group, picking favorite artists, managing demo ticket reservations, and collecting shared memories. The demo is themed around **Beach, Please! 2027** in Costinești, Romania.

> [!NOTE]
> Everything in this demo is an example. The perks, mystery drops, ticket tiers, prices, thresholds, rewards, artists, and all other content are placeholders for illustration. Any of it can be changed, rethought, or replaced as the concept develops.

> [!IMPORTANT]
> There is no public hosted app link configured yet. To open the page, run it locally using the steps below. GitHub Pages cannot host this Python Streamlit app.

## Contents

- [Features](#features)
- [Run the app](#run-the-app)
  - [Windows](#windows-powershell)
  - [macOS and Linux](#macos-and-linux)
  - [Open the page](#open-the-page)
- [Try the demo](#try-the-demo)
- [How to use it](#how-to-use-it)
- [How it works](#how-it-works)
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
| **Vibe Card** | See the squad's shared artist preferences and create an invite link. |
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

## How it works

- `app.py` contains the Streamlit interface, demo flows, styles, and application logic.
- Streamlit reruns the script as users interact with controls. Fragments isolate areas such as artist selection and the squad dashboard, and cached functions reuse calculations and generated media.
- The shared registry stores squad state, invite tokens, reservations, and uploaded capsule files in the running Python process. It is shared by browser sessions connected to that process.
- Pillow prepares capsule images. `imageio-ffmpeg` is used when available to generate recap media; the app has a browser-based fallback when a local FFmpeg binary is unavailable.

## Project files

| File | Purpose |
|---|---|
| [`app.py`](app.py) | Streamlit UI, demo logic, styling, and in-memory state |
| [`requirements.txt`](requirements.txt) | Python dependencies |
| [`.streamlit/config.toml`](.streamlit/config.toml) | Local Streamlit server configuration |

## Data and limitations

This is a demo prototype, and all of its content (perks, drops, tiers, prices, and rewards) is example material that can be changed or redesigned. It does not connect to a real ticketing or payment service, database, authentication provider, or music-streaming service. Ticket codes and the owner access code are demo credentials, not secure authentication.

Squads, ticket usage, reservations, invite tokens, and uploaded capsule files remain in memory and are cleared when the app process stops. The default local invite links use `localhost`; they are not public internet links. Uploaded media also consumes memory while the process runs.

---

<div align="center">

Made for the Beach, Please! squad experience · [Report a bug or request a feature](https://github.com/girlbossiustina03/sq-d/issues)

</div>
