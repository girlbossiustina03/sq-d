import streamlit as st
import random

st.set_page_config(page_title="SQ△D | Beach, Please! & Nibiru", page_icon="△", layout="wide")

NEON_GREEN = "#47FA2F"
NEON_YELLOW = "#FAD52F"
PURE_BLACK = "#000000"
DARK_CARD = "#111111"

st.markdown(f"""
    <style>
    .stApp {{
        background-color: {PURE_BLACK};
        color: #FFFFFF;
    }}
    h1, h2, h3 {{
        color: {NEON_GREEN} !important;
        font-family: 'Courier New', monospace;
        letter-spacing: 1px;
    }}
    .squad-card {{
        background-color: {DARK_CARD};
        border: 2px solid {NEON_GREEN};
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
    }}
    .yellow-badge {{
        background-color: {NEON_YELLOW};
        color: {PURE_BLACK};
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 0.85em;
    }}
    .green-badge {{
        background-color: {NEON_GREEN};
        color: {PURE_BLACK};
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
        font-size: 0.85em;
    }}
    div.stButton > button {{
        background-color: {NEON_GREEN};
        color: {PURE_BLACK};
        font-weight: bold;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
    }}
    div.stButton > button:hover {{
        background-color: {NEON_YELLOW};
        color: {PURE_BLACK};
    }}
    </style>
""", unsafe_allow_html=True)

if "squad_name" not in st.session_state:
    st.session_state.squad_name = "COSTINESTI BOYZ"
if "members" not in st.session_state:
    st.session_state.members = [
        {"name": "Alex (You)", "paid": True, "artists": ["Travis Scott", "Yeat", "Ian"]},
        {"name": "Andrei", "paid": True, "artists": ["Travis Scott", "Playboi Carti", "Oscar"]},
    ]
if "capsule_unlocked" not in st.session_state:
    st.session_state.capsule_unlocked = False

col_logo, col_festival = st.columns([3, 1])
with col_logo:
    st.markdown(f"<h1 style='font-size: 3em; margin-bottom: 0;'>SQ<span style='color:{NEON_YELLOW};'>△</span>D</h1>", unsafe_allow_html=True)
    st.caption("THE SOCIAL ENGINE FOR BEACH, PLEASE! & NIBIRU")
with col_festival:
    festival = st.selectbox("Select Festival", ["BEACH, PLEASE! 2026", "NIBIRU FESTIVAL"])

st.divider()

tabs = st.tabs([
    "1. △ Squad Meter & Split-Lock",
    "2. ◈ Vibe Card (Wrapped)",
    "3. ❖ Mystery Drops",
    "4. ◉ Memory Capsule",
    "5. ⚡ Organizer ROI (Admin)"
])

with tabs[0]:
    st.subheader("Squad Mission & Split-Lock Pricing")
    
    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.session_state.squad_name = st.text_input("Squad Name", st.session_state.squad_name)
        
        st.markdown("**Live Demo Simulation (Add friends via your invite link):**")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("+ Friend Reserves Spot (Unpaid)"):
                names = ["Matei", "Daria", "Vlad", "Ioana", "Mihai", "Razvan"]
                artists_pool = ["Travis Scott", "Don Toliver", "Ken Carson", "Destroy Lonely", "AlbertNBN", "Rava"]
                new_name = random.choice(names) + f" #{len(st.session_state.members)+1}"
                st.session_state.members.append({
                    "name": new_name,
                    "paid": False,
                    "artists": random.sample(artists_pool, 3)
                })
        with b2:
            if st.button("✔ Confirm All Payments (Lock Price)"):
                for m in st.session_state.members:
                    m["paid"] = True

        st.markdown("### Squad Members:")
        for idx, m in enumerate(st.session_state.members):
            status = f"<span class='green-badge'>PAID (649 RON)</span>" if m["paid"] else f"<span class='yellow-badge'>RESERVED - EXPIRES IN 47:59:12</span>"
            st.markdown(f"""
                <div style='background:#181818; padding:10px; border-radius:8px; margin-bottom:6px; border-left: 4px solid {NEON_GREEN if m["paid"] else NEON_YELLOW};'>
                    <b>{m['name']}</b> &nbsp; {status}<br>
                    <small style='color:#aaa;'>Top Artists: {', '.join(m['artists'])}</small>
                </div>
            """, unsafe_allow_html=True)

    with c2:
        paid_count = sum(1 for m in st.session_state.members if m["paid"])
        
        st.markdown(f"""
            <div class='squad-card'>
                <span class='yellow-badge'>⏳ SPLIT & LOCK ACTIVE: 47h 58m LEFT</span>
                <h2 style='margin-top:10px;'>SQUAD METER: {paid_count} / 6 PAID</h2>
                <p style='color:#ccc;'>Ticket price locked at <b>649 RON</b> (instead of 799 RON Wave 3).</p>
            </div>
        """, unsafe_allow_html=True)
        
        progress = min(paid_count / 6.0, 1.0)
        st.progress(progress)

        st.markdown("#### Unlocked Perks:")
        st.markdown(f"{'✅' if paid_count >= 2 else '🔒'} **2 Friends:** Early Bird price locked for the entire squad")
        st.markdown(f"{'✅' if paid_count >= 4 else '🔒'} **4 Friends:** **FREE FAST-LANE** at festival entry")
        st.markdown(f"{'✅' if paid_count >= 6 else '🔒'} **6 Friends:** **50 RON WRISTBAND CREDIT** each + Secret Bar Access")

