<div align="center">

<img src="assets/sqad-logo.svg" alt="SQ▼D! site logo" width="300">

**Plan your Beach, Please! 2027 festival squad.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=plastic&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Built_with-Streamlit-FF4B4B?style=plastic&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Open issues](https://img.shields.io/github/issues/girlbossiustina03/sq-d?style=plastic)](https://github.com/girlbossiustina03/sq-d/issues)

[Why SQ▼D](#why-sqd) · [Features](#features) · [Run the app](#run-the-app) · [Try the demo](#try-the-demo) · [Button guide](#button-and-section-guide) · [Invite links](#how-the-invite-link-generator-works) · [Roadmap](#future-roadmap) · [Limitations](#data-and-limitations)

</div>

---

## About

SQ▼D is an interactive Streamlit prototype for building a festival group, picking favorite artists, managing demo ticket reservations, and collecting shared memories. The demo is themed around **Beach, Please! 2027** in Costinești, Romania.

SQ▼D is designed as an **extension to the existing official Beach, Please! app**, not a replacement for it. The official app stays the place for tickets, lineup, and festival information. SQ▼D adds a social layer on top, aimed at fans and audience engagement: friends form a squad, unlock rewards together, share a card, take part in on-site quests, and keep their memories afterwards.

## Why SQ▼D

The idea is to give fans a reason to open the official app before, during, and after the festival, and a reason to bring friends with them. These are the design goals. This prototype has no real usage data, so none of the effects below are measured results.

| Fan behavior | SQ▼D feature | Intended effect for the official app |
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
> Open the live prototype directly in your browser:  
> **https://rmdhccpsej5iy5th95pqdr.streamlit.app/**

## Contents

- [Why SQ▼D](#why-sqd)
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
git clone [https://github.com/girlbossiustina03/sq-d.git](https://github.com/girlbossiustina03/sq-d.git)
cd sq-d