with tabs[1]:
    st.subheader("Squad Vibe Card (Shareable Story)")
    
    all_artists = [a for m in st.session_state.members for a in m["artists"]]
    top_artist = max(set(all_artists), key=all_artists.count) if all_artists else "Travis Scott"
    compat_score = min(65 + len(st.session_state.members) * 6, 99)

    col_preview, col_info = st.columns([1, 1.2])
    with col_preview:
        st.markdown(f"""
            <div style='background: linear-gradient(145deg, #000000 40%, #1a2e16 100%);
                        border: 3px solid {NEON_GREEN}; border-radius: 20px; padding: 30px; text-align: center;
                        box-shadow: 0 0 25px rgba(71, 250, 47, 0.25);'>
                <p style='color:{NEON_YELLOW}; font-weight:bold; letter-spacing:2px; margin:0;'>{festival}</p>
                <h1 style='font-size:2.5em; margin: 10px 0;'>SQ△D WRAPPED</h1>
                <div style='background:{NEON_GREEN}; color:#000; font-weight:900; padding:8px; border-radius:8px; font-size:1.3em;'>
                    {st.session_state.squad_name.upper()}
                </div>
                <h2 style='color:{NEON_YELLOW} !important; font-size:3em; margin:15px 0;'>{compat_score}%</h2>
                <p style='color:#fff; font-size:1.1em;'><b>MOSHPIT COMPATIBILITY</b></p>
                <hr style='border-color:#333;'>
                <p style='color:#aaa; margin:0;'>YOUR SHARED HEADLINER:</p>
                <h3 style='margin:5px 0;'>🔥 {top_artist.upper()} 🔥</h3>
                <p style='color:{NEON_GREEN}; font-size:0.85em; margin-top:20px;'>Join squad: sqad.app/{st.session_state.squad_name.lower().replace(' ', '')}</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col_info:
        st.markdown("### Why It Goes Viral:")
        st.write("Every squad member receives an auto-generated card matching the festival's visual identity.")
        st.info("📲 **1-Click Share to Instagram Story** → The sticker link routes directly to your squad's Split & Lock page.")
        if st.button("Generate Unique Invite Link"):
            st.code(f"https://sqad.live/join/{st.session_state.squad_name.lower().replace(' ', '-')}-vip26")

with tabs[2]:
    st.subheader("In-Festival Mystery Drops & Secret Quests")
    paid_count = sum(1 for m in st.session_state.members if m["paid"])
    
    st.write(f"Squad Status: **{paid_count} confirmed members**. Larger squads unlock hidden locations and flash perks inside the festival grounds.")
    
    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown(f"""
            <div class='squad-card'>
                <span class='green-badge'>UNLOCKED (2+ MEMBERS)</span>
                <h3>⚡ SECRET HYDRATION POINT</h3>
                <p>Next to Secondary Stage. Free water + powerbank swap for the whole squad between 22:00 - 00:00.</p>
            </div>
        """, unsafe_allow_html=True)
    with d2:
        badge = "<span class='green-badge'>UNLOCKED</span>" if paid_count >= 4 else "<span class='yellow-badge'>REQUIRES 4 MEMBERS</span>"
        st.markdown(f"""
            <div class='squad-card' style='border-color:{NEON_GREEN if paid_count>=4 else "#444"};'>
                {badge}
                <h3>🍹 POP-UP BAR 1+1</h3>
                <p>Secret QR code pushed at 23:30. You have 15 minutes to reach East Bar for 1+1 on any drink.</p>
            </div>
        """, unsafe_allow_html=True)
    with d3:
        badge = "<span class='green-badge'>UNLOCKED</span>" if paid_count >= 6 else "<span class='yellow-badge'>REQUIRES 6 MEMBERS</span>"
        st.markdown(f"""
            <div class='squad-card' style='border-color:{NEON_GREEN if paid_count>=6 else "#444"};'>
                {badge}
                <h3>🎤 SECRET SET ACCESS</h3>
                <p>Backstage / elevated deck access for a surprise artist announced 20 minutes before the set.</p>
            </div>
        """, unsafe_allow_html=True)

with tabs[3]:
    st.subheader("Squad Memory Capsule (Next-Year Retention)")
    st.write("All photos and videos taken by the squad during the festival stay locked in a shared capsule until Monday morning.")
    
    c_cap1, c_cap2 = st.columns([1, 1])
    with c_cap1:
        uploaded = st.file_uploader("Upload festival memories to your squad capsule", accept_multiple_files=True)
        if st.button("🔓 Simulate Monday Morning: Unlock Capsule & Aftermovie"):
            st.session_state.capsule_unlocked = True
            
    with c_cap2:
        if st.session_state.capsule_unlocked:
            st.markdown(f"""
                <div class='squad-card' style='border-color:{NEON_YELLOW};'>
                    <span class='yellow-badge'>CAPSULE UNLOCKED</span>
                    <h2>🎬 {st.session_state.squad_name} - AFTERMOVIE READY!</h2>
                    <ul>
                        <li><b>Hours spent at Mainstage:</b> 14.5 hrs</li>
                        <li><b>Drinks ordered together:</b> 28</li>
                        <li><b>Top live artist watched:</b> Travis Scott</li>
                    </ul>
                    <p style='color:{NEON_GREEN}; font-weight:bold;'>🔥 2027 RE-LOCK: Re-register your squad in the next 48h to lock the lowest ticket tier of the year (499 RON)!</p>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.info("🔒 The capsule is sealed until the festival ends. (Click the button on the left for demo).")

with tabs[4]:
    st.subheader("Financial Impact & Virality (Organizer Dashboard)")
    
    s1, s2, s3 = st.columns(3)
    with s1:
        ticket_price = st.slider("Average Ticket Price (RON)", 400, 1200, 650)
    with s2:
        avg_bar_spend = st.slider("Avg Bar/Food Spend per Attendee (RON)", 100, 800, 300)
    with s3:
        bonus_credit = st.slider("Wristband Bonus Credit at 6 Friends (RON)", 0, 150, 50)

    real_cost_bonus = bonus_credit * 0.30
    revenue_per_new_friend = ticket_price + avg_bar_spend
    net_gain_per_referral = revenue_per_new_friend - real_cost_bonus
    roi_multiplier = round(net_gain_per_referral / max(real_cost_bonus, 1), 1)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Viral Coefficient (K-Factor)", "1.42", "+42% organic growth")
    m2.metric("Real Cost of Wristband Bonus", f"{real_cost_bonus:.0f} RON", f"Perceived value: {bonus_credit} RON")
    m3.metric("New Revenue per Referred Friend", f"{revenue_per_new_friend} RON", "Ticket + Bar Spend")
    m4.metric("Squad Campaign ROI", f"{roi_multiplier}x", "vs. Paid Meta/TikTok Ads")