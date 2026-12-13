
import base64
import hashlib
import html
import io
import random
import re
import os
import re as _re
import secrets
import shutil
import subprocess
import tempfile
import threading
import textwrap
import time
from urllib.parse import quote, urlsplit
import streamlit as st
from PIL import Image, ImageOps

st.set_page_config(
    page_title="SQ▼D! | Beach, Please!",
    page_icon="data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Cpolygon points='6,6 94,6 50,94' fill='%23FFEA00'/%3E%3C/svg%3E",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ACCENT_COLOR = "#F000D4"
NEON_YELLOW = "#FAD52F"
PERK_GOLD = "#B89A45"
PURE_BLACK = "#050608"
SURFACE_1 = "#0C0F14"
SURFACE_2 = "#131820"
BORDER_SUBTLE = "#232A36"
TEXT_MUTED = "#94A3B8"

FESTIVAL_META = {
    "BEACH, PLEASE! 2027": {
        "location": "COSTINEȘTI, RO",
        "dates": "JULY 2027",
        "wave_price": 799,
        "locked_price": 649,
        "vibe": "RAGE & COASTAL TRAP",
        "accent": ACCENT_COLOR,
    },
}

FRIEND_NAMES = ["Matei", "Daria", "Vlad", "Ioana", "Mihai", "Razvan", "Elena", "Stefan"]
ARTISTS_POOL = [
    "Adi", "Alina Eremia", "Ami", "Andrei Banuta", "Antonia",
    "Carla's Dreams", "Dayana", "DJ Project", "Erika Isaac", "Eva Timush",
    "Holy Molly", "Inna", "Irina Rimes", "Killa Fonic", "Minelli", "EMAA",
    "Nicole Cherry", "Noua Unspe", "Randi", "Rares", "Sickotoy", "Stefania",
    "The Motans", "Vescan",
]
ARTIST_IMAGES = {
    "Adi": "https://globalrecords.com/wp-content/uploads/2023/08/Adi-2.jpg",
    "Alina Eremia": "https://globalrecords.com/wp-content/uploads/2023/08/1.jpg",
    "Ami": "https://globalrecords.com/wp-content/uploads/2020/06/Ami-1.jpg",
    "Andrei Banuta": "https://globalrecords.com/wp-content/uploads/2024/04/resize-andrei-banuta.jpg",
    "Antonia": "https://globalrecords.com/wp-content/uploads/2023/08/3-2.jpg",
    "Carla's Dreams": "https://globalrecords.com/wp-content/uploads/2020/06/Carlas-Dreams-1.jpg",
    "Dayana": "https://globalrecords.com/wp-content/uploads/2023/08/dayana-3.jpg",
    "DJ Project": "https://globalrecords.com/wp-content/uploads/2020/06/DJ-Project-1.jpg",
    "Erika Isaac": "https://globalrecords.com/wp-content/uploads/2023/08/Erika-1.jpg",
    "Eva Timush": "https://globalrecords.com/wp-content/uploads/2023/07/5.jpg",
    "Holy Molly": "https://globalrecords.com/wp-content/uploads/2021/10/holy-molly-main-image.jpg",
    "Inna": "https://globalrecords.com/wp-content/uploads/2023/08/Via0006-scaled.jpg",
    "Irina Rimes": "https://globalrecords.com/wp-content/uploads/2021/10/irina-rimes-main-image.jpg",
    "Killa Fonic": "https://globalrecords.com/wp-content/uploads/2021/10/killa-fonic-main-image.jpg",
    "Minelli": "https://globalrecords.com/wp-content/uploads/2023/08/minelli-1.jpg",
    "EMAA": "https://globalrecords.com/wp-content/uploads/2021/10/emaa-main-image.jpg",
    "Nicole Cherry": "https://globalrecords.com/wp-content/uploads/2022/02/main-image1.jpg",
    "Noua Unspe": "https://globalrecords.com/wp-content/uploads/2024/04/911-4.jpg",
    "Randi": "https://globalrecords.com/wp-content/uploads/2022/07/main-image1-1.jpg",
    "Rares": "https://globalrecords.com/wp-content/uploads/2023/08/Rares-1.jpg",
    "Sickotoy": "https://globalrecords.com/wp-content/uploads/2021/10/sickotoy-main-image.jpg",
    "Stefania": "https://globalrecords.com/wp-content/uploads/2024/04/OUR-ARTIST-.jpeg",
    "The Motans": "https://globalrecords.com/wp-content/uploads/2023/08/3-1.jpg",
    "Vescan": "https://globalrecords.com/wp-content/uploads/2023/08/vescan-1.jpg",
}
DEMO_TICKET_CODE = "TICKET-0000"
DEMO_TICKET_CODES = tuple(f"TICKET-{number:04d}" for number in range(6))
OWNER_ACCESS_CODE = "OWNER-0000"

DEFAULT_MEMBERS = [
    {"id": "default-owner", "role": "owner", "name": "Alex", "paid": True, "artists": ["Killa Fonic", "INNA", "Sickotoy"]},
    {"id": "default-guest", "role": "guest", "name": "Andrei", "paid": True, "artists": ["Killa Fonic", "Erika Isac", "Carla's Dreams"]},
]


@st.cache_resource(show_spinner=False)
def get_shared_registry() -> dict:
    """Keep demo squads and invite tokens shared between browser sessions."""
    return {
        "lock": threading.RLock(),
        "squads": {
            "default": {
                "name": "COSTINESTI BOYZ",
                "members": [dict(member, artists=list(member["artists"])) for member in DEFAULT_MEMBERS],
                "ticket_inventory": list(DEMO_TICKET_CODES),
                "general_invite": None,
                "capsule_media": [],
                "capsule_unlocked": False,
            }
        },
        "invites": {},
        "used_tickets": set(),
    }


def reset_demo_registry() -> None:
    """Restore the shared demo to its initial squad and release all tickets."""
    registry = get_shared_registry()
    with registry["lock"]:
        registry["squads"].clear()
        registry["squads"]["default"] = {
            "name": "COSTINESTI BOYZ",
            "members": [dict(member, artists=list(member["artists"])) for member in DEFAULT_MEMBERS],
            "ticket_inventory": list(DEMO_TICKET_CODES),
            "general_invite": None,
            "capsule_media": [],
            "capsule_unlocked": False,
        }
        registry["invites"].clear()
        registry["used_tickets"].clear()
        registry["sessions"] = {}


def reset_local_session() -> None:
    """Return this browser session to the clean welcome state."""
    for key in list(st.session_state):
        if key not in {"language"}:
            st.session_state.pop(key, None)
    st.query_params.clear()
    init_state()


def sync_from_shared() -> None:
    """Refresh this browser session from its shared squad record."""
    registry = get_shared_registry()
    squad_id = st.session_state.get("squad_id", "default")
    with registry["lock"]:
        squad = registry["squads"].get(squad_id)
        if squad:
            st.session_state.squad_name = squad["name"]
            st.session_state.last_squad_name = squad["name"]
            st.session_state.members = [dict(member, artists=list(member["artists"])) for member in squad["members"]]
            st.session_state.capsule_media = list(squad.get("capsule_media", []))
            st.session_state.capsule_unlocked = bool(squad.get("capsule_unlocked", False))


def sync_to_shared() -> None:
    """Persist this session's editable squad fields for invitees and owners."""
    registry = get_shared_registry()
    squad_id = st.session_state.get("squad_id", "default")
    with registry["lock"]:
        squad = registry["squads"].get(squad_id)
        if squad:
            squad["name"] = st.session_state.get("squad_name", squad["name"])


def store_capsule_uploads(uploaded_files) -> list[dict]:
    """Add new memory capsule uploads to the shared squad record."""
    registry = get_shared_registry()
    squad_id = st.session_state.get("squad_id", "default")
    with registry["lock"]:
        squad = registry["squads"].get(squad_id)
        if not squad:
            return []
        media = squad.setdefault("capsule_media", [])
        known_digests = {item["digest"] for item in media}
        member_id = st.session_state.get("current_member_id")
        current_member = next(
            (member for member in squad["members"] if member.get("id") == member_id),
            None,
        )
        uploader_name = current_member.get("name", "Squad member") if current_member else "Squad member"
        for upload in uploaded_files or []:
            data = upload.getvalue()
            digest = hashlib.sha256(data).hexdigest()
            if digest in known_digests:
                continue
            media.append({
                "digest": digest,
                "name": upload.name,
                "type": upload.type or "application/octet-stream",
                "data": data,
                "uploaded_by": uploader_name,
            })
            known_digests.add(digest)
        return list(media)


def set_capsule_unlocked(unlocked: bool) -> None:
    """Share the capsule's sealed or unlocked state with the whole squad."""
    registry = get_shared_registry()
    squad_id = st.session_state.get("squad_id", "default")
    with registry["lock"]:
        squad = registry["squads"].get(squad_id)
        if squad:
            squad["capsule_unlocked"] = unlocked
    st.session_state.capsule_unlocked = unlocked


def get_base_url() -> str:
    """Live app origin from request headers; falls back to APP_URL secret, then localhost."""
    try:
        headers = st.context.headers
        host = headers.get("X-Forwarded-Host") or headers.get("Host")
        if host:
            host = host.split(",")[0].strip()
            is_local = host.split(":")[0] in ("localhost", "127.0.0.1", "0.0.0.0", "[::1]")
            proto = (headers.get("X-Forwarded-Proto") or ("http" if is_local else "https")).split(",")[0].strip()
            return f"{proto}://{host}"
    except Exception:
        pass
    try:
        return str(st.secrets.get("APP_URL", "http://localhost:8517")).rstrip("/")
    except Exception:
        return "http://localhost:8517"


def make_invite_link(token: str) -> str:
    """Build an invite URL on the live app origin (localhost when run locally)."""
    return f"{get_base_url()}/?invite={quote(token)}"


def create_general_invite(squad_id: str) -> str:
    registry = get_shared_registry()
    with registry["lock"]:
        squad = registry["squads"][squad_id]
        if not squad["general_invite"]:
            token = secrets.token_urlsafe(12)
            squad["general_invite"] = token
            registry["invites"][token] = {"squad_id": squad_id, "member_id": None, "ticket_code": None}
        return squad["general_invite"]


def create_squad(
    squad_name: str,
    owner_name: str,
    artists: list[str],
    owner_ticket_code: str = "",
) -> tuple[bool, str]:
    """Create a squad with its creator as the first paid member."""
    registry = get_shared_registry()
    squad_id = secrets.token_urlsafe(9)
    display_owner_name = owner_name.strip()
    ticket_code = owner_ticket_code.strip().upper()
    owner = {
        "id": secrets.token_urlsafe(8),
        "role": "owner",
        "name": display_owner_name,
        "paid": True,
        "artists": list(artists),
        "ticket_code": ticket_code or None,
        # Joined with an already-purchased ticket: no tier price applies.
        "ticket_price": None,
        "existing_ticket": True,
    }
    clean_name = squad_name.strip()
    with registry["lock"]:
        if not ticket_code:
            return False, "Enter your ticket code."
        if ticket_code not in DEMO_TICKET_CODES:
            return False, "Enter a valid demo ticket code, from TICKET-0000 through TICKET-0005."
        already_assigned = any(
            member.get("ticket_code") == ticket_code
            for squad in registry["squads"].values()
            for member in squad["members"]
        )
        if ticket_code in registry["used_tickets"] or already_assigned:
            return False, "That ticket has already been used or reserved."
        registry["squads"][squad_id] = {
            "name": clean_name,
            "members": [owner],
            "ticket_inventory": list(DEMO_TICKET_CODES),
            "general_invite": None,
            "capsule_media": [],
            "capsule_unlocked": False,
        }
        if ticket_code:
            registry["used_tickets"].add(ticket_code)

    st.session_state.squad_id = squad_id
    st.session_state.squad_name = clean_name
    st.session_state.last_squad_name = clean_name
    st.session_state.members = [dict(owner, artists=list(owner["artists"]))]
    st.session_state.is_squad_owner = True
    st.session_state.current_member_id = owner["id"]
    st.session_state.active_section = "Squad Meter"
    st.session_state.entry_view = "squad"
    return True, ""


def clear_expired_reservations(registry: dict, squad_id: str) -> None:
    """Release expired reserved spots and their ticket codes."""
    squad = registry["squads"].get(squad_id)
    if not squad:
        return
    now = time.time()
    expired = [
        member for member in squad["members"]
        if not member.get("paid")
        and not member.get("invite_claimed")
        and member.get("reserved_until") is not None
        and member["reserved_until"] <= now
    ]
    if not expired:
        return
    expired_ids = {member.get("id") for member in expired}
    expired_tokens = {member.get("invite_token") for member in expired if member.get("invite_token")}
    squad["members"] = [member for member in squad["members"] if member.get("id") not in expired_ids]
    for token in expired_tokens:
        registry["invites"].pop(token, None)


def reserve_owner_ticket(squad_id: str, ticket_price: int) -> tuple[dict | None, str | None]:
    """Reserve one of the owner's available tickets and create its join link."""
    registry = get_shared_registry()
    with registry["lock"]:
        clear_expired_reservations(registry, squad_id)
        squad = registry["squads"][squad_id]
        if len(squad["members"]) >= 6:
            return None, "This squad already has six members."
        claimed_codes = {member.get("ticket_code") for member in squad["members"] if member.get("ticket_code")}
        available = next((code for code in squad["ticket_inventory"] if code not in claimed_codes and code not in registry["used_tickets"]), None)
        if available is None:
            return None, "No unreserved demo tickets remain for this squad."
        token = secrets.token_urlsafe(12)
        member_id = secrets.token_urlsafe(8)
        member = {
            "id": member_id,
            "role": "guest",
            "name": f"Reserved guest #{len(squad['members']) + 1}",
            "paid": False,
            "artists": [],
            "ticket_code": available,
            "ticket_price": ticket_price,
            "invite_token": token,
            "invite_claimed": False,
            "reserved_until": time.time() + 72 * 3600,
        }
        squad["members"].append(member)
        registry["invites"][token] = {"squad_id": squad_id, "member_id": member_id, "ticket_code": available}
        return dict(member, artists=list(member["artists"])), None


def join_with_ticket(ticket_code: str, member_name: str, favorites: list[str]) -> tuple[bool, str]:
    """Use a valid demo ticket to add a paid member to the default squad."""
    registry = get_shared_registry()
    code = ticket_code.strip().upper()
    with registry["lock"]:
        clear_expired_reservations(registry, "default")
        squad = registry["squads"]["default"]
        if code not in squad["ticket_inventory"]:
            return False, "Ticket not recognized. Use one of TICKET-0000 through TICKET-0005."
        if code in registry["used_tickets"] or any(member.get("ticket_code") == code for member in squad["members"]):
            return False, "That ticket has already been used or reserved."
        if len(squad["members"]) >= 6:
            return False, "This squad is full. A squad can have up to 6 members."
        member_id = secrets.token_urlsafe(8)
        # Already-purchased ticket: verified, never shown with a squad-tier discount.
        squad["members"].append({"id": member_id, "role": "guest", "name": member_name.strip(), "paid": True, "artists": list(favorites), "ticket_code": code, "ticket_price": None, "existing_ticket": True})
        registry["used_tickets"].add(code)
        st.session_state.current_member_id = member_id
        return True, ""


def join_from_invite(token: str, member_name: str, favorites: list[str], ticket_code: str = "") -> tuple[bool, str, str | None]:
    """Accept a general squad invite or claim a reserved ticket slot."""
    registry = get_shared_registry()
    with registry["lock"]:
        # Expired reservations are removed before validating their links.
        for squad_key in list(registry["squads"]):
            clear_expired_reservations(registry, squad_key)
        invite = registry["invites"].get(token)
        if not invite:
            return False, "This invite link is invalid or expired.", None
        squad_id = invite["squad_id"]
        squad = registry["squads"].get(squad_id)
        if not squad:
            return False, "This squad could not be found.", None
        if invite["member_id"]:
            member = next((item for item in squad["members"] if item.get("id") == invite["member_id"]), None)
            if not member or member.get("invite_claimed"):
                return False, "This reserved spot has already been claimed.", None
            member.update({"name": member_name.strip(), "role": "guest", "artists": list(favorites), "invite_claimed": True})
            st.session_state.current_member_id = member["id"]
        else:
            code = ticket_code.strip().upper()
            if code not in squad["ticket_inventory"]:
                return False, "Enter one valid ticket code from TICKET-0000 through TICKET-0005.", None
            if code in registry["used_tickets"] or any(item.get("ticket_code") == code for item in squad["members"]):
                return False, "That ticket has already been used or reserved.", None
            if len(squad["members"]) >= 6:
                return False, "This squad is full. A squad can have up to 6 members.", None
            member_id = secrets.token_urlsafe(8)
            squad["members"].append({"id": member_id, "role": "guest", "name": member_name.strip(), "paid": True, "artists": list(favorites), "ticket_code": code, "ticket_price": None, "existing_ticket": True})
            registry["used_tickets"].add(code)
            st.session_state.current_member_id = member_id
        st.session_state.squad_id = squad_id
        st.session_state.is_squad_owner = False
        st.session_state.entry_view = "squad"
        st.session_state.squad_name = squad["name"]
        st.session_state.members = [dict(item, artists=list(item["artists"])) for item in squad["members"]]
        st.query_params.clear()
        return True, "", squad["name"]


def mark_member_paid(squad_id: str, member_id: str) -> bool:
    """Mark only the signed-in guest's own reserved ticket as paid."""
    registry = get_shared_registry()
    with registry["lock"]:
        squad = registry["squads"].get(squad_id)
        if not squad:
            return False
        member = next((item for item in squad["members"] if item.get("id") == member_id), None)
        if not member or member.get("paid"):
            return False
        member["paid"] = True
        member["paid_at"] = time.time()
        if member.get("ticket_code"):
            registry["used_tickets"].add(member["ticket_code"])
        return True

RO_TEXT = {
    "Squad sections": "Secțiuni squad", "Squad Meter": "Panoul squad", "Vibe Card": "Card de vibe",
    "Mystery Drops": "Surprize misterioase", "Memory Capsule": "Capsula amintirilor",
    "Login": "Autentificare", "Language": "Limba", "See my squad": "Vezi squad-ul meu",
    "Your Beach, Please! 2027 squad starts here": "Squad-ul tău Beach, Please! 2027 începe aici",
    "BEACH, PLEASE! 2027": "BEACH, PLEASE! 2027", "Active Squad": "Squad activ",
    "Confirmed Roster": "Membri confirmați", "Paid": "Plătite", "pending": "în așteptare",
    "Perks &amp; Drops": "Beneficii și surprize", "Tiers Unlocked": "Niveluri Deblocate",
    "Squad Mission & Ticket Timer": "Misiunea squad-ului și timpul rezervării",
    "Invite friends via one link. A reserved ticket stays on hold for 72 hours.": "Invită-ți prietenii printr-un singur link. Un bilet rezervat este păstrat timp de 72 de ore.",
    "Your Squad Name": "Numele squad-ului", "Type your squad name and press Enter...": "Scrie numele squad-ului și apasă Enter...",
    "Squad name is empty — type a name and press Enter": "Numele squad-ului este gol — scrie un nume și apasă Enter",
    "Squad renamed to": "Numele squad-ului a fost schimbat în", "Active:": "Activ:", "Press Enter to rename": "Apasă Enter pentru a redenumi",
    "Live Demo Controls": "Controale demo", "+ Friend Reserves Spot": "+ Rezervă un loc pentru un prieten",
    "↺ Reset": "↺ Reset",
    "Squad Roster": "Lista squad-ului", "members": "membri", "PAID": "PLĂTITE",
    "RESERVED": "REZERVAT", "Pay": "Plătește", "SQUAD METER:": "PROGRES SQUAD:",
    "↻ Refresh squad": "↻ Reîmprospătează squad-ul",
    "SQUAD METER": "PROGRES SQUAD", "Reserved ticket price:": "Prețul biletului rezervat:",
    "Ticket price:": "Prețul biletului:", "Add a friend to reserve a ticket for 72 hours.": "Adaugă un prieten pentru a-i rezerva un bilet timp de 72 de ore.",
    "Maximum squad tier reached! Every perk is active.": "Ai atins nivelul maxim al squad-ului! Toate beneficiile sunt active.",
    "Add ": "Adaugă ", " more confirmed friend": " prieten(i) confirmat(ți) în plus",
    " to unlock all squad rewards.": " pentru a debloca toate recompensele squad-ului.",
    "RESERVED TICKET:": "BILET REZERVAT:", "LEFT": "RĂMASE", "SAVE ": "ECONOMISEȘTI ", " / TICKET": " / BILET",
    "Squad Milestone Perks": "Beneficiile squad-ului", "Claim each reward as soon as your squad unlocks it.": "Revendică fiecare recompensă imediat ce squad-ul o deblochează.",
    "Tier 1 · 2 Friends": "Nivelul 1 · 2 prieteni", "Tier 2 · 4 Friends": "Nivelul 2 · 4 prieteni", "Tier 3 · 6 Friends": "Nivelul 3 · 6 prieteni",
    "Early Bird price locked for the entire squad": "Preț Early Bird blocat pentru întregul squad",
    "FREE FAST-LANE entry at festival gates": "Acces rapid GRATUIT la intrarea festivalului",
    "50 RON WRISTBAND CREDIT each + Secret Bar Access": "Credit de 50 RON pe brățară pentru fiecare + acces la barul secret",
    "CLAIMED": "REVENDICATĂ", "CLAIM": "REVENDICĂ", "NEED ": "MAI AI NEVOIE DE ", " MORE": " ÎN PLUS",
    "REWARD CLAIMED": "RECOMPENSĂ REVENDICATĂ",
    "Reward claimed: ": "Recompensă revendicată: ", "Unlocked Tiers (": "Niveluri Deblocate (",
    "No tiers unlocked yet — confirm at least 2 paid friends to unlock Tier 1.": "Niciun nivel deblocat — confirmă cel puțin 2 prieteni plătitori pentru a debloca nivelul 1.",
    "Squad Vibe Card (Shareable Story)": "Cardul de vibe al squad-ului (story de distribuit)",
    "Auto-generated 9:16 festival pass featuring your squad's top artists.": "Un pass de festival 9:16 creat automat pe baza artiștilor preferați ai squad-ului tău.",
    "MOSHPIT COMPATIBILITY": "COMPATIBILITATE MOSHPIT", "YOUR SHARED HEADLINER": "ARTISTUL PREFERAT AL SQUAD-ULUI",
    "LINEUP OVERLAP": "ARTIȘTI ÎN COMUN", "Squad Taste Breakdown": "Preferințele squad-ului",
    "VIRAL LOOP": "DISTRIBUIRE VIRALĂ", "Why It Converts Friends": "De ce își invită prietenii",
    "Tap <b>Generate Unique Invite Link</b> to put your join link on the card.<br>": "Apasă <b>Generate Unique Invite Link</b> ca să pui linkul de alăturare pe card.<br>",
    "<b>Copy link</b> copies it. <b>Instagram</b>, <b>WhatsApp</b> and <b>Facebook</b> share the card with your link.": "<b>Copy link</b> îl copiază. <b>Instagram</b>, <b>WhatsApp</b> și <b>Facebook</b> distribuie cardul cu linkul tău.",
    "attaches a direct sticker link into your squad's Split &amp; Lock checkout.": "adaugă un link direct către pagina de plată Split &amp; Lock a squad-ului.",
    "Generate Unique Invite Link": "Generează un link unic de invitație", " members": " membri",
    "In-Festival Mystery Drops & Secret Quests": "Surprize misterioase și misiuni secrete la festival",
    "Squad Status:": "Status squad:", "CONFIRMED MEMBERS": "MEMBRI CONFIRMAȚI",
    "Larger squads unlock hidden zones and flash drops across festival grounds.": "Squad-urile mai mari deblochează zone ascunse și surprize rapide în festival.",
    "HYDRATION · 22:00–00:00": "HIDRATARE · 22:00–00:00", "⚡ SECRET HYDRATION POINT": "⚡ PUNCT SECRET DE HIDRATARE",
    "Next to Secondary Stage. Free chilled water + instant powerbank swap for the whole squad.": "Lângă scena secundară. Apă rece gratuită și schimb instant de baterii externe pentru tot squad-ul.",
    "FLASH DROP · 23:30 (15 MIN)": "SURPRIZĂ RAPIDĂ · 23:30 (15 MIN)", "🍹 POP-UP BAR 1+1": "🍹 BAR POP-UP 1+1",
    "Secret QR code pushed via push notification. 15 minutes to reach East Bar for 1+1 on any drink.": "Cod QR secret trimis prin notificare. Ai 15 minute să ajungi la barul estic pentru oferta 1+1 la orice băutură.",
    "VIP ACCESS · SURPRISE SET": "ACCES VIP · SHOW SURPRIZĂ", "🎤 SECRET SET ACCESS": "🎤 ACCES LA SHOW-UL SECRET",
    "Backstage / elevated deck access for a surprise headliner announced 20 minutes before doors.": "Acces în culise sau pe platforma înălțată pentru un headliner-surpriză, anunțat cu 20 de minute înainte.",
    "UNLOCKED (": "DEBLOCAT (", " MEMBERS)": " MEMBRI)", "REQUIRES ": "NECESITĂ ",
    "● PASS READY TO CLAIM": "● PASS DISPONIBIL PENTRU REVENDICARE", " MORE MEMBER(S) NEEDED": " MEMBRU(I) ÎN PLUS NECESAR(I)",
    "Reveal QR Pass": "Arată pass-ul QR", "ACTIVE QUEST PASS": "PASS DE MISIUNE ACTIV",
    "Show this code to festival staff at the drop point:": "Arată acest cod personalului festivalului la punctul indicat:",
    "Squad Memory Capsule (Next-Year Retention)": "Capsula de amintiri a squad-ului (pentru anul viitor)",
    "Photos and clips captured by your squad stay sealed in a shared vault until Monday morning — driving instant 2027 re-locks.": "Fotografiile și clipurile squad-ului rămân într-un seif comun până luni dimineață — apoi vă puteți rezerva biletele pentru 2027.",
    "Drop festival memories into your squad capsule": "Adaugă amintiri din festival în capsula squad-ului",
    "Simulate Monday Morning: Unlock Capsule": "Simulează luni dimineață: deschide capsula", "Re-Seal": "Sigilează din nou",
    "VAULT TELEMETRY": "DATELE SEIFULUI", "Uploaded clips/photos": "Clipuri/fotografii încărcate", "file(s)": "fișier(e)",
    "Contributors": "Contribuitori", "squad members": "membri ai squad-ului", "CAPSULE UNLOCKED · MONDAY 10:00": "CAPSULĂ DEBLOCATĂ · LUNI 10:00",
    "AFTERMOVIE READY": "AFTERMOVIE-UL ESTE GATA", "MAINSTAGE": "SCENA PRINCIPALĂ", "GROUP ORDERS": "COMENZI DE GRUP", "TOP SET": "CEL MAI BUN SHOW",
    "🔥 2027 EARLY RE-LOCK WINDOW OPEN": "🔥 REZERVĂRILE EARLY BIRD 2027 SUNT DESCHISE",
    "Re-register your squad in the next ": "Reînscrie squad-ul în următoarele ", " to lock the lowest ticket tier of the year (": " pentru a obține cel mai mic preț la bilete (",
    "Unlocked Squad Memories:": "Amintirile deblocate ale squad-ului:", "TIME-LOCKED VAULT": "SEIF CU ACCES TEMPORIZAT",
    "Sealed Until Monday Morning": "Sigilat până luni dimineață", "All photos &amp; videos stay hidden while the festival is live so everyone stays in the moment.": "Fotografiile și videoclipurile rămân ascunse cât timp festivalul este în desfășurare, ca să vă bucurați de moment.",
    "Click ": "Apasă ", " on the left to preview the aftermovie &amp; 2027 re-lock hook.": " din stânga pentru a vedea aftermovie-ul și oferta de rezervare pentru 2027.",
    "Financial Impact & Virality (Organizer Dashboard)": "Impact financiar și viralitate (panoul organizatorului)",
    "Model how Split & Lock + wristband credits convert referral virality into high-margin ticket & bar revenue.": "Simulează cum Split & Lock și creditele de brățară transformă invitațiile în venituri din bilete și bar.",
    "Average Ticket Price (RON)": "Prețul mediu al biletului (RON)", "Avg Bar/Food Spend per Attendee (RON)": "Cheltuiala medie la bar/mâncare per participant (RON)",
    "Wristband Bonus Credit at 6 Friends (RON)": "Credit bonus pe brățară la 6 prieteni (RON)",
    "Viral Coefficient (K-Factor)": "Coeficient viral (factor K)", "+42% organic squad growth": "+42% creștere organică a squad-ului",
    "Real Cost of Wristband Bonus": "Costul real al bonusului de brățară", "Perceived value: ": "Valoare percepută: ", " (30% COGS)": " (30% costuri)",
    "New Revenue / Referred Friend": "Venit nou / prieten invitat", " ticket + ": " bilet + ", " bar spend": " cheltuieli la bar",
    "Squad Campaign ROI": "Rentabilitatea campaniei squad-ului", "Net return vs. Paid Meta/TikTok Ads": "Randament net față de reclamele plătite Meta/TikTok",
    "UNIT ECONOMICS PER REFERRED ATTENDEE": "ECONOMIE PER PARTICIPANT INVITAT", "Net Gain:": "Câștig net:", " per friend": " per prieten",
    "70% Margin on Wristband Credit · Zero Ad Spend CAC": "Marjă de 70% la creditul de brățară · cost zero pentru achiziția clienților",
    "Revenue Mix (Ticket ": "Venituri (bilet ", "% + Bar ": "% + bar ", "Actual COGS Cost of Wristband Perk": "Costul real al beneficiului de brățară",
    " of gross revenue)": " din venitul brut)", "Need to know": "Informații utile", "Discover": "Descoperă", "My ticket": "Biletul meu",
    "Your Beach, Please! 2027 squad starts here": "Squad-ul tău Beach, Please! 2027 începe aici",
    "Squad Access Portal": "Portalul squad-ului", "SQUAD LOGIN": "AUTENTIFICARE SQUAD",
    "How do you want to get started?": "Cum vrei să începi?",
    "Join your friends with a ticket code, or jump straight into your squad dashboard.": "Alătură-te prietenilor cu un cod de bilet sau intră direct în panoul squad-ului.",
    "Join a squad": "Alătură-te unui squad", "STEP 1 · TICKET CHECK": "PASUL 1 · VERIFICAREA BILETULUI",
    "Enter your ticket": "Introdu biletul", "Demo ticket code:": "Cod demo pentru bilet:", "Ticket code": "Codul biletului",
    "Verify ticket": "Verifică biletul", "Ticket not recognized. For this demo, enter TICKET-0000.": "Biletul nu a fost recunoscut. Pentru acest demo, introdu TICKET-0000.",
    "Back": "Înapoi", "STEP 2 · VIBE PROFILE": "PASUL 2 · PROFILUL TĂU MUZICAL",
    "Pick your favorite artists": "Alege artiștii preferați", "Choose up to 5 artists to build your squad compatibility score.": "Alege până la 5 artiști pentru a calcula compatibilitatea squad-ului.",
    "Your name": "Numele tău", "Choose up to 5 artists": "Alege până la 5 artiști", "Join the squad": "Intră în squad",
    "This squad is full. A squad can have up to 6 members.": "Acest squad este plin. Poate avea cel mult 6 membri.",
    "Add your name to join the squad.": "Introdu numele tău pentru a intra în squad.", "Choose at least one favorite artist.": "Alege cel puțin un artist preferat.",
    "Back to ticket": "Înapoi la bilet", "Your squad starts here": "Squad-ul tău începe aici",
    "PASS #2027": "BILET #2027", "SQUAD WRAPPED": "RECAPITULAREA SQUAD-ULUI", "DNA:": "VIBE:",
    "RAGE & COASTAL TRAP": "FURIE ȘI TRAP DE LITORAL", " member": " membru",
    "SQUAD ROSTER": "LISTA SQUAD-ULUI", "UNLOCKED": "DEBLOCAT", "LOCKED": "BLOCAT",
    "YOUR SQUAD": "SQUAD-UL TĂU", "SHARED HEADLINER": "ARTISTUL PREFERAT AL SQUAD-ULUI",
    "PASS READY TO CLAIM": "PASS DISPONIBIL PENTRU REVENDICARE", "TICKET CHECK": "VERIFICAREA BILETULUI",
    "SAVINGS": "ECONOMII", "48 hours": "48 de ore", "No tiers unlocked yet": "Niciun nivel deblocat încă",
    "Secret Bar Access": "Acces la barul secret", "Your squad's taste": "Preferințele squad-ului tău",
    "Favorites": "Preferințe", "Unlock the next tier": "Deblochează nivelul următor", "Tier Rewards": "Recompense pe niveluri",
    "Your ticket": "Biletul tău", "Choose your artists": "Alege artiștii", "Continue": "Continuă",
    "BACK": "ÎNAPOI", "NEXT": "URMĂTORUL", "CONFIRM": "CONFIRMĂ", "CLOSE": "ÎNCHIDE",
    "Your Beach, Please! 2027 squad starts here": "Squad-ul tău Beach, Please! 2027 începe aici",
    "RESERVED TICKET:": "BILET REZERVAT:", "LOCKED · NEED ": "BLOCAT · MAI AI NEVOIE DE ",
    "Unlocked Tiers": "Niveluri Deblocate", "SQUAD METER: ": "PROGRES SQUAD: ",
    "MOSHPIT COMPATIBILITY": "COMPATIBILITATE MOSHPIT", "YOUR SHARED HEADLINER": "ARTISTUL PREFERAT AL SQUAD-ULUI",
    "Squad Taste Breakdown": "Preferințele squad-ului", "LINEUP OVERLAP": "ARTIȘTI ÎN COMUN",
    "VIRAL LOOP": "DISTRIBUIRE VIRALĂ", "Why It Converts Friends": "De ce își invită prietenii",
    "SQUAD WRAPPED": "RECAPITULAREA SQUAD-ULUI", "DNA:": "VIBE:",
    "Squad Status:": "Status squad:", "CONFIRMED MEMBERS": "MEMBRI CONFIRMAȚI",
    "Drop festival memories into your squad capsule": "Adaugă amintiri din festival în capsula squad-ului",
    "Uploaded clips/photos": "Clipuri/fotografii încărcate", "Contributors": "Contribuitori",
    "photos/videos": "fotografii/videoclipuri", "files": "fișiere", "hours": "ore",
    "NET GAIN:": "CÂȘTIG NET:", "per friend": "per prieten", "Revenue Mix": "Venituri",
    "Ticket": "Bilet", "Bar": "Bar", "Actual COGS Cost of Wristband Perk": "Costul real al beneficiului de brățară",
    "Add <b>": "Adaugă <b>", " more confirmed friend": " prieten(i) confirmat(ți) în plus",
    " hrs": " ore", " drinks": " băuturi", "Simulate Monday Morning": "Simulează luni dimineață",
    "Spotify/Apple Music": "Spotify/Apple Music", "split-lock pricing": "prețuri Split-Lock",
    "your squad dashboard": "panoul squad-ului tău", "Ticket Rate": "Prețul biletului",
    "Log out": "Deconectare", "Owner Login": "Autentificare proprietar", "Owner access code": "Codul de acces al proprietarului",
    "Log in": "Autentifică-te", "Owner code not recognized. For this demo, enter OWNER-0000.": "Cod de proprietar invalid. Pentru acest demo, introdu OWNER-0000.",
    "Owner login successful. Your squad is ready.": "Autentificare reușită. Squad-ul tău este pregătit.",
    "Join your friends with a ticket code or an invite link.": "Alătură-te prietenilor cu un cod de bilet sau printr-un link de invitație.",
    "Join ": "Intră în ", "This link is for a reserved ticket.": "Acest link este pentru un bilet rezervat.",
    "Enter a valid ticket code to join this squad.": "Introdu un cod de bilet valid pentru a intra în acest squad.",
    "Owner Ticket Bar": "Zona de bilete a proprietarului", "Paste six valid ticket codes, one per line. Demo codes: TICKET-0000 through TICKET-0005.": "Lipește șase coduri valide, câte unul pe rând. Coduri demo: TICKET-0000 până la TICKET-0005.",
    "Ticket codes": "Coduri de bilet", "Save ticket codes": "Salvează codurile", "All six ticket codes are valid and ready to reserve.": "Toate cele șase coduri sunt valide și gata de rezervare.",
    "Enter each valid code once: TICKET-0000 through TICKET-0005.": "Introdu fiecare cod valid o singură dată: TICKET-0000 până la TICKET-0005.",
    "Owner Controls": "Controalele proprietarului", "+ Reserve Ticket & Create Link": "+ Rezervă bilet și creează link",
    "Open join link ↗": "Deschide linkul de înscriere ↗", "Open squad join page": "Deschide pagina de înscriere în squad",
    "Use a valid demo ticket: TICKET-0000 through TICKET-0005.": "Folosește un bilet demo valid: TICKET-0000 până la TICKET-0005.",
    "Ticket not recognized. Use one of TICKET-0000 through TICKET-0005.": "Biletul nu a fost recunoscut. Folosește unul dintre codurile TICKET-0000 până la TICKET-0005.",
    "Valid demo codes: ": "Coduri demo valide: ", " through ": " până la ",
    "That ticket has already been used or reserved.": "Acest bilet a fost deja folosit sau rezervat.",
    "This invite link is invalid or expired.": "Acest link de invitație nu este valid sau a expirat.",
    "This reserved spot has already been claimed.": "Acest loc rezervat a fost deja revendicat.",
}


def translate_text(value):
    """Translate visible English copy to Romanian when Romanian is selected."""
    if not isinstance(value, str) or st.session_state.get("language", "EN") != "RO":
        return value
    value = re.sub(
        r"Add <b>(\d+) more confirmed friends?</b> to unlock all squad rewards\.",
        lambda match: f"Adaugă <b>{match.group(1)} {'prieten confirmat' if match.group(1) == '1' else 'prieteni confirmați'} în plus</b> pentru a debloca toate recompensele squad-ului.",
        value,
    )
    for english, romanian in sorted(RO_TEXT.items(), key=lambda item: len(item[0]), reverse=True):
        value = value.replace(english, romanian)
    return value


def install_localization_wrappers() -> None:
    """Translate Streamlit-rendered text while preserving internal widget values."""
    originals = getattr(st, "_sqad_original_methods", {})
    content_methods = {"markdown", "html", "caption", "write", "text", "title", "header", "subheader", "success", "error", "warning", "info"}
    label_methods = {"button", "form_submit_button", "text_input", "text_area", "number_input", "selectbox", "multiselect", "radio", "checkbox", "slider", "file_uploader", "expander"}
    for method_name in content_methods | label_methods:
        original = originals.get(method_name)
        if original is None:
            original = getattr(st, method_name, None)
            if original is not None:
                originals[method_name] = original
        if original is None:
            continue

        def localized(*args, _original=original, _name=method_name, **kwargs):
            args = list(args)
            if _name in content_methods:
                args = [translate_text(arg) if isinstance(arg, str) else arg for arg in args]
            elif args and isinstance(args[0], str):
                args[0] = translate_text(args[0])
            elif isinstance(kwargs.get("label"), str):
                kwargs["label"] = translate_text(kwargs["label"])
            if _name == "text_input" and isinstance(kwargs.get("placeholder"), str):
                kwargs["placeholder"] = translate_text(kwargs["placeholder"])
            if _name == "radio" and st.session_state.get("language", "EN") == "RO":
                old_format = kwargs.get("format_func", str)
                kwargs["format_func"] = lambda choice: translate_text(old_format(choice))
            return _original(*args, **kwargs)

        setattr(st, method_name, localized)
    st._sqad_original_methods = originals


def init_state() -> None:
    """Initialize session state defaults for the SQ▲D! demo."""
    if "squad_name" not in st.session_state:
        st.session_state.squad_name = "COSTINESTI BOYZ"
    if "last_squad_name" not in st.session_state:
        st.session_state.last_squad_name = st.session_state.squad_name
    if "squad_just_renamed" not in st.session_state:
        st.session_state.squad_just_renamed = False
    if "members" not in st.session_state:
        st.session_state.members = [dict(m, artists=list(m["artists"])) for m in DEFAULT_MEMBERS]
    if "capsule_unlocked" not in st.session_state:
        st.session_state.capsule_unlocked = False
    if "invite_link" not in st.session_state:
        st.session_state.invite_link = ""
    if "vibe_invite_token" not in st.session_state:
        st.session_state.vibe_invite_token = ""
    if "revealed_drop" not in st.session_state:
        st.session_state.revealed_drop = None
    if "open_tiers" not in st.session_state:
        st.session_state.open_tiers = set()
    if "claimed_tiers" not in st.session_state:
        st.session_state.claimed_tiers = set()
    if "pending_tier_reward" not in st.session_state:
        st.session_state.pending_tier_reward = None
    if "entry_view" not in st.session_state:
        st.session_state.entry_view = "welcome"
    if "ticket_verified" not in st.session_state:
        st.session_state.ticket_verified = False
    if "active_section" not in st.session_state:
        st.session_state.active_section = "Squad Meter"
    if "language" not in st.session_state:
        st.session_state.language = "EN"
    if "squad_id" not in st.session_state:
        st.session_state.squad_id = "default"
    if "is_squad_owner" not in st.session_state:
        st.session_state.is_squad_owner = False
        if st.session_state.entry_view == "squad":
            st.session_state.entry_view = "welcome"
    if "pending_ticket_code" not in st.session_state:
        st.session_state.pending_ticket_code = ""
    if "join_invite_token" not in st.session_state:
        st.session_state.join_invite_token = ""
    if "current_member_id" not in st.session_state:
        st.session_state.current_member_id = None


def on_squad_name_change() -> None:
    """Normalize the squad name on Enter/commit and flag recent renames."""
    cleaned = st.session_state.squad_name.strip()
    st.session_state.squad_name = cleaned
    if cleaned and cleaned != st.session_state.get("last_squad_name", ""):
        st.session_state.squad_just_renamed = True
        st.session_state.last_squad_name = cleaned
    else:
        st.session_state.squad_just_renamed = False
        if not cleaned:
            st.session_state.last_squad_name = ""
    sync_to_shared()


def show_tier_reward_dialog(title: str, reward: str) -> None:
    """Render the claimed reward in a fixed overlay with a Streamlit close control."""
    st.button("×", key="reward_popup_close", on_click=close_tier_reward_dialog)
    st.markdown(
        f"""
<div class="reward-overlay">
  <div class="reward-popup">
    <div class="reward-popup-mark">🎉</div>
    <div class="reward-popup-copy">
      <div class="reward-popup-eyebrow">REWARD CLAIMED</div>
      <h2>{html.escape(title)}</h2>
      <p>{html.escape(reward)}</p>
    </div>
    <div class="reward-popup-status"><span>✓</span> CLAIMED</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )


def close_tier_reward_dialog() -> None:
    """Dismiss the active reward overlay."""
    st.session_state.pending_tier_reward = None


def on_tier_lock_click(req: int) -> None:
    """Permanently reveal an unlocked tier's reward text (one-way, never re-locks)."""
    st.session_state.open_tiers.add(req)
    st.session_state.setdefault("tier_unlock_anim", set()).add(req)


def on_tier_button_click(req: int, title: str, reward: str, unlocked: bool) -> None:
    """Claim an available tier or toggle details for a locked tier."""
    if unlocked:
        st.session_state.claimed_tiers.add(req)
        st.session_state.pending_tier_reward = (req, title, reward)
        st.rerun(scope="app")
    elif req in st.session_state.open_tiers:
        st.session_state.open_tiers.discard(req)
    else:
        st.session_state.open_tiers.add(req)


def inject_custom_css() -> None:
    """Inject global dark festival theme, typography, and component styles."""
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700;800&family=Permanent+Marker&family=Space+Grotesk:wght@600;700;800&family=Syne:wght@700;800&family=Outfit:wght@500;600;700&display=swap');

:root {{
    --accent-color: {ACCENT_COLOR};
    --neon-yellow: {NEON_YELLOW};
    --bg-void: {PURE_BLACK};
    --surface-1: {SURFACE_1};
    --surface-2: {SURFACE_2};
    --border-subtle: {BORDER_SUBTLE};
    --text-muted: {TEXT_MUTED};
}}

html,
body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {{
    /* The JS wheel smoother drives scrolling; native smooth would fight it. */
    scroll-behavior: auto;
    -webkit-overflow-scrolling: touch;
    overscroll-behavior-y: none;
    scrollbar-width: thin;
    scrollbar-color: rgba(240, 0, 212, 0.45) transparent;
}}

::-webkit-scrollbar {{ width: 10px; height: 10px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{
    background: rgba(255, 255, 255, 0.16);
    border-radius: 999px;
    border: 2px solid transparent;
    background-clip: content-box;
}}
::-webkit-scrollbar-thumb:hover {{
    background: rgba(240, 0, 212, 0.55);
    background-clip: content-box;
    border: 2px solid transparent;
}}

::selection {{ background: rgba(240, 0, 212, 0.45); color: #fff; }}

/* App Shell & Atmosphere */
.stApp {{
    background:
        radial-gradient(ellipse at 10% 12%, rgba(240, 0, 212, 0.24), transparent 36%),
        radial-gradient(ellipse at 88% 18%, rgba(57, 255, 20, 0.16), transparent 33%),
        radial-gradient(ellipse at 84% 88%, rgba(250, 213, 47, 0.22), transparent 36%),
        radial-gradient(ellipse at 35% 58%, rgba(57, 255, 20, 0.06), transparent 42%),
        linear-gradient(160deg, #090610 0%, #070C0A 48%, #100B13 100%);
    background-attachment: fixed;
    color: #F8FAFC;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}}

#MainMenu, footer, header[data-testid="stHeader"] {{
    visibility: hidden;
    height: 0;
}}

.block-container {{
    padding-top: 0.9rem !important;
    padding-bottom: 3rem !important;
    max-width: 1280px !important;
}}

h1, h2, h3, h4 {{
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.02em;
    color: #F8FAFC !important;
}}

/* Beach, Please! Inspired Floating Pill Top Bar */
.st-key-bp_topbar {{
    position: sticky;
    top: 12px;
    z-index: 60;
    max-width: 1200px;
    min-height: 56px;
    margin: 0 auto 18px auto;
    padding: 8px 12px 8px 20px;
    border-radius: 999px;
    background: linear-gradient(120deg, rgba(240, 0, 212, 0.13), rgba(255, 255, 255, 0.075) 42%, rgba(250, 213, 47, 0.09)), rgba(11, 12, 22, 0.58);
    border: 1px solid rgba(255, 255, 255, 0.16);
    backdrop-filter: blur(28px) saturate(185%);
    -webkit-backdrop-filter: blur(28px) saturate(185%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.24), inset 0 0 0 1px rgba(255, 255, 255, 0.035), 0 16px 42px -14px rgba(0, 0, 0, 0.72), 0 0 32px rgba(240, 0, 212, 0.08);
    transition: background-color 0.3s ease;
}}

.st-key-bp_topbar [data-testid="stHorizontalBlock"] {{
    align-items: center !important;
    gap: 0.5rem !important;
}}

.st-key-bp_topbar [data-testid="stElementContainer"],
.st-key-bp_topbar [data-testid="stMarkdownContainer"],
.st-key-bp_topbar [data-testid="stMarkdownContainer"] p {{
    margin: 0 !important;
}}

.bp-brand {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    white-space: nowrap;
    transform: none;
}}

.st-key-bp_topbar [data-testid="stColumn"]:first-child [data-testid="stVerticalBlock"] {{
    align-items: center !important;
}}

.st-key-bp_topbar [data-testid="stColumn"]:first-child [data-testid="stElementContainer"] {{
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
}}

.bp-brand-mark {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.48rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.04em;
    color: #FFFFFF;
    margin: 0;
}}

.sqd-logo {{
    display: inline-flex;
    align-items: center;
    white-space: nowrap;
    font-weight: 900;
    font-style: italic;
    letter-spacing: -0.04em;
    -webkit-font-smoothing: antialiased;
    text-rendering: geometricPrecision;
}}
.sqd-logo .bl {{
    position: relative;
    z-index: 2;
    color: #FFFFFF;
    font-weight: 900;
    font-style: italic;
    -webkit-text-stroke: 0.055em #000000;
    paint-order: stroke fill;
}}
.sqd-logo .bl-sq {{ margin-right: -0.22em; }}
.sqd-logo .bl-d {{ margin-left: -0.22em; }}
.sqd-logo .brand-delta {{
    position: relative;
    z-index: 1;
    display: inline-block;
    flex: none;
    height: 1.55em;
    width: 1.75em;
    background: #FACC15;
    clip-path: polygon(50% 0, 100% 100%, 0 100%);
    filter: drop-shadow(0 0 0.2em rgba(250, 204, 21, 0.5));
    font-size: 0;
    text-shadow: none;
}}

.bp-brand-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.10em;
    color: rgba(255, 255, 255, 0.60);
    text-transform: uppercase;
    border-left: 1px solid rgba(255, 255, 255, 0.14);
    padding-left: 10px;
}}

.bp-topbar-pill {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 34px;
    padding: 0 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.12);
    font-family: 'Inter', sans-serif;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: rgba(255, 255, 255, 0.78);
    white-space: nowrap;
}}

.st-key-bp_topbar [data-testid="stColumn"]:nth-child(2) [data-testid="stVerticalBlock"] {{
    width: 100% !important;
    align-items: center !important;
}}

.st-key-bp_topbar [data-testid="stColumn"]:nth-child(2) [data-testid="stElementContainer"],
.st-key-bp_topbar [data-testid="stRadio"] {{
    width: 100% !important;
    display: flex !important;
    flex-direction: row !important;
    justify-content: center !important;
    align-items: center !important;
}}

.st-key-bp_topbar [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"] {{
    width: 100% !important;
    align-items: flex-end !important;
}}

.st-key-bp_topbar [data-testid="stColumn"]:last-child [data-testid="stElementContainer"],
.st-key-bp_topbar [data-testid="stColumn"]:last-child .stButton {{
    display: flex !important;
    flex-direction: row !important;
    justify-content: flex-end !important;
    align-items: center !important;
    width: 100% !important;
}}

.st-key-bp_topbar div.stButton > button {{
    width: auto !important;
    height: 34px !important;
    min-height: 34px !important;
    border-radius: 999px !important;
    padding: 0 16px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 12px !important;
    font-weight: 800 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    background: linear-gradient(145deg, rgba(255,255,255,0.28), rgba(255,255,255,0.035) 48%), rgba(240,0,212,0.68) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255,255,255,0.28) !important;
    backdrop-filter: blur(14px) saturate(170%);
    -webkit-backdrop-filter: blur(14px) saturate(170%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.40), 0 8px 22px -10px rgba(240,0,212,0.72) !important;
}}

.st-key-bp_topbar div.stButton > button:hover {{
    background: linear-gradient(145deg, rgba(255,255,255,0.34), rgba(255,255,255,0.04) 48%), rgba(240,0,212,0.84) !important;
    color: #FFFFFF !important;
    border-color: rgba(255,255,255,0.42) !important;
    transform: none !important;
    box-shadow: inset 0 1px rgba(255, 255, 255, 0.5), 0 10px 24px -10px rgba(250, 213, 47, 0.65) !important;
}}

.hero-shell {{
    background: transparent;
    border: 0;
    border-radius: 0;
    padding: 10px 8px 4px;
    box-shadow: none;
    margin: 12px auto 16px;
    text-align: center;
}}

.brand-wordmark {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.35rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.04em;
    color: #FFFFFF;
    margin: 0;
}}

.brand-sub {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    letter-spacing: 0.14em;
    color: {TEXT_MUTED};
    text-transform: uppercase;
    margin-top: 8px;
}}

.live-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(240, 0, 212, 0.12);
    border: 1px solid rgba(240, 0, 212, 0.45);
    color: {ACCENT_COLOR};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}}

.live-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: {ACCENT_COLOR};
    box-shadow: 0 0 8px {ACCENT_COLOR};
    display: inline-block;
}}

/* Top Context Strip */
.kpi-strip {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    width: 78%;
    max-width: 900px;
    margin: 10px auto 18px auto;
    gap: 12px;
}}

.kpi-mini {{
    background: linear-gradient(135deg, rgba(255,255,255,0.10), rgba(255,255,255,0.025)), rgba(12, 15, 24, 0.56);
    border: 1px solid rgba(255, 255, 255, 0.13);
    border-radius: 16px;
    padding: 10px 14px;
    backdrop-filter: blur(18px) saturate(170%);
    -webkit-backdrop-filter: blur(18px) saturate(170%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.15), 0 10px 24px rgba(0,0,0,0.20);
}}

.kpi-mini:nth-child(3) {{
    background: linear-gradient(135deg, rgba(250,213,47,0.19), rgba(255,255,255,0.04)), rgba(14,15,20,0.48);
    border-color: rgba(250, 213, 47, 0.42);
}}

.kpi-mini:nth-child(3) .kpi-mini-label {{
    color: #D8C27E;
}}

.kpi-mini:nth-child(1) {{
    background: linear-gradient(135deg, rgba(168,85,247,0.19), rgba(255,255,255,0.04)), rgba(14,15,20,0.48);
    border-color: rgba(168, 85, 247, 0.42);
}}

.kpi-mini:nth-child(1) .kpi-mini-label {{
    color: #C9A7F0;
}}

.st-key-bp_topbar div[role="radiogroup"] {{
    width: 100% !important;
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    gap: 4px !important;
    min-height: 36px !important;
    padding: 0 !important;
    background: transparent !important;
    border: 0 !important;
    flex-wrap: nowrap !important;
}}
.st-key-bp_topbar div[role="radiogroup"] label {{
    height: 36px !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    border: 0 !important;
    border-radius: 999px !important;
    padding: 0 13px !important;
    margin: 0 !important;
    background: transparent;
    font-family: 'Inter', sans-serif;
    font-size: 13px;
    font-weight: 700;
    letter-spacing: 0.01em;
    white-space: nowrap;
    color: rgba(255, 255, 255, 0.68);
    transition: color 0.18s ease, background-color 0.18s ease;
}}
.st-key-bp_topbar div[role="radiogroup"] label[data-testid="stRadioOption"] > div > div:first-child,
.st-key-bp_topbar div[role="radiogroup"] label > div:first-child:not(:has([data-testid="stMarkdownContainer"])) {{
    display: none !important;
}}
.st-key-bp_topbar div[role="radiogroup"] label[data-testid="stRadioOption"] > div {{
    gap: 0 !important;
}}
.st-key-bp_topbar div[role="radiogroup"] label p {{
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    color: inherit !important;
    margin: 0 !important;
}}
.st-key-bp_topbar div[role="radiogroup"] label:hover {{
    color: #FFFFFF;
    background: rgba(255, 255, 255, 0.07);
}}
.st-key-bp_topbar div[role="radiogroup"] label:has(input:checked),
.st-key-bp_topbar div[role="radiogroup"] label[data-selected="true"] {{
    color: {ACCENT_COLOR};
    background: rgba(240, 0, 212, 0.14);
    box-shadow: inset 0 0 0 1px rgba(240, 0, 212, 0.35);
}}

.kpi-mini-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.70rem;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: {TEXT_MUTED};
    margin-bottom: 4px;
}}

.kpi-mini-val {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #F8FAFC;
}}

/* Cards & Badges */
.squad-card {{
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.12), rgba(255, 255, 255, 0.035) 44%, rgba(240, 0, 212, 0.075)), rgba(12, 15, 25, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.15);
    border-radius: 22px;
    padding: 20px 22px;
    margin-bottom: 14px;
    backdrop-filter: blur(24px) saturate(175%);
    -webkit-backdrop-filter: blur(24px) saturate(175%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.20), inset 0 0 0 1px rgba(255, 255, 255, 0.025), 0 18px 42px rgba(0, 0, 0, 0.34);
    transition: border-color 0.25s ease, transform 0.25s ease, box-shadow 0.25s ease;
}}

.squad-card-neon {{
    border-color: rgba(255, 113, 231, 0.52);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.22), 0 0 42px rgba(240, 0, 212, 0.17), 0 18px 42px rgba(0, 0, 0, 0.38);
}}

.squad-card-gold {{
    border-color: rgba(250, 213, 47, 0.48);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.20), 0 0 40px rgba(250, 213, 47, 0.14), 0 18px 42px rgba(0, 0, 0, 0.38);
}}

.badge {{
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    padding: 4px 10px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 0.74rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}}

.green-badge {{
    background-color: {ACCENT_COLOR};
    color: #050608;
}}

.yellow-badge {{
    background-color: {NEON_YELLOW};
    color: #050608;
}}

.muted-badge {{
    background-color: #1E2530;
    color: {TEXT_MUTED};
    border: 1px solid #303949;
}}

/* Member Row */
.member-row {{
    background: linear-gradient(115deg, rgba(255, 255, 255, 0.09), rgba(255, 255, 255, 0.025) 60%), rgba(12, 15, 24, 0.56);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 13px 16px;
    margin-bottom: 10px;
    backdrop-filter: blur(18px) saturate(165%);
    -webkit-backdrop-filter: blur(18px) saturate(165%);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12), 0 10px 24px rgba(0, 0, 0, 0.20);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
}}

.member-avatar {{
    width: 38px;
    height: 38px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 800;
    font-size: 0.95rem;
    flex-shrink: 0;
}}

.artist-chip {{
    display: inline-block;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.09);
    color: #CBD5E1;
    border-radius: 999px;
    padding: 1px 8px;
    font-size: 0.64rem;
    margin-right: 4px;
    margin-top: 3px;
}}

.member-name-line {{
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
}}

.member-role-badge {{
    display: inline-flex;
    align-items: center;
    border-radius: 999px;
    padding: 2px 7px;
    font: 700 0.62rem 'JetBrains Mono', monospace;
    letter-spacing: 0.06em;
    background: rgba(255, 255, 255, 0.07);
}}

/* Custom 6-Slot Squad Meter */
.meter-slots {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
    margin: 14px 0 8px 0;
}}

.meter-slot {{
    height: 12px;
    border-radius: 999px;
    background: #1B222C;
    border: 1px solid #2A3444;
}}

.meter-slot-paid {{
    background: linear-gradient(90deg, {ACCENT_COLOR}, #F000D4);
    border-color: {ACCENT_COLOR};
    box-shadow: 0 0 12px rgba(240, 0, 212, 0.45);
}}

.meter-slot-reserved {{
    background: rgba(250, 213, 47, 0.35);
    border-color: {NEON_YELLOW};
}}

/* Vertical Tier Progression & Pressable Locks */
.tier-connector {{
    width: 3px;
    height: 16px;
    margin: 2px auto;
    border-radius: 999px;
    background: #232A36;
}}

.tier-connector-unlocked {{
    background: linear-gradient(180deg, {ACCENT_COLOR}, rgba(240, 0, 212, 0.45));
    box-shadow: 0 0 10px rgba(240, 0, 212, 0.45);
}}

.tier-detail-card {{
    background: linear-gradient(135deg, rgba(255,255,255,0.085), rgba(255,255,255,0.02)), rgba(13,16,25,0.58);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    padding: 12px 15px;
    margin: 6px 0 4px 0;
    backdrop-filter: blur(18px) saturate(165%);
    -webkit-backdrop-filter: blur(18px) saturate(165%);
}}

.tier-detail-card-unlocked {{
    border-color: rgba(240, 0, 212, 0.55);
    background: linear-gradient(90deg, rgba(240, 0, 212, 0.10), rgba(15, 19, 26, 0.96));
    box-shadow: 0 0 18px rgba(240, 0, 212, 0.08);
}}

.tier-summary-box {{
    background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02)), rgba(12,15,23,0.58);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px;
    padding: 12px 14px;
    margin-top: 12px;
    backdrop-filter: blur(18px) saturate(165%);
    -webkit-backdrop-filter: blur(18px) saturate(165%);
}}

.tier-chip-unlocked {{
    display: inline-block;
    background: rgba(240, 0, 212, 0.14);
    border: 1px solid rgba(240, 0, 212, 0.5);
    color: {ACCENT_COLOR};
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 999px;
    margin: 6px 6px 0 0;
}}

.roster-progress {{
    display: flex;
    align-items: center;
    gap: 10px;
}}

.roster-progress-ring {{
    width: 42px;
    height: 42px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    flex: 0 0 auto;
}}

.roster-progress-ring > span {{
    width: 32px;
    height: 32px;
    display: grid;
    place-items: center;
    border-radius: 50%;
    background: {SURFACE_1};
    color: #F8FAFC;
    font: 700 0.66rem 'JetBrains Mono', monospace;
}}

div[class*="st-key-tier_lock_"] button[kind="primary"] {{
    background: linear-gradient(145deg, rgba(255,255,255,0.28), rgba(255,255,255,0.035) 46%), linear-gradient(120deg, rgba(240,0,212,0.86), rgba(170,28,220,0.70)) !important;
    border: 1px solid rgba(255,255,255,0.30) !important;
    color: #FFFFFF !important;
    backdrop-filter: blur(14px) saturate(175%);
    -webkit-backdrop-filter: blur(14px) saturate(175%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.42), 0 10px 24px rgba(240,0,212,0.25) !important;
}}

/* Vibe Card format/color pickers: dark sleek, white selection, no Streamlit red */
[class*="st-key-vibe_card_format"] button,
[class*="st-key-vibe_card_format"] [role="radio"],
[class*="st-key-vibe_card_format"] label,
[class*="st-key-vibe_card_theme"] button,
[class*="st-key-vibe_card_theme"] [role="radio"],
[class*="st-key-vibe_card_theme"] label {{
    background: rgba(15, 18, 26, 0.72) !important;
    background-color: rgba(15, 18, 26, 0.72) !important;
    border-color: rgba(255, 255, 255, 0.14) !important;
    color: rgba(255, 255, 255, 0.68) !important;
    box-shadow: none !important;
    outline: none !important;
}}
[class*="st-key-vibe_card_format"] button:hover,
[class*="st-key-vibe_card_format"] [role="radio"]:hover,
[class*="st-key-vibe_card_format"] label:hover,
[class*="st-key-vibe_card_theme"] button:hover,
[class*="st-key-vibe_card_theme"] [role="radio"]:hover,
[class*="st-key-vibe_card_theme"] label:hover {{
    border-color: rgba(255, 255, 255, 0.45) !important;
    color: #FFFFFF !important;
}}
[class*="st-key-vibe_card_format"] button:focus,
[class*="st-key-vibe_card_format"] button:focus-visible,
[class*="st-key-vibe_card_format"] button:active,
[class*="st-key-vibe_card_format"] button[kind="segmented_controlActive"],
[class*="st-key-vibe_card_format"] button[kind="segmented_controlActive"]:hover,
[class*="st-key-vibe_card_format"] button[aria-pressed="true"],
[class*="st-key-vibe_card_format"] button[aria-checked="true"],
[class*="st-key-vibe_card_format"] [role="radio"][aria-checked="true"],
[class*="st-key-vibe_card_format"] [role="radio"]:active,
[class*="st-key-vibe_card_format"] [role="radio"]:focus,
[class*="st-key-vibe_card_format"] [role="radio"]:focus-visible,
[class*="st-key-vibe_card_theme"] button:focus,
[class*="st-key-vibe_card_theme"] button:focus-visible,
[class*="st-key-vibe_card_theme"] button:active,
[class*="st-key-vibe_card_theme"] button[kind="segmented_controlActive"],
[class*="st-key-vibe_card_theme"] button[kind="segmented_controlActive"]:hover,
[class*="st-key-vibe_card_theme"] button[aria-pressed="true"],
[class*="st-key-vibe_card_theme"] button[aria-checked="true"],
[class*="st-key-vibe_card_theme"] [role="radio"][aria-checked="true"],
[class*="st-key-vibe_card_theme"] [role="radio"]:active,
[class*="st-key-vibe_card_theme"] [role="radio"]:focus,
[class*="st-key-vibe_card_theme"] [role="radio"]:focus-visible {{
    border-color: #FFFFFF !important;
    color: #FFFFFF !important;
    background: rgba(255, 255, 255, 0.14) !important;
    background-color: rgba(255, 255, 255, 0.14) !important;
    box-shadow: none !important;
    outline: none !important;
}}
[class*="st-key-vibe_card_format"] button *,
[class*="st-key-vibe_card_format"] [role="radio"] *,
[class*="st-key-vibe_card_theme"] button *,
[class*="st-key-vibe_card_theme"] [role="radio"] * {{
    color: inherit !important;
}}

/* Wrapped Story Poster */
.wrapped-poster {{
    background:
        radial-gradient(circle at 80% 15%, rgba(250, 213, 47, 0.16), transparent 40%),
        radial-gradient(circle at 15% 85%, rgba(240, 0, 212, 0.22), transparent 48%),
        linear-gradient(155deg, #070A0E 0%, #190D18 52%, #070A0E 100%);
    border: 2px solid {ACCENT_COLOR};
    border-radius: 24px;
    padding: 28px 24px;
    text-align: center;
    box-shadow: 0 0 42px rgba(240, 0, 212, 0.20), 0 16px 40px rgba(0, 0, 0, 0.65);
    position: relative;
    overflow: hidden;
}}

.wrapped-score {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 4.1rem;
    font-weight: 800;
    line-height: 1;
    color: {NEON_YELLOW};
    text-shadow: 0 0 24px rgba(250, 213, 47, 0.35);
    margin: 14px 0 4px 0;
}}

/* Organizer KPI Card */
.roi-card {{
    background: linear-gradient(135deg, rgba(255,255,255,0.10), rgba(255,255,255,0.025)), rgba(12,15,24,0.58);
    border: 1px solid rgba(255,255,255,0.14);
    border-radius: 20px;
    padding: 16px 18px;
    height: 100%;
    backdrop-filter: blur(20px) saturate(170%);
    -webkit-backdrop-filter: blur(20px) saturate(170%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.17), 0 14px 32px rgba(0,0,0,0.24);
}}

.roi-value {{
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    color: {ACCENT_COLOR};
    line-height: 1.15;
    margin: 6px 0;
}}

/* Streamlit Tabs Override (React Aria in Streamlit 1.68+ & BaseWeb fallback) */
[data-testid="stTabs"] {{
    width: 100% !important;
}}

[data-testid="stTabs"] > div {{
    width: 100% !important;
    align-items: center !important;
}}

[data-testid="stTabs"] [data-testid="stTabPanel"] {{
    width: 100% !important;
}}

[data-testid="stTabsScrollLeft"],
[data-testid="stTabsScrollRight"] {{
    display: none !important;
}}

.stTabs [role="tablist"],
.stTabs .react-aria-TabList,
.stTabs [data-baseweb="tab-list"] {{
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
    align-self: center !important;
    flex-wrap: nowrap !important;
    gap: 4px !important;
    width: fit-content !important;
    max-width: 100% !important;
    overflow-x: auto !important;
    scrollbar-width: none !important;
    margin: 0 auto 16px auto !important;
    background: linear-gradient(120deg, rgba(240,0,212,0.09), rgba(255,255,255,0.07), rgba(250,213,47,0.06)), rgba(11,14,23,0.58) !important;
    border: 1px solid rgba(255,255,255,0.14) !important;
    border-radius: 16px !important;
    padding: 5px 7px !important;
    backdrop-filter: blur(20px) saturate(170%);
    -webkit-backdrop-filter: blur(20px) saturate(170%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.16), 0 12px 28px rgba(0,0,0,0.24);
}}

.stTabs [role="tablist"]::-webkit-scrollbar {{
    display: none !important;
}}

.stTabs [role="tablist"]::after,
.stTabs .react-aria-TabList::after {{
    display: none !important;
}}

.stTabs [data-testid="stTab"],
.stTabs [role="tab"],
.stTabs [data-baseweb="tab"] {{
    height: 34px !important;
    border-radius: 8px !important;
    padding: 0 11px !important;
    flex-shrink: 0 !important;
    white-space: nowrap !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.02em !important;
    color: {TEXT_MUTED} !important;
    background: transparent !important;
    border: 1px solid transparent !important;
    transition: all 0.18s ease !important;
}}

.stTabs [data-testid="stTab"] p,
.stTabs [data-testid="stTab"] [data-testid="stMarkdownContainer"] p,
.stTabs [role="tab"] p,
.stTabs [data-baseweb="tab"] p {{
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.02em !important;
    white-space: nowrap !important;
    color: inherit !important;
    margin: 0 !important;
}}

.stTabs [data-testid="stTab"][data-hovered],
.stTabs [role="tab"]:hover {{
    color: #F8FAFC !important;
    background: rgba(255, 255, 255, 0.04) !important;
}}

.stTabs [data-testid="stTab"][aria-selected="true"],
.stTabs [data-testid="stTab"][data-selected="true"],
.stTabs [role="tab"][aria-selected="true"],
.stTabs [aria-selected="true"] {{
    background: rgba(240, 0, 212, 0.14) !important;
    color: {ACCENT_COLOR} !important;
    border: 1px solid rgba(240, 0, 212, 0.45) !important;
}}

.stTabs .react-aria-SelectionIndicator,
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{
    display: none !important;
}}

/* Buttons */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {{
    background: linear-gradient(145deg, rgba(255,255,255,0.24), rgba(255,255,255,0.025) 46%), linear-gradient(120deg, rgba(240,0,212,0.82), rgba(170,28,220,0.65)) !important;
    color: #FFFFFF !important;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 0.90rem;
    border: 1px solid rgba(255,255,255,0.22) !important;
    border-radius: 14px !important;
    padding: 0.58rem 1.05rem;
    width: 100%;
    transition: all 0.18s ease;
    backdrop-filter: blur(14px) saturate(170%);
    -webkit-backdrop-filter: blur(14px) saturate(170%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.36), inset 0 -1px 0 rgba(0,0,0,0.18), 0 8px 22px rgba(240,0,212,0.20), 0 10px 24px rgba(0,0,0,0.20);
}}

div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
    background: linear-gradient(145deg, rgba(255,255,255,0.30), rgba(255,255,255,0.045) 48%), linear-gradient(120deg, rgba(240,0,212,0.91), rgba(195,27,224,0.78)) !important;
    color: #FFFFFF !important;
    border-color: rgba(255,255,255,0.42) !important;
    transform: translateY(-1px);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.42), 0 10px 28px rgba(240,0,212,0.30), 0 12px 26px rgba(0,0,0,0.20);
}}

div.stButton > button[kind="secondary"] {{
    background: linear-gradient(145deg, rgba(255,255,255,0.12), rgba(255,255,255,0.025) 52%), rgba(14,18,29,0.48) !important;
    color: #E2E8F0;
    border: 1px solid rgba(255,255,255,0.16) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.16), 0 8px 20px rgba(0,0,0,0.18);
    backdrop-filter: blur(14px) saturate(160%);
    -webkit-backdrop-filter: blur(14px) saturate(160%);
}}

div.stButton > button[kind="secondary"]:hover {{
    border-color: rgba(255,116,231,0.48) !important;
    color: #FFFFFF;
    background: linear-gradient(145deg, rgba(255,255,255,0.16), rgba(255,255,255,0.03)), rgba(240,0,212,0.16) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.22), 0 10px 24px rgba(240,0,212,0.14);
}}
div[class*="st-key-tier_lock_"] button:disabled {{
    color: #FFFFFF !important;
    opacity: 1 !important;
    -webkit-text-fill-color: #FFFFFF !important;
}}

/* Inputs & Selectbox */
div[data-testid="stWidgetLabel"] p {{
    color: #E2E8F0 !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.92rem !important;
    letter-spacing: 0.02em !important;
}}

div[data-testid="stTextInput"] div[data-testid="stTextInputRootElement"],
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {{
    background: linear-gradient(135deg, rgba(255,255,255,0.075), rgba(255,255,255,0.02)), rgba(10,13,22,0.56) !important;
    border: 1px solid rgba(255,255,255,0.15) !important;
    border-radius: 14px !important;
    color: #F8FAFC !important;
    backdrop-filter: blur(16px) saturate(160%);
    -webkit-backdrop-filter: blur(16px) saturate(160%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.10);
    transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease !important;
}}

div[data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
    min-height: 40px !important;
    padding-top: 2px !important;
    padding-bottom: 2px !important;
}}

div[data-testid="stMultiSelect"] [data-baseweb="tag"] {{
    max-height: 23px !important;
    font-size: 0.76rem !important;
    line-height: 1.1 !important;
    padding-top: 2px !important;
    padding-bottom: 2px !important;
}}

div[data-baseweb="popover"] [role="listbox"] {{
    max-height: 180px !important;
}}

div[data-testid="stTextInput"] div[data-testid="stTextInputRootElement"]:hover {{
    border-color: rgba(240, 0, 212, 0.58) !important;
    background-color: #0F141C !important;
}}

div[data-testid="stTextInput"] div[data-testid="stTextInputRootElement"]:focus-within,
div[data-baseweb="input"] > div:focus-within {{
    border-color: rgba(255, 116, 231, 0.72) !important;
    background-color: rgba(18, 15, 29, 0.70) !important;
    box-shadow: 0 0 0 2px rgba(240, 0, 212, 0.20), 0 0 24px rgba(240, 0, 212, 0.18), inset 0 1px 0 rgba(255,255,255,0.16) !important;
}}

div[data-baseweb="popover"] > div {{
    background: linear-gradient(145deg, rgba(255,255,255,0.12), rgba(255,255,255,0.035)), rgba(12,15,24,0.78) !important;
    border: 1px solid rgba(255,255,255,0.16) !important;
    border-radius: 22px !important;
    backdrop-filter: blur(26px) saturate(175%);
    -webkit-backdrop-filter: blur(26px) saturate(175%);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.18), 0 24px 60px rgba(0,0,0,0.48) !important;
}}

.reward-overlay {{
    position: fixed;
    inset: 0;
    z-index: 9999;
    width: 100vw;
    height: 100vh;
    height: 100dvh;
    display: grid !important;
    place-items: center !important;
    padding: 16px !important;
    box-sizing: border-box !important;
    overflow-y: auto;
    isolation: isolate;
    background: rgba(0,0,0,0.65);
}}

.reward-popup {{
    position: relative;
    display: flex;
    flex-direction: row;
    align-items: center;
    justify-content: flex-start;
    gap: 12px;
    box-sizing: border-box;
    width: min(460px, calc(100vw - 32px));
    min-height: 96px;
    padding: 14px 22px;
    border-radius: 16px;
    overflow: hidden;
    text-align: left;
    background: rgba(24,18,36,0.72);
    border: 1px solid rgba(240,0,212,0.35);
    box-shadow: 0 18px 48px rgba(0,0,0,.42);
}}

.reward-popup-mark {{
    display: block;
    flex: 0 0 auto;
    margin: 0;
    color: {NEON_YELLOW};
    background: transparent;
    font: 500 1.5rem/1 'Inter', sans-serif;
}}

.reward-popup-copy {{
    flex: 1 1 auto;
    min-width: 0;
    padding-right: 28px;
}}

.reward-popup-eyebrow {{
    color: {NEON_YELLOW};
    font: 700 0.58rem/1.2 'JetBrains Mono', monospace;
    letter-spacing: 0.1em;
}}

.reward-popup h2 {{
    max-width: 100%;
    margin: 2px 0 !important;
    font-size: 0.95rem !important;
    line-height: 1.15 !important;
    text-align: left !important;
}}

.reward-popup p {{
    max-width: 100%;
    display: -webkit-box;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
    overflow: hidden;
    margin: 0 auto !important;
    color: #D4D9E4;
    font: 500 0.7rem/1.25 'Inter', sans-serif;
    text-align: left;
}}

.reward-popup-status {{
    display: inline-flex;
    align-items: center;
    flex: 0 0 auto;
    gap: 4px;
    margin: 0;
    padding: 4px 7px;
    border: 1px solid rgba(240,0,212,0.34);
    border-radius: 999px;
    background: rgba(240,0,212,0.10);
    color: #FFF;
    font: 700 0.55rem 'JetBrains Mono', monospace;
    letter-spacing: 0.05em;
}}

.reward-popup-status span {{
    color: {NEON_YELLOW};
    font-size: 0.72rem;
}}

.st-key-reward_popup_close {{
    position: fixed !important;
    top: calc(50% - 64px) !important;
    left: calc(50% + 190px) !important;
    z-index: 10001 !important;
    width: 28px !important;
    height: 28px !important;
}}

.st-key-reward_popup_close button {{
    width: 28px !important;
    min-width: 28px !important;
    height: 28px !important;
    min-height: 28px !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 50% !important;
    color: rgba(255,255,255,0.88) !important;
    background: transparent !important;
    font-size: 1.15rem !important;
    line-height: 1 !important;
    box-shadow: none !important;
}}

.st-key-reward_popup_close button:hover {{
    color: #FFFFFF !important;
    background: rgba(255,255,255,0.10) !important;
}}

@media (max-width: 500px) {{
    .reward-popup {{
        gap: 8px;
        padding: 14px 16px;
    }}
    .st-key-reward_popup_close {{
        top: calc(50% - 72px) !important;
        left: auto !important;
        right: calc(4vw + 6px) !important;
    }}
}}

div[data-testid="stTextInput"] input[data-testid="stTextInputField"],
div[data-baseweb="input"] input {{
    color: #F8FAFC !important;
    caret-color: {ACCENT_COLOR} !important;
    font-family: 'Space Grotesk', sans-serif !important;
    font-weight: 700 !important;
    font-size: 1.02rem !important;
    letter-spacing: 0.02em !important;
}}

div[data-testid="stTextInput"] input[data-testid="stTextInputField"]::placeholder {{
    color: #64748B !important;
    font-weight: 500 !important;
}}

div[data-testid="stTextInput"] [data-testid="stTextInputIcon"] {{
    color: {ACCENT_COLOR} !important;
    transition: color 0.2s ease !important;
}}

div[data-testid="stTextInput"] [data-testid="InputInstructions"] {{
    color: {TEXT_MUTED} !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.56rem !important;
    line-height: 1.1 !important;
    letter-spacing: 0.01em !important;
    opacity: 0.8 !important;
}}

div[data-testid="stTextInput"] [data-testid="InputInstructions"] span {{
    color: {TEXT_MUTED} !important;
    font-size: 0.56rem !important;
    animation: none !important;
}}

@keyframes squadRenamePulse {{
    0% {{ box-shadow: 0 0 0 0 rgba(240, 0, 212, 0.45); }}
    100% {{ box-shadow: 0 0 0 10px rgba(240, 0, 212, 0); }}
}}

.squad-name-status {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    flex-wrap: wrap;
    background: rgba(15, 19, 26, 0.85);
    border: 1px solid {BORDER_SUBTLE};
    border-radius: 10px;
    padding: 7px 12px;
    margin: -4px 0 10px 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    color: {TEXT_MUTED};
    transition: all 0.2s ease;
}}

.squad-name-status-updated {{
    border-color: rgba(240, 0, 212, 0.55);
    background: rgba(240, 0, 212, 0.10);
    color: {ACCENT_COLOR};
    animation: squadRenamePulse 0.8s ease-out;
}}

.squad-name-status-empty {{
    border-color: rgba(239, 68, 68, 0.55);
    background: rgba(239, 68, 68, 0.10);
    color: #FCA5A5;
}}

/* File uploader */
section[data-testid="stFileUploaderDropzone"] {{
    background-color: {SURFACE_1};
    border: 1px dashed rgba(240, 0, 212, 0.45);
    border-radius: 14px;
}}

@media (max-width: 900px) {{
    .st-key-bp_topbar {{
        border-radius: 24px;
        padding: 10px 14px;
    }}
    .st-key-bp_topbar div[role="radiogroup"] {{
        flex-wrap: wrap !important;
    }}
    .kpi-strip {{
        grid-template-columns: repeat(2, minmax(0, 1fr));
        width: 100%;
    }}
}}
/* Smoothness polish: shared easing, gentle hover/press feedback */
:root {{ --ease-out: cubic-bezier(0.22, 1, 0.36, 1); }}

.squad-card,
.tier-detail-card {{
    transition: border-color 0.35s var(--ease-out), transform 0.35s var(--ease-out), box-shadow 0.35s var(--ease-out), background-color 0.35s var(--ease-out);
}}

div.stButton > button,
div[data-testid="stFormSubmitButton"] > button,
.stTabs [role="tab"] {{
    transition: transform 0.22s var(--ease-out), box-shadow 0.22s var(--ease-out), background 0.22s var(--ease-out), border-color 0.22s var(--ease-out), color 0.22s var(--ease-out) !important;
    will-change: transform;
}}

div.stButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {{
    transform: translateY(1px) scale(0.985) !important;
}}

:focus-visible {{
    outline: 2px solid rgba(240, 0, 212, 0.8) !important;
    outline-offset: 2px;
}}

@keyframes sqadFadeUp {{
    from {{ opacity: 0; transform: translateY(8px); }}
    to {{ opacity: 1; transform: none; }}
}}
.stTabs [data-baseweb="tab-panel"],
.stTabs [role="tabpanel"] {{
    animation: sqadFadeUp 0.45s var(--ease-out) both;
}}

/* Interactive buttons: lift, shine sweep, glow, press */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {{
    position: relative;
    overflow: hidden;
}}
div.stButton > button::after,
div[data-testid="stFormSubmitButton"] > button::after {{
    content: "";
    position: absolute;
    top: 0; left: -70%;
    width: 50%; height: 100%;
    background: linear-gradient(100deg, transparent, rgba(255,255,255,0.35), transparent);
    transform: skewX(-20deg);
    transition: left 0.6s var(--ease-out);
    pointer-events: none;
}}
div.stButton > button:hover::after,
div[data-testid="stFormSubmitButton"] > button:hover::after {{
    left: 130%;
}}
div.stButton > button:hover,
div[data-testid="stFormSubmitButton"] > button:hover {{
    transform: translateY(-3px) scale(1.025) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.45), 0 14px 32px rgba(240,0,212,0.42), 0 0 0 4px rgba(240,0,212,0.14) !important;
}}
div.stButton > button:active,
div[data-testid="stFormSubmitButton"] > button:active {{
    transform: translateY(1px) scale(0.96) !important;
    box-shadow: inset 0 2px 6px rgba(0,0,0,0.30), 0 4px 12px rgba(240,0,212,0.25) !important;
    transition-duration: 0.08s !important;
}}
.st-key-bp_topbar div.stButton > button:hover {{
    transform: translateY(-2px) scale(1.05) !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.45), 0 12px 28px rgba(240,0,212,0.45), 0 0 0 4px rgba(240,0,212,0.16) !important;
}}
.st-key-bp_topbar div.stButton > button:active {{
    transform: translateY(1px) scale(0.95) !important;
}}

/* Center the portal label on the page itself */
.st-key-bp_topbar {{ position: relative; }}
.st-key-bp_topbar [data-testid="stColumn"]:nth-child(2) {{
    position: static !important;
}}
.st-key-bp_topbar .bp-portal-label {{
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
    white-space: nowrap;
    pointer-events: none;
    animation: sqadFadeIn 0.6s ease both;
}}
@keyframes sqadFadeIn {{
    from {{ opacity: 0; }}
    to {{ opacity: 1; }}
}}
@media (max-width: 900px) {{
    .st-key-bp_topbar .bp-portal-label {{ display: none; }}
}}

/* Stone look: grainy rock texture, matte slate cards, chiseled edges */
.stApp::before {{
    content: "";
    position: fixed;
    inset: 0;
    z-index: 1;
    pointer-events: none;
    opacity: 0.38;
    mix-blend-mode: overlay;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='260' height='260'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 1.1 -0.1'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"),
        url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='700' height='700'><filter id='v'><feTurbulence type='fractalNoise' baseFrequency='0.012 0.02' numOctaves='3' seed='7'/><feColorMatrix values='0 0 0 0 0.6  0 0 0 0 0.6  0 0 0 0 0.6  0 0 0 0.9 -0.15'/></filter><rect width='100%' height='100%' filter='url(%23v)'/></svg>");
    background-size: 260px 260px, 700px 700px;
}}

.squad-card,
.tier-detail-card,
.roi-card {{
    background:
        url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.09 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"),
        linear-gradient(155deg, #2A2D33 0%, #1B1D22 55%, #141519 100%) !important;
    border: 1px solid #3A3D44 !important;
    border-top-color: #565A63 !important;
    border-bottom-color: #0B0C0E !important;
    border-radius: 12px !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.10), inset 0 -2px 0 rgba(0,0,0,0.45), 0 3px 0 #0A0B0D, 0 16px 30px rgba(0,0,0,0.55) !important;
}}
.squad-card-neon {{ border-color: rgba(240,0,212,0.55) !important; box-shadow: inset 0 1px 0 rgba(255,255,255,0.10), inset 0 -2px 0 rgba(0,0,0,0.45), 0 3px 0 #0A0B0D, 0 0 30px rgba(240,0,212,0.18), 0 16px 30px rgba(0,0,0,0.55) !important; }}
.squad-card-gold {{ border-color: rgba(250,213,47,0.55) !important; box-shadow: inset 0 1px 0 rgba(255,255,255,0.10), inset 0 -2px 0 rgba(0,0,0,0.45), 0 3px 0 #0A0B0D, 0 0 30px rgba(250,213,47,0.16), 0 16px 30px rgba(0,0,0,0.55) !important; }}
.squad-card:hover,
.tier-detail-card:hover {{
    border-top-color: #7A7F8A !important;
    transform: translateY(-2px);
}}

/* Chunky, carved buttons */
div.stButton > button,
div[data-testid="stFormSubmitButton"] > button {{
    border-radius: 10px !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
}}
div.stButton > button[kind="secondary"] {{
    background: linear-gradient(160deg, #34373E, #1F2126) !important;
    border: 1px solid #4A4E57 !important;
    border-bottom: 3px solid #0B0C0E !important;
}}

/* Top bar: smooth Login button (no pink glow, neon green on press) + green EN/RO */
.st-key-bp_topbar div.stButton > button {{
    background: rgba(255,255,255,0.07) !important;
    color: #F1F5F9 !important;
    border: 1px solid rgba(255,255,255,0.20) !important;
    border-radius: 999px !important;
    box-shadow: none !important;
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    transition: background 0.35s var(--ease-out), border-color 0.35s var(--ease-out), color 0.25s ease, transform 0.35s var(--ease-out), box-shadow 0.35s var(--ease-out) !important;
}}
.st-key-bp_topbar div.stButton > button:hover {{
    background: rgba(255,255,255,0.13) !important;
    color: #FFFFFF !important;
    border-color: rgba(255,255,255,0.38) !important;
    box-shadow: none !important;
    transform: translateY(-1px) !important;
}}
.st-key-bp_topbar div.stButton > button:active,
.st-key-bp_topbar div.stButton > button:focus:not(:focus-visible):active {{
    background: #39FF14 !important;
    color: #04130A !important;
    border-color: #39FF14 !important;
    box-shadow: 0 0 18px rgba(57,255,20,0.55) !important;
    transform: scale(0.96) !important;
}}
.st-key-bp_topbar div.stButton > button:focus,
.st-key-bp_topbar div.stButton > button:focus-visible {{
    outline: none !important;
    box-shadow: none !important;
}}
.st-key-bp_topbar div.stButton > button::after {{ display: none !important; }}

.st-key-bp_topbar div[role="radiogroup"] label {{
    transition: color 0.3s var(--ease-out), background-color 0.3s var(--ease-out), box-shadow 0.3s var(--ease-out);
}}
.st-key-bp_topbar div[role="radiogroup"] label:hover {{
    color: #39FF14;
    background: rgba(57,255,20,0.08);
}}
.st-key-bp_topbar div[role="radiogroup"] label:has(input:checked),
.st-key-bp_topbar div[role="radiogroup"] label[data-selected="true"] {{
    color: #39FF14 !important;
    background: rgba(57,255,20,0.14) !important;
    box-shadow: inset 0 0 0 1px rgba(57,255,20,0.55) !important;
}}

/* Menu: no focus/active line when clicking a category */
.st-key-bp_topbar div[role="radiogroup"] label,
.st-key-bp_topbar div[role="radiogroup"] label *,
.st-key-bp_topbar div[role="radiogroup"] input {{
    outline: none !important;
    -webkit-tap-highlight-color: transparent;
}}
.st-key-bp_topbar div[role="radiogroup"] label::before,
.st-key-bp_topbar div[role="radiogroup"] label::after,
.st-key-bp_topbar div[role="radiogroup"] label *::before,
.st-key-bp_topbar div[role="radiogroup"] label *::after {{
    content: none !important;
    display: none !important;
    border: 0 !important;
}}
.st-key-bp_topbar div[role="radiogroup"] label:focus-within:not(:has(input:checked)),
.st-key-bp_topbar div[role="radiogroup"] label:active:not(:has(input:checked)) {{
    box-shadow: none !important;
    border: 0 !important;
}}

/* Share join link + Generate Unique Invite Link: yellow hover/active/focus (reserved-badge yellow) */
div[class*="st-key-share_toggle_"] div.stButton > button[kind]:hover,
div[class*="st-key-vibe_generate_invite_btn"] div.stButton > button[kind]:hover {{
    border-color: {NEON_YELLOW} !important;
    background: linear-gradient(145deg, rgba(250,213,47,0.20), rgba(250,213,47,0.06)) !important;
    color: #FFFFFF !important;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.18), 0 10px 26px rgba(250,213,47,0.32), 0 0 0 3px rgba(250,213,47,0.16) !important;
}}
div[class*="st-key-share_toggle_"] div.stButton > button[kind]:active,
div[class*="st-key-vibe_generate_invite_btn"] div.stButton > button[kind]:active {{
    border-color: {NEON_YELLOW} !important;
    background: linear-gradient(145deg, rgba(250,213,47,0.32), rgba(250,213,47,0.12)) !important;
    box-shadow: inset 0 2px 6px rgba(0,0,0,0.25), 0 4px 14px rgba(250,213,47,0.40) !important;
}}
div[class*="st-key-share_toggle_"] div.stButton > button[kind]:focus-visible,
div[class*="st-key-vibe_generate_invite_btn"] div.stButton > button[kind]:focus-visible,
div[class*="st-key-share_toggle_"] div.stButton > button[kind]:focus,
div[class*="st-key-vibe_generate_invite_btn"] div.stButton > button[kind]:focus {{
    border-color: {NEON_YELLOW} !important;
    outline: none !important;
    box-shadow: 0 0 0 3px rgba(250,213,47,0.30), 0 8px 22px rgba(250,213,47,0.28) !important;
}}

/* Top summary cards: flat, no glossy sheen / highlight band */
.kpi-strip .kpi-mini {{
    background: rgba(14, 17, 26, 0.78) !important;
    background-image: none !important;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.22) !important;
    backdrop-filter: none !important;
    -webkit-backdrop-filter: none !important;
    animation: none !important;
    transition: none !important;
    overflow: hidden;
}}
.kpi-strip .kpi-mini:nth-child(3) {{
    background: rgba(24, 22, 16, 0.78) !important;
    background-image: none !important;
}}
.kpi-strip .kpi-mini:nth-child(1) {{
    background: rgba(22, 16, 28, 0.78) !important;
    background-image: none !important;
}}
.kpi-strip .kpi-mini::before,
.kpi-strip .kpi-mini::after {{
    content: none !important;
    display: none !important;
    background: none !important;
}}

/* Capsule buttons: crisp white outline padlock SVGs before the label */
div[class*="st-key-capsule_unlock_btn"] button p::before,
div[class*="st-key-capsule_reseal_btn"] button p::before {{
    content: "";
    display: inline-block;
    width: 16px; height: 16px;
    margin-right: 8px;
    vertical-align: -3px;
    background-repeat: no-repeat; background-size: 16px 16px; background-position: center;
}}
div[class*="st-key-capsule_reseal_btn"] button p::before {{ background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%23FFFFFF' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='10.5' width='16' height='10.5' rx='2.5'/><path d='M8 10.5V7a4 4 0 0 1 8 0v3.5'/><circle cx='12' cy='15.7' r='1.2'/></svg>"); }}
div[class*="st-key-capsule_unlock_btn"] button p::before {{ background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%23FFFFFF' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='10.5' width='16' height='10.5' rx='2.5'/><path d='M8 10.5V7a4 4 0 0 1 7.5-2'/><circle cx='12' cy='15.7' r='1.2'/></svg>"); }}

@media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
    }}
}}
</style>
        """,
        unsafe_allow_html=True,
    )
    st.html(
        """
<script>
(() => {
  if (window.__sqadSmoothWheelInstalled) return;
  window.__sqadSmoothWheelInstalled = true;

  const states = new WeakMap();
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const HALF_LIFE_MS = 70;   // lower = snappier, higher = floatier
  const SPEED = 1.0;

  const findScroller = (node) => {
    for (let element = node instanceof Element ? node : null;
         element && element !== document.body;
         element = element.parentElement) {
      const style = window.getComputedStyle(element);
      if (/(auto|scroll)/.test(style.overflowY) &&
          element.scrollHeight > element.clientHeight + 1) return element;
    }
    return document.scrollingElement || document.documentElement;
  };

  const stop = (scroller) => {
    const state = states.get(scroller);
    if (state && state.frame) cancelAnimationFrame(state.frame);
    states.delete(scroller);
  };

  // Mouse wheels send large, discrete steps; trackpads send small, continuous
  // ones that are already smooth natively, so leave those alone.
  const isMouseWheel = (e) =>
    e.deltaMode !== 0 || (Math.abs(e.deltaY) >= 50 && Number.isInteger(e.deltaY));

  document.addEventListener('wheel', (event) => {
    if (reducedMotion.matches || event.ctrlKey || event.defaultPrevented ||
        Math.abs(event.deltaX) > Math.abs(event.deltaY) || !isMouseWheel(event)) return;
    const scroller = findScroller(event.target);
    const maxScroll = scroller.scrollHeight - scroller.clientHeight;
    if (maxScroll <= 0) return;

    const unit = event.deltaMode === 1 ? 40 : event.deltaMode === 2 ? scroller.clientHeight : 1;
    const delta = event.deltaY * unit * SPEED;

    let state = states.get(scroller);
    const current = scroller.scrollTop;
    const base = state ? state.target : current;
    const target = Math.max(0, Math.min(maxScroll, base + delta));
    if (target === base) return;   // at an edge: let the browser handle it

    event.preventDefault();
    if (!state) {
      state = { target, frame: 0, pos: current, last: 0 };
      states.set(scroller, state);
    }
    state.target = target;
    if (state.frame) return;

    state.last = performance.now();
    const animate = (now) => {
      const dt = Math.min(64, now - state.last);
      state.last = now;
      // Frame-rate independent exponential easing.
      const k = 1 - Math.pow(0.5, dt / HALF_LIFE_MS);
      state.pos += (state.target - state.pos) * k;
      if (Math.abs(state.target - state.pos) < 0.4) {
        scroller.scrollTop = state.target;
        stop(scroller);
        return;
      }
      scroller.scrollTop = state.pos;
      state.frame = requestAnimationFrame(animate);
    };
    state.frame = requestAnimationFrame(animate);
  }, { passive: false });

  // Hand control back immediately for keyboard / scrollbar / touch input.
  const cancelAll = (e) => {
    const scroller = findScroller(e.target);
    stop(scroller);
    stop(document.scrollingElement || document.documentElement);
  };
  document.addEventListener('keydown', (e) => {
    if (['ArrowUp','ArrowDown','PageUp','PageDown','Home','End',' '].includes(e.key)) cancelAll(e);
  }, true);
  document.addEventListener('pointerdown', cancelAll, true);
  document.addEventListener('touchstart', cancelAll, { passive: true, capture: true });
})();
</script>
        """,
        unsafe_allow_javascript=True,
    )


@st.cache_data(show_spinner=False, max_entries=64)
def get_squad_stats(members: list[dict]) -> dict:
    """Compute aggregate squad counts, shared headliner, and compatibility."""
    paid_count = sum(1 for m in members if m["paid"])
    reserved_count = len(members) - paid_count
    all_artists = [artist for m in members for artist in m["artists"]]

    artist_counts: dict[str, int] = {}
    for artist in all_artists:
        artist_counts[artist] = artist_counts.get(artist, 0) + 1

    top_artist = (
        max(artist_counts, key=lambda a: artist_counts[a])
        if artist_counts
        else "Killa Fonic"
    )
    compat_score = min(65 + len(members) * 6, 99)

    perks_unlocked = sum([paid_count >= 2, paid_count >= 4, paid_count >= 6])
    return {
        "paid_count": paid_count,
        "reserved_count": reserved_count,
        "total_count": len(members),
        "artist_counts": artist_counts,
        "top_artist": top_artist,
        "compat_score": compat_score,
        "perks_unlocked": perks_unlocked,
    }


def brand_logo(height: int = 28) -> str:
    """Single reusable SQ▲D! logo as a pure inline SVG (scales via height)."""
    width = round(height * 1.85)
    return (
        f'<svg class="sqd-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 100" '
        f'height="{height}" width="{width}" role="img" aria-label="SQ▲D!" '
        f'style="display:inline-block;vertical-align:middle;overflow:visible;">'
        '<polygon points="50,18 134,18 92,86" fill="#FFEA00"/>'
        '<g font-family="\'Permanent Marker\', cursive" font-weight="900" '
        'font-size="64" fill="#FFFFFF" stroke="#000000" stroke-width="5" paint-order="stroke fill" '
        'stroke-linejoin="round">'
        '<text x="8" y="76" transform="skewX(-6) scale(0.96 1)">SQ</text>'
        '<text x="108" y="76" transform="skewX(-6) scale(0.96 1)">D!</text></g></svg>'
    )


def render_header(stats: dict) -> tuple[str, dict]:
    """Render the Beach, Please!-style pill top bar and centered squad summary."""
    with st.container(key="bp_topbar"):
        brand_col, menu_col, controls_col = st.columns([1.25, 3.0, 1.8], vertical_alignment="center")
        with brand_col:
            st.markdown(
                f"""<div class="bp-brand">
                    <span class="bp-brand-mark">{brand_logo(40)}</span>
                    <span class="bp-brand-tag">BEACH, PLEASE! 2027</span>
                </div>""",
                unsafe_allow_html=True,
            )
        with menu_col:
            st.radio(
                "Squad sections",
                ["Squad Meter", "Vibe Card", "Mystery Drops", "Memory Capsule"],
                horizontal=True,
                label_visibility="collapsed",
                key="active_section",
            )
        with controls_col:
            action_col, language_col = st.columns([1.05, 0.95], gap="small", vertical_alignment="center")
            with action_col:
                logged_in = st.session_state.is_squad_owner or bool(st.session_state.get("auth_token"))
                login_label = "Log out" if logged_in else "Login"
                if st.button(login_label, key="topbar_login_btn"):
                    if logged_in:
                        end_session()
                    else:
                        st.session_state.entry_view = "create"
                    st.rerun()
            with language_col:
                st.radio("Language", ["EN", "RO"], horizontal=True, label_visibility="collapsed", key="language")
    festival = "BEACH, PLEASE! 2027"
    meta = FESTIVAL_META[festival]

    safe_squad = html.escape(st.session_state.squad_name.strip().upper() or "UNNAMED SQUAD")
    st.markdown(
        f"""
<div class="kpi-strip">
    <div class="kpi-mini">
        <div class="kpi-mini-label">Active Squad</div>
        <div class="kpi-mini-val" style="color:{ACCENT_COLOR};">{safe_squad}</div>
    </div>
    <div class="kpi-mini">
        <div class="kpi-mini-label">Confirmed Roster</div>
        <div class="roster-progress">
            <div class="roster-progress-ring" style="background:conic-gradient({ACCENT_COLOR} {stats['paid_count'] / 6 * 100:.1f}%, #28303B 0);"><span>{stats['paid_count']}/6</span></div>
            <div class="kpi-mini-val">Paid <span style="color:{TEXT_MUTED}; font-size:0.85rem; font-weight:500;">({stats['reserved_count']} pending)</span></div>
        </div>
    </div>
    <div class="kpi-mini">
        <div class="kpi-mini-label">Perks &amp; Drops</div>
        <div class="kpi-mini-val">{stats['perks_unlocked']} / 3 Tiers Unlocked</div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )
    return festival, meta


@st.fragment
def render_squad_meter_tab(stats: dict, meta: dict) -> None:
    """Render the squad roster, reservation timer, and milestone perks."""
    st.markdown("### Squad Mission & Ticket Timer", help=None)
    st.markdown(
        "<div style='text-align:center; max-width:900px; margin:0 auto 18px;'>"
        "Invite friends via one link. A reserved ticket stays on hold for 72 hours."
        "</div>",
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns([1, 1], gap="large")

    with c1:
        st.text_input(
            "Your Squad Name",
            key="squad_name",
            max_chars=28,
            icon=":material/edit:",
            placeholder="Type your squad name and press Enter...",
            on_change=on_squad_name_change,
        )
        current_squad = st.session_state.squad_name.strip()
        just_renamed = st.session_state.squad_just_renamed
        st.session_state.squad_just_renamed = False

        if not current_squad:
            st.markdown(
                "<div class='squad-name-status squad-name-status-empty'>"
                "<span>⚠ Squad name is empty — type a name and press Enter</span>"
                "<span>0 / 28</span>"
                "</div>",
                unsafe_allow_html=True,
            )
        elif just_renamed:
            safe_current = html.escape(current_squad.upper())
            st.markdown(
                f"<div class='squad-name-status squad-name-status-updated'>"
                f"<span>✓ Squad renamed to <b>{safe_current}</b></span>"
                f"<span>{len(current_squad)} / 28</span>"
                f"</div>",
                unsafe_allow_html=True,
            )
        else:
            safe_current = html.escape(current_squad.upper())
            st.markdown(
                f"<div class='squad-name-status'>"
                f"<span>● Active: <b style='color:{ACCENT_COLOR};'>{safe_current}</b> · Press Enter to rename</span>"
                f"<span>{len(current_squad)} / 28</span>"
                f"</div>",
                unsafe_allow_html=True,
            )

        if st.session_state.is_squad_owner:
            st.markdown(
                f"<div style='font-family:JetBrains Mono,monospace; font-size:0.75rem; color:{TEXT_MUTED}; "
                "text-transform:uppercase; letter-spacing:0.08em; margin:8px 0 6px 0;'>Owner Controls</div>",
                unsafe_allow_html=True,
            )
            b1, b2 = st.columns([1, 1])
            with b1:
                reservation_price = meta["locked_price"] if stats["paid_count"] >= 2 else meta["wave_price"]
                if st.button("Reserve", disabled=len(st.session_state.members) >= 6):
                    _, error = reserve_owner_ticket(st.session_state.squad_id, reservation_price)
                    if error:
                        st.error(error)
                    else:
                        st.rerun()
            with b2:
                if st.button("↻ Refresh squad"):
                    # The next script run syncs shared state before any widgets render.
                    st.rerun()
        st.markdown(
            f"<div style='margin:16px 0 10px 0; font-family:Space Grotesk,sans-serif; font-weight:700; font-size:1.05rem;'>"
            f"Squad Roster <span style='color:{TEXT_MUTED}; font-weight:500;'>({stats['total_count']} members)</span></div>",
            unsafe_allow_html=True,
        )

        for idx, member in enumerate(st.session_state.members):
            is_paid = member["paid"]
            accent = ACCENT_COLOR if is_paid else NEON_YELLOW
            member_number = str(idx + 1)
            if member.get("role") == "owner" or (idx == 0 and st.session_state.is_squad_owner):
                member_role = "Owner"
            elif member.get("id") == st.session_state.current_member_id:
                member_role = "You"
            else:
                member_role = "Guest"
            current_ticket_price = (
                meta["locked_price"] if stats["paid_count"] >= 2 else meta["wave_price"]
            )
            member_ticket_price = member.get("ticket_price") or current_ticket_price
            if member.get("existing_ticket"):
                status_html = "<span class='badge green-badge'>PURCHASED ✓</span>"
            elif is_paid:
                status_html = f"<span class='badge green-badge'>PAID · {member_ticket_price} RON</span>"
            else:
                status_html = f"<span class='badge yellow-badge'>RESERVED · {member_ticket_price} RON</span>"
            member_share_link = None
            if member.get("invite_token") and not is_paid:
                member_share_link = make_invite_link(member["invite_token"])
            chips_html = "".join(
                f"<span class='artist-chip'>{html.escape(artist)}</span>"
                for artist in member["artists"]
            )
            safe_name = html.escape(member["name"])
            role_color = ACCENT_COLOR if member_role in {"Owner", "You"} else TEXT_MUTED

            row_col, action_col = st.columns([4.6, 1.1])
            with row_col:
                st.markdown(
                    f"""
<div class="member-row" style="border-left: 4px solid {accent};">
    <div style="display:flex; align-items:center; gap:13px; min-width:0;">
        <div class="member-avatar" style="background:rgba(255,255,255,0.06); color:{accent}; border:1px solid {accent};">
            {member_number}
        </div>
        <div style="min-width:0;">
            <div class="member-name-line">
                <span style="font-weight:700; font-size:0.98rem; color:#F8FAFC;">{safe_name}</span>
                <span class="member-role-badge" style="color:{role_color};">{member_role}</span>
            </div>
            <div>{chips_html}</div>
        </div>
    </div>
    <div style="flex-shrink:0;">{status_html}</div>
</div>
""",
                    unsafe_allow_html=True,
                )
                if member_share_link:
                    share_state_key = f"share_open_{member.get('id')}"
                    if st.button("Share join link", key=f"share_toggle_{member.get('id')}", type="secondary"):
                        st.session_state[share_state_key] = not st.session_state.get(share_state_key, False)
                        st.rerun()
                    if st.session_state.get(share_state_key, False):
                        st.caption("Copy this link and send it to your guest.")
                        render_share_panel(
                            member_share_link,
                            st.session_state.squad_name.strip() or "my squad",
                            stats["top_artist"],
                        )
            with action_col:
                is_current_guest = (
                    not st.session_state.is_squad_owner
                    and member.get("id") == st.session_state.current_member_id
                )
                if not is_paid and is_current_guest:
                    if st.button("Pay", key=f"pay_{idx}", type="secondary"):
                        mark_member_paid(st.session_state.squad_id, member["id"])
                        st.rerun()

    with c2:
        paid_count = stats["paid_count"]
        reserved_count = stats["reserved_count"]
        savings_per_ticket = meta["wave_price"] - meta["locked_price"]

        slots_html = []
        for slot in range(6):
            if slot < paid_count:
                cls = "meter-slot meter-slot-paid"
            elif slot < paid_count + reserved_count:
                cls = "meter-slot meter-slot-reserved"
            else:
                cls = "meter-slot"
            slots_html.append(f"<div class='{cls}'></div>")

        remaining_for_max = max(0, 6 - paid_count)
        sub_msg = (
            "Maximum squad tier reached! Every perk is active."
            if remaining_for_max == 0
            else f"Add <b>{remaining_for_max} more confirmed friend{'s' if remaining_for_max > 1 else ''}</b> to unlock all squad rewards."
        )

        def _render_squad_meter_card() -> None:
            deadlines = [
                m.get("reserved_until")
                for m in st.session_state.members
                if not m["paid"] and m.get("reserved_until") is not None
            ]
            reserved_prices = sorted(
                {
                    member.get("ticket_price") or meta["locked_price"]
                    for member in st.session_state.members
                    if not member["paid"]
                }
            )
            if len(reserved_prices) == 1:
                reserved_price_copy = f"Reserved ticket price: <b>{reserved_prices[0]} RON</b>."
            elif reserved_prices:
                reserved_price_copy = f"Reserved ticket prices: <b>{', '.join(str(price) for price in reserved_prices)} RON</b>."
            else:
                reserved_price_copy = ""
            if deadlines:
                remaining_secs = max(0, int(min(deadlines) - time.time()))
                hours, rem = divmod(remaining_secs, 3600)
                minutes, seconds = divmod(rem, 60)
                timer_badge_html = (
                    f"<span class='badge yellow-badge'>⏳ RESERVED TICKET: {hours:02d}:{minutes:02d}:{seconds:02d} LEFT</span>"
                )
                header_justify = "space-between"
            else:
                timer_badge_html = ""
                header_justify = "flex-end"

            savings_badge_html = (
                ""
                if deadlines
                else f"<span style='font-family:JetBrains Mono,monospace; font-size:0.78rem; color:{ACCENT_COLOR}; font-weight:700;'>SAVE {savings_per_ticket} RON / TICKET</span>"
            )

            card_html = textwrap.dedent(
                f"""\
                <div class="squad-card squad-card-neon">
                    <div style="display:flex; justify-content:{header_justify}; align-items:center; flex-wrap:wrap; gap:8px;">
                        {timer_badge_html}
                        {savings_badge_html}
                    </div>
                    <h2 style="margin:14px 0 4px 0; font-size:1.85rem;">SQUAD METER: <span style="color:{ACCENT_COLOR};">{paid_count} / 6</span> PAID</h2>
                    <p style="color:#CBD5E1; font-size:0.92rem; margin-bottom:6px;">
                        {reserved_price_copy if reserved_count else f"New reservation price: <b>{meta['locked_price'] if paid_count >= 2 else meta['wave_price']} RON</b> (members with an existing ticket are already verified). Add a friend to reserve a ticket for 72 hours."}
                    </p>
                    <div class="meter-slots">{''.join(slots_html)}</div>
                    <div style="font-size:0.82rem; color:{TEXT_MUTED}; margin-top:6px;">{sub_msg}</div>
                </div>"""
            )
            st.html(card_html)

        if reserved_count > 0:
            @st.fragment(run_every=1)
            def _live_squad_meter_card() -> None:
                _render_squad_meter_card()

            _live_squad_meter_card()
        else:
            _render_squad_meter_card()

        st.markdown("#### Squad Milestone Perks")
        st.caption("Claim each reward as soon as your squad unlocks it.")

        tiers = [
            (
                2,
                "Tier 1 · 2 Friends",
                f"Early Bird price ({meta['locked_price']} RON vs {meta['wave_price']} RON) for new reservations; already-purchased tickets are unaffected",
            ),
            (4, "Tier 2 · 4 Friends", "FREE FAST-LANE entry at festival gates"),
            (6, "Tier 3 · 6 Friends", "50 RON WRISTBAND CREDIT each + Secret Bar Access"),
        ]

        unlocked_tiers = [title for req, title, _ in tiers if paid_count >= req]
        fill_pct = int(max(len(unlocked_tiers) - 1, 0) / (len(tiers) - 1) * 100)
        st.markdown(
            f"""<style>
            .st-key-tier_timeline {{ position:relative; isolation:isolate; padding:6px 0; gap:0.9rem !important; }}
            .st-key-tier_timeline::before {{
                content:""; position:absolute; z-index:-1; left:50%; top:50px; bottom:50px; width:3px;
                transform:translateX(-50%); border-radius:999px;
                background:linear-gradient(to bottom, {ACCENT_COLOR} {fill_pct}%, rgba(255,255,255,.16) {fill_pct}%);
                box-shadow:0 0 12px rgba(240,0,212,.35);
            }}
            .tier-bullet {{
                width:36px; height:36px; margin:0 auto; border-radius:50%; display:grid; place-items:center;
                background:#14161B; border:3px solid rgba(255,255,255,.22); color:#94A3B8;
                font:800 .85rem 'Space Grotesk',sans-serif; transition:all .4s cubic-bezier(.22,1,.36,1);
            }}
            .tier-bullet.on {{ border-color:{ACCENT_COLOR}; color:{ACCENT_COLOR}; background:rgba(240,0,212,.10); box-shadow:0 0 18px rgba(240,0,212,.6); }}
            /* Perk blocks: no card, text floats on the page */
            div[class*="st-key-tier_card_"] {{
                position:relative; min-height:84px; padding:6px 8px; display:flex; flex-direction:column; justify-content:center; min-width:0;
                background:none !important; border:0 !important; box-shadow:none !important;
                backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
            }}
            div[class*="st-key-tier_card_"]:hover {{ transform:none; }}
            .tier-body {{ line-height:1.35; min-width:0; overflow-wrap:anywhere; word-break:break-word; }}
            .tier-body.toward-right {{ text-align:right; }}
            .tier-body.toward-left {{ text-align:left; }}
            .tier-body-text {{ font:500 .82rem 'Outfit','Space Grotesk',sans-serif; color:#E2E8F0; transition:filter .5s ease; }}
            .tier-body-text.blur {{ filter:blur(5px); user-select:none; }}
            .tier-body-hint {{ font:700 .64rem 'Outfit','Space Grotesk',sans-serif; letter-spacing:.1em; line-height:1.4; color:#94A3B8; margin-top:6px; text-transform:uppercase; }}
            .tier-body-hint.ready {{ color:{ACCENT_COLOR}; }}
            .tier-body-hint.done {{ color:#39FF14; text-shadow:0 0 10px rgba(57,255,20,.65); }}
            /* Big tier label on the opposite side of the timeline */
            .tier-label {{ line-height:1.05; }}
            .tier-label.toward-right {{ text-align:right; }}
            .tier-label.toward-left {{ text-align:left; }}
            .tier-label-name {{ font:800 1.6rem 'Space Grotesk',sans-serif; letter-spacing:-0.04em; line-height:1; color:#475569; transition:color .4s ease; }}
            .tier-label-name.on {{ color:{ACCENT_COLOR}; text-shadow:0 0 16px rgba(240,0,212,.45); }}
            .tier-label-req {{ font:600 .72rem 'Outfit','Space Grotesk',sans-serif; letter-spacing:.14em; color:#94A3B8; margin-top:4px; text-transform:uppercase; }}
            /* Lock: bare white icon centered over the blurred text */
            div[class*="st-key-tierlock_"] {{
                position:absolute !important; left:50%; top:50%; transform:translate(-50%,-50%);
                width:auto !important; z-index:5; margin:0 !important;
            }}
            div[class*="st-key-tierlock_"] button {{
                width:auto !important; height:auto !important; min-height:0 !important; padding:0 !important; margin:0 !important;
                background:transparent !important; border:0 !important; border-radius:0 !important; outline:0 !important;
                box-shadow:none !important; backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
                color:#FFFFFF; font-size:1.5rem !important; opacity:1 !important; line-height:1 !important;
                filter:drop-shadow(0 1px 4px rgba(90,95,110,.45));
            }}
            div[class*="st-key-tierlock_"] button * {{ color:inherit !important; font-size:1.5rem !important; background:transparent !important; }}
            div[class*="st-key-tierlock_"] [data-testid="stElementContainer"], div[class*="st-key-tierlock_"] [data-testid="stButton"] {{ background:transparent !important; width:auto !important; }}
            div[class*="st-key-tierlock_"] button::after {{ display:none !important; }}
            div[class*="st-key-tierlock_"] button:hover,
            div[class*="st-key-tierlock_"] button:active {{ background:transparent !important; box-shadow:none !important; }}
            div[class*="st-key-tierlock_locked_"] button,
            div[class*="st-key-tierlock_locked_"] button:disabled,
            div[class*="st-key-tierlock_locked_"] button *,
            div[class*="st-key-tierlock_locked_"] button svg,
            div[class*="st-key-tierlock_locked_"] button svg path {{
                color:#FFFFFF !important; fill:#FFFFFF !important; stroke:#FFFFFF !important; stroke-width:.4px;
                opacity:1 !important; cursor:not-allowed !important; animation:none !important;
                filter:drop-shadow(0 1px 3px rgba(90,95,110,.45));
            }}
            /* Zero-box reset: beat every global button rule so only the bare icon shows */
            div[class*="st-key-tierlock_"] button,
            div[class*="st-key-tierlock_"] button:hover,
            div[class*="st-key-tierlock_"] button:active,
            div[class*="st-key-tierlock_"] button:focus,
            div[class*="st-key-tierlock_"] button:focus-visible,
            div[class*="st-key-tierlock_"] button:disabled,
            div[class*="st-key-tierlock_"] button[kind],
            div[class*="st-key-tierlock_"] button[kind]:hover,
            div[class*="st-key-tierlock_"] button[kind]:active,
            div[class*="st-key-tierlock_"] button[kind]:disabled,
            div[class*="st-key-tierlock_"] div.stButton > button,
            div[class*="st-key-tierlock_"] div.stButton > button[kind],
            div[class*="st-key-tierlock_"] div.stButton > button[kind]:hover,
            div[class*="st-key-tierlock_"] div.stButton > button[kind]:disabled,
            div[class*="st-key-tierlock_"] [data-testid="stButton"] button,
            div[class*="st-key-tierlock_"] [data-testid="stButton"] button:hover {{
                background:transparent !important; background-image:none !important; background-color:transparent !important;
                border:none !important; border-radius:0 !important; box-shadow:none !important; outline:none !important;
                padding:0 !important; margin:0 !important; min-width:0 !important; min-height:0 !important;
                width:auto !important; height:auto !important;
                backdrop-filter:none !important; -webkit-backdrop-filter:none !important;
            }}
            div[class*="st-key-tierlock_"] [data-testid="stElementContainer"],
            div[class*="st-key-tierlock_"] [data-testid="stButton"],
            div[class*="st-key-tierlock_"] div.stButton {{
                background:transparent !important; border:none !important; box-shadow:none !important; padding:0 !important; min-width:0 !important; min-height:0 !important; width:auto !important;
            }}
            div[class*="st-key-tierlock_"] button::before, div[class*="st-key-tierlock_"] button::after {{ display:none !important; content:none !important; }}
            /* Icon vector itself follows the button color (white -> neon green) */
            div[class*="st-key-tierlock_"] button svg,
            div[class*="st-key-tierlock_"] button svg path,
            div[class*="st-key-tierlock_"] button [data-testid="stIconMaterial"] {{
                fill:currentColor !important; color:inherit !important; background:transparent !important;
                transition:color .3s ease, fill .3s ease;
            }}
            /* Ready: padlock lines are neon green with a softly breathing glow */
            @keyframes tierlock-ready {{
                0%,100% {{ filter:drop-shadow(0 0 4px rgba(57,255,20,.55)); }}
                50% {{ filter:drop-shadow(0 0 10px rgba(57,255,20,.95)) drop-shadow(0 0 20px rgba(57,255,20,.5)); }}
            }}
            div[class*="st-key-tierlock_ready_"] button,
            div[class*="st-key-tierlock_ready_"] button *,
            div[class*="st-key-tierlock_ready_"] button svg,
            div[class*="st-key-tierlock_ready_"] button svg path {{
                color:#39FF14 !important; fill:#39FF14 !important; stroke:#39FF14 !important; stroke-width:.4px; opacity:1 !important;
            }}
            div[class*="st-key-tierlock_ready_"] button {{ animation:tierlock-ready 2.6s ease-in-out infinite !important; }}
            /* Unlocking: icon flashes neon green, then is hidden completely */
            @keyframes tierlock-unlock {{
                0% {{ color:#FFFFFF; opacity:1; transform:scale(1); display:block; }}
                35% {{ color:#39FF14; opacity:1; transform:scale(1.3); filter:drop-shadow(0 0 10px rgba(57,255,20,.95)); display:block; }}
                99% {{ color:#39FF14; opacity:0; transform:scale(1.1); display:block; }}
                100% {{ opacity:0; display:none; }}
            }}
            @keyframes tierlock-gone {{
                0%,99% {{ opacity:1; }}
                100% {{ opacity:0; visibility:hidden; display:none; }}
            }}
            div[class*="st-key-tierlock_open_"] {{ pointer-events:none; animation:tierlock-gone 1.2s linear forwards; }}
            div[class*="st-key-tierlock_open_"] button *,
            div[class*="st-key-tierlock_open_"] button svg,
            div[class*="st-key-tierlock_open_"] button svg path {{ color:#39FF14 !important; fill:#39FF14 !important; stroke:#39FF14 !important; stroke-width:.4px; }}
            div[class*="st-key-tierlock_open_"] button {{
                color:#39FF14; animation:tierlock-unlock 1.2s ease-out forwards !important; opacity:1 !important;
            }}
            </style>""",
            unsafe_allow_html=True,
        )
        with st.container(key="tier_timeline"):
            for idx, (req, title, desc) in enumerate(tiers):
                unlocked = paid_count >= req
                revealed = unlocked and req in st.session_state.open_tiers
                card_left = idx % 2 == 0
                state = "open" if revealed else ("ready" if unlocked else "locked")
                if revealed:
                    hint, hint_cls = "Unlocked ✓", "done"
                elif unlocked:
                    hint, hint_cls = "Tap the lock to reveal", "ready"
                else:
                    hint, hint_cls = f"Need {req - paid_count} more", ""
                toward = "toward-right" if card_left else "toward-left"
                label_toward = "toward-left" if card_left else "toward-right"
                body_html = (
                    f"<div class='tier-body {toward}'>"
                    f"<div class='tier-body-text{'' if revealed else ' blur'}'>{html.escape(desc)}</div>"
                    f"<div class='tier-body-hint {hint_cls}'>{hint}</div></div>"
                )
                label_html = (
                    f"<div class='tier-label {label_toward}'>"
                    f"<div class='tier-label-name{' on' if unlocked else ''}'>TIER {idx + 1}</div>"
                    f"<div class='tier-label-req'>{req} friends</div></div>"
                )
                bullet_html = f"<div class='tier-bullet{' on' if unlocked else ''}'>{idx + 1}</div>"

                left_col, mid_col, right_col = st.columns([1, 0.2, 1], vertical_alignment="center")
                with mid_col:
                    st.markdown(bullet_html, unsafe_allow_html=True)
                with (right_col if card_left else left_col):
                    st.markdown(label_html, unsafe_allow_html=True)
                with (left_col if card_left else right_col):
                    with st.container(key=f"tier_card_{state}_{req}"):
                        st.markdown(body_html, unsafe_allow_html=True)
                        # One-way: a revealed tier plays the green flash once, then the lock is removed entirely.
                        anim_pending = st.session_state.get("tier_unlock_anim", set())
                        show_lock = (not revealed) or (req in anim_pending)
                        anim_pending.discard(req)
                        if show_lock:
                            st.button(
                                ":material/lock_open:" if revealed else ":material/lock:",
                                key=f"tierlock_{state}_{req}",
                                disabled=revealed or not unlocked,
                                on_click=on_tier_lock_click,
                                args=(req,),
                                help=None if unlocked else f"Need {req - paid_count} more paid friends",
                            )

        unlocked_chips = (
            "".join(
                f"<span class='tier-chip-unlocked'>✓ {html.escape(t)}</span>"
                for t in unlocked_tiers
            )
            if unlocked_tiers
            else f"<div style='font-size:0.82rem; color:{TEXT_MUTED}; margin-top:4px;'>No tiers unlocked yet — confirm at least 2 paid friends to unlock Tier 1.</div>"
        )
        st.markdown(
            f"""
<div class="tier-summary-box">
    <div style="font-family:JetBrains Mono,monospace; font-size:0.72rem; color:{TEXT_MUTED}; text-transform:uppercase; letter-spacing:0.08em;">
        Unlocked Tiers ({len(unlocked_tiers)} / {len(tiers)})
    </div>
    <div>{unlocked_chips}</div>
</div>
""",
            unsafe_allow_html=True,
        )


def render_share_panel(
    share_url: str,
    squad_name: str,
    headliner: str,
    card_data: dict | None = None,
) -> None:
    """Copy link plus Instagram, WhatsApp and Facebook share buttons."""
    import json
    from urllib.parse import parse_qs

    invite_code = (parse_qs(urlsplit(share_url).query).get("invite") or [""])[0]
    text = f"Join my squad {squad_name} for Beach, Please! 2027 \U0001F525 Top headliner: {headliner}"
    u, t = quote(share_url, safe=""), quote(text, safe="")
    if card_data:
        card_json = json.dumps(card_data).replace('<', '\\u003c')
        link_html = '<button id="wa" style="--c:#25D366">WhatsApp</button><button id="fb" style="--c:#1877F2">Facebook</button>'
        download_html = '<div class="row"><button id="dl" style="--c:#39FF14">&#x2B07; Download card as PNG</button></div>'
        card_script = f"""
const CARD = {card_json};
function fallbackCard() {{
  const c=document.createElement('canvas'); c.width=CARD.w; c.height=CARD.h; const x=c.getContext('2d');
  x.fillStyle='#070A0E'; x.fillRect(0,0,c.width,c.height); x.fillStyle=CARD.accent; x.textAlign='center';
  x.font='800 120px Arial'; x.fillText('SQ▲D!',c.width/2,c.height/2-60); x.font='32px Arial'; x.fillText(CARD.display_url,c.width/2,c.height/2+40);
  return new Promise(r=>c.toBlob(r,'image/png'));
}}
function setCard(blob) {{
  if(!blob) return;
  window.__sqadCardBlob=blob;
  window.__sqadCardFile=new File([blob],'sqad-vibe-card.png',{{type:'image/png'}});
}}
function loadH2I() {{
  const P=window.parent, d=P.document;
  if(P.htmlToImage) return Promise.resolve(P.htmlToImage);
  return new Promise((res,rej)=>{{
    const sc=d.createElement('script'); sc.src='https://cdn.jsdelivr.net/npm/html-to-image@1.11.11/dist/html-to-image.min.js';
    sc.onload=()=>res(P.htmlToImage); sc.onerror=rej; d.head.appendChild(sc);
  }});
}}
function captureCard(attempt=0) {{
  const el=window.parent.document.getElementById('sqad-vibe-card');
  if(!el) {{
    if(attempt>=10) return Promise.reject(new Error('card not found'));
    return new Promise(r=>setTimeout(r,100)).then(()=>captureCard(attempt+1));
  }}
  const pr=Math.min(4,Math.max(1,CARD.w/(el.getBoundingClientRect().width||CARD.w)));
  return loadH2I().then(h=>h.toBlob(el,{{pixelRatio:pr,cacheBust:true}}));
}}
window.__sqadCardBlob=null; window.__sqadCardFile=null;
(function() {{
  let done=false;
  const real=captureCard().then(b=>{{ if(!b) throw new Error('empty'); setCard(b); done=true; }});
  real.catch(()=>{{}});
  window.__sqadCardReady=Promise.race([real,new Promise(r=>setTimeout(r,1000))]).then(()=>{{
    if(!done) return fallbackCard().then(b=>{{ if(!done) setCard(b); }});
  }}).catch(()=>fallbackCard().then(setCard));
}})();
function copyCardImage(blob) {{
  try {{
    if(!navigator.clipboard || !navigator.clipboard.write || !window.ClipboardItem) throw new Error('Image clipboard unavailable');
    return navigator.clipboard.write([new ClipboardItem({{'image/png':blob}})]).then(()=>true);
  }} catch(e) {{ return Promise.reject(e); }}
}}
function fallbackCopyAndToast(clipboardWrite) {{
  clipboardWrite.then(()=>say('Vibe Card copied to clipboard — press Ctrl+V to paste!')).catch(()=>{{
    copy().then(ok=>say(ok?'Invite link copied — image clipboard unavailable.':'Clipboard access was blocked.'));
  }});
}}
function shareCard(kind) {{
  const file=window.__sqadCardFile, blob=window.__sqadCardBlob;
  if(!file || !blob) {{ say('Vibe Card image is still preparing — try again in a moment.'); return; }}
  let nativeShare=false;
  try {{ nativeShare=!!(navigator.share && navigator.canShare && navigator.canShare({{files:[file]}})); }} catch(e) {{}}
  if(nativeShare) {{
    try {{
      navigator.share({{files:[file],title:'SQ▲D!',text:URL_}}).catch(()=>{{}});
      return;
    }} catch(e) {{ nativeShare=false; }}
  }}
  fallbackCopyAndToast(copyCardImage(blob));
  if(kind==='ig') {{ window.open('https://www.instagram.com/','_blank','noopener'); }}
  else if(kind==='wa') {{ window.open('https://wa.me/?text='+encodeURIComponent('Join my Beach, Please! 2027 squad: '+URL_),'_blank','noopener'); }}
  else if(kind==='fb') {{ window.open('https://www.facebook.com/sharer/sharer.php?u='+encodeURIComponent(URL_),'_blank','noopener'); }}
}}
document.getElementById('dl').onclick=()=>{{
  say('Preparing PNG...');
  (window.__sqadCardReady||Promise.resolve()).then(()=>{{
    const b=window.__sqadCardBlob;
    if(!b) {{ say('Card image is not ready - try again.'); return; }}
    const a=document.createElement('a'); a.href=URL.createObjectURL(b); a.download=CARD.file;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(()=>URL.revokeObjectURL(a.href),5000); say('Card downloaded \u2713');
  }});
}};
document.getElementById('ig').onclick=()=>shareCard('ig');
document.getElementById('wa').onclick=()=>shareCard('wa');
document.getElementById('fb').onclick=()=>shareCard('fb');
"""
    else:
        links = [
            ("WhatsApp", f"https://wa.me/?text={quote(text + ' ' + share_url, safe='')}", "#25D366"),
            ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u={u}", "#1877F2"),
        ]
        link_html = "".join(
            f'<a class="soc" style="--c:{color}" href="{html.escape(href, quote=True)}" target="_blank" rel="noopener noreferrer">{name}</a>'
            for name, href, color in links
        )
        card_script = ""
        download_html = ""
    page = f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Permanent+Marker&display=swap');
  html, body {{ margin:0; font-family:Inter,Arial,sans-serif; overflow:hidden; background:transparent; }}
  .row {{ display:flex; flex-wrap:nowrap; justify-content:center; align-items:center; gap:8px; margin-top:4px; }}
  button, a.soc {{ cursor:pointer; text-decoration:none; font-weight:700; font-size:0.8rem; border-radius:999px; white-space:nowrap;
    padding:6px 12px; border:1px solid rgba(255,255,255,.22); color:#fff; background:rgba(255,255,255,.07);
    transition:transform .25s cubic-bezier(.22,1,.36,1), background .25s, border-color .25s, color .25s; }}
  button:hover, a.soc:hover {{ transform:translateY(-2px) scale(1.04); border-color:var(--c,#fff); color:var(--c,#fff); }}
  button:active, a.soc:active {{ transform:scale(.95); background:#39FF14; color:#04130A; border-color:#39FF14; }}
  #msg {{ color:#39FF14; font-size:12px; height:16px; margin-top:8px; text-align:center; }}
  .url {{ margin-top:10px; padding:8px 10px; border:1px dashed rgba(240,0,212,.45); border-radius:10px; color:#F000D4;
    font-family:monospace; font-size:12px; word-break:break-all; background:rgba(0,0,0,.35); }}
</style>
<div class="row">
  <button id="copy">&#x1F517; Copy link</button>
  <button id="ig" style="--c:#E1306C">Instagram</button>
  {link_html}
</div>
{download_html}
<div id="msg"></div>
<script>
const FALLBACK_URL = {json.dumps(share_url).replace('<', '\\u003c')}, INVITE_CODE = {json.dumps(invite_code).replace('<', '\\u003c')};
function liveUrl() {{
  if (!INVITE_CODE) return FALLBACK_URL;
  try {{
    const L = window.parent.location;
    if (L && L.origin && L.origin !== 'null') return L.origin + L.pathname + '?invite=' + encodeURIComponent(INVITE_CODE);
  }} catch (e) {{}}
  return FALLBACK_URL;
}}
const URL_ = liveUrl(), TEXT = {json.dumps(text).replace('<', '\\u003c')};
const msg = document.getElementById('msg');
const say = m => {{ msg.textContent = m; setTimeout(() => msg.textContent = '', 2600); }};
async function copy() {{
  try {{ await navigator.clipboard.writeText(URL_); return true; }} catch (e) {{}}
  const ta = document.createElement('textarea'); ta.value = URL_; document.body.appendChild(ta); ta.select();
  let ok = false; try {{ ok = document.execCommand('copy'); }} catch (e) {{}} ta.remove(); return ok;
}}
document.getElementById('copy').onclick = async () => say(await copy() ? 'Link copied!' : 'Copy failed - select the link below');
document.getElementById('ig').onclick = async () => {{
  await copy(); say('Link copied - paste it in your Instagram story/bio \u2713');
  window.open('https://www.instagram.com/', '_blank', 'noopener');
}};
{card_script}
</script>
"""
    st.iframe(page, height=120 if card_data else 56)


CARD_FORMATS = {
    "Story 9:16": {"ratio": "9 / 16", "w": 1080, "h": 1920, "compact": False, "file": "story"},
    "Post 1:1": {"ratio": "1 / 1", "w": 1080, "h": 1080, "compact": True, "file": "post"},
}
CARD_THEMES = {
    "Neon Pink": {"accent": "#F000D4", "accent2": "#FAD52F", "glow_a": "250,213,47", "glow_b": "240,0,212"},
    "Beach Sun": {"accent": "#FAD52F", "accent2": "#FF8A00", "glow_a": "255,138,0", "glow_b": "250,213,47"},
    "Ocean": {"accent": "#22D3EE", "accent2": "#FAD52F", "glow_a": "250,213,47", "glow_b": "34,211,238"},
    "Lime": {"accent": "#39FF14", "accent2": "#F000D4", "glow_a": "240,0,212", "glow_b": "57,255,20"},
}


def flatten_html(markup: str) -> str:
    """Strip indentation and blank lines so Markdown never treats HTML as a code block."""
    return "\n".join(line.strip() for line in markup.splitlines() if line.strip())


def generate_vibe_invite() -> None:
    """Button callback: runs before the rerun so the card shows the new link."""
    st.session_state.vibe_invite_token = create_general_invite(st.session_state.squad_id)


def render_vibe_card_tab(festival: str, meta: dict, stats: dict) -> None:
    """Render Tab 2: Shareable SQ▲D! Wrapped card and artist overlap analytics."""
    st.markdown("### Squad Vibe Card (Shareable Story)")
    st.caption(
        "Auto-generated festival pass featuring your squad's top artists."
    )
    fmt_col, theme_col = st.columns(2)
    with fmt_col:
        fmt_name = st.segmented_control(
            "Card format", list(CARD_FORMATS), default="Story 9:16", key="vibe_card_format", label_visibility="collapsed"
        ) or "Story 9:16"
    with theme_col:
        theme_name = st.segmented_control(
            "Card colors", list(CARD_THEMES), default="Neon Pink", key="vibe_card_theme", label_visibility="collapsed"
        ) or "Neon Pink"
    fmt, theme = CARD_FORMATS[fmt_name], CARD_THEMES[theme_name]
    accent, accent2 = theme["accent"], theme["accent2"]
    compact = fmt["compact"]

    safe_squad = html.escape(st.session_state.squad_name.strip().upper() or "UNNAMED SQUAD")
    slug = st.session_state.squad_name.strip().lower().replace(" ", "-") or "squad"
    top_artist = stats["top_artist"]
    compat_score = stats["compat_score"]
    card_members = [
        {
            "name": member.get("name", "Squad member"),
            "tag": ", ".join(member.get("artists", [])[:2]) or ("CONFIRMED" if member.get("paid") else "RESERVED"),
        }
        for member in st.session_state.get("members", [])
    ]
    preview_tags_html = "".join(
        f"<div style='display:inline-flex; justify-content:center; align-items:center; gap:8px; max-width:100%; margin:4px auto; padding:7px 12px; border-radius:999px; background:rgba(255,255,255,.06); color:#F8FAFC; font-size:.8rem;'><span style='color:{accent};'>●</span>{html.escape(member['name'])} · {html.escape(member['tag'])}</div>"
        for member in card_members[:6]
    ) or "<div style='color:#94A3B8; font-size:.8rem;'>Invite members to build your squad vibe tags.</div>"
    tier_progress_pct = min(100, max(0, int(stats["paid_count"] / 6 * 100)))
    card_invite_token = st.session_state.get("vibe_invite_token")
    card_link = make_invite_link(card_invite_token) if card_invite_token else ""
    card_link_text = html.escape(card_link) if card_link else f"sqad.app/{html.escape(slug.replace('-', ''))}"

    if compact:
        lay = {"pad": "20px 22px", "logo": 52, "pill": "6px 12px", "pill_fs": "1rem", "score": "3.2rem",
               "score_m": "4px 0 2px", "vibe_m": "6px auto 0", "vibe_fs": "0.7rem", "hr_m": "0 0 8px",
               "h3_fs": "1.15rem", "h3_m": "2px 0 0", "box_pad": "6px 8px", "link_fs": "0.58rem" if card_link else "0.72rem",
               "g1_gap": "6px"}
    else:
        lay = {"pad": "32px 24px", "logo": 96, "pill": "9px 14px", "pill_fs": "1.15rem", "score": "4.2rem",
               "score_m": "8px 0 4px", "vibe_m": "12px auto 0", "vibe_fs": "0.75rem", "hr_m": "0 0 14px",
               "h3_fs": "1.45rem", "h3_m": "6px 0 0", "box_pad": "10px", "link_fs": "0.62rem" if card_link else "0.78rem",
               "g1_gap": "14px"}
    mono = "font-family:JetBrains Mono,monospace;"
    extra_html = f"""
<div style="text-align:center;">
<div style="{mono} font-size:0.72rem; color:{TEXT_MUTED}; letter-spacing:0.1em;">YOUR SQUAD VIBE TAGS</div>
<div style="display:flex; flex-direction:column; align-items:center; margin-top:8px;">{preview_tags_html}</div>
</div>
<div style="text-align:center;">
<div style="{mono} font-size:0.72rem; color:{TEXT_MUTED}; letter-spacing:0.1em;">TIER PROGRESS</div>
<div style="height:8px; margin:10px 0 8px; background:#202532; border-radius:999px; overflow:hidden;">
<div style="width:{tier_progress_pct}%; height:100%; background:linear-gradient(90deg, {accent}, #39FF14, {accent2});"></div>
</div>
<div style="{mono} font-size:0.78rem; color:#F8FAFC;">{stats['paid_count']} / 6 PAID MEMBERS</div>
<div style="display:flex; justify-content:center; flex-wrap:wrap; gap:8px; margin-top:8px; color:{accent2}; {mono} font-size:0.68rem;">TIER 1 <span>•</span> TIER 2 <span>•</span> TIER 3</div>
</div>
"""
    poster_style = (
        f"aspect-ratio:{fmt['ratio']}; display:flex; flex-direction:column; justify-content:space-between; gap:6px; "
        f"overflow:hidden; box-sizing:border-box; padding:{lay['pad']}; border-color:{accent}; "
        f"background:radial-gradient(circle at 80% 15%, rgba({theme['glow_a']},.16), transparent 40%), "
        f"radial-gradient(circle at 15% 85%, rgba({theme['glow_b']},.22), transparent 48%), "
        f"linear-gradient(155deg, #070A0E 0%, #190D18 52%, #070A0E 100%); "
        f"box-shadow:0 0 42px rgba({theme['glow_b']},.20), 0 16px 40px rgba(0,0,0,.65);"
    )

    col_preview, col_info = st.columns([1, 1.25], gap="large")
    with col_preview:
        st.markdown(
            flatten_html(f"""
<div class="wrapped-poster{' fmt-post' if compact else ''}" id="sqad-vibe-card" style="{poster_style}">
<div style="display:flex; flex-direction:column; gap:{lay['g1_gap']};">
<div style="display:flex; justify-content:space-between; {mono} font-size:0.70rem; color:{TEXT_MUTED}; letter-spacing:0.12em;">
<span>{html.escape(festival)}</span>
<span>PASS #2027</span>
</div>
<div style="display:flex; justify-content:center; align-items:center; width:100%;">{brand_logo(lay['logo'])}</div>
<div style="background:{accent}; color:#050608; font-family:'Space Grotesk',sans-serif; font-weight:800; padding:{lay['pill']}; border-radius:10px; font-size:{lay['pill_fs']}; letter-spacing:0.04em;">{safe_squad}</div>
</div>
<div>
<div class="wrapped-score" style="font-size:{lay['score']}; margin:{lay['score_m']}; color:{accent2}; text-shadow:0 0 24px rgba({theme['glow_a']},.35);">{compat_score}%</div>
<div style="{mono} font-size:0.78rem; letter-spacing:0.14em; color:#E2E8F0; font-weight:700;">MOSHPIT COMPATIBILITY</div>
<div style="margin:{lay['vibe_m']}; display:inline-block; background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.12); border-radius:999px; padding:4px 12px; font-size:{lay['vibe_fs']}; color:{accent2}; {mono}">DNA: {meta['vibe']}</div>
</div>
<div>
<hr style="border:none; border-top:1px solid rgba(255,255,255,0.12); margin:{lay['hr_m']};">
<div style="{mono} font-size:0.72rem; color:{TEXT_MUTED}; letter-spacing:0.1em;">YOUR SHARED HEADLINER</div>
<h3 style="margin:{lay['h3_m']}; padding:0; font-size:{lay['h3_fs']}; line-height:1.2; color:{accent} !important;">🔥 {html.escape(top_artist.upper())} 🔥</h3>
</div>
{"" if compact else extra_html}
<div>
<div style="{mono} font-size:0.76rem; font-weight:700; color:#F8FAFC; margin-bottom:6px;">JOIN THE SQUAD</div>
<div style="background:rgba(0,0,0,0.45); border:1px dashed {accent}66; border-radius:10px; padding:{lay['box_pad']}; {mono} font-size:{lay['link_fs']}; line-height:1.3; color:{accent}; word-break:break-all; overflow-wrap:anywhere;">{card_link_text}</div>
</div>
</div>
"""),
            unsafe_allow_html=True,
        )

    with col_info:
        sorted_artists = sorted(
            stats["artist_counts"].items(), key=lambda item: item[1], reverse=True
        )[:5]
        max_votes = max((count for _, count in sorted_artists), default=1)

        bars_html = ""
        for artist, count in sorted_artists:
            pct = int((count / max_votes) * 100)
            bars_html += f"""
<div style="margin-bottom:10px;">
    <div style="display:flex; justify-content:space-between; font-size:0.86rem; margin-bottom:4px;">
        <span style="font-weight:600; color:#F8FAFC;">{html.escape(artist)}</span>
        <span style="font-family:JetBrains Mono,monospace; color:{accent}; font-size:0.78rem;">{count} member{'s' if count > 1 else ''}</span>
    </div>
    <div style="height:8px; background:#1B222C; border-radius:999px; overflow:hidden;">
        <div style="width:{pct}%; height:100%; background:linear-gradient(90deg, {accent}, {accent2}); border-radius:999px;"></div>
    </div>
</div>
"""

        st.markdown(
            f"""
<div class="squad-card">
    <span class="badge" style="background-color:{accent}; color:#050608;">LINEUP OVERLAP</span>
    <h3 style="margin:10px 0 12px 0;">Squad Taste Breakdown</h3>
    {bars_html}
</div>
""",
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
<div class="squad-card">
    <span class="badge yellow-badge">VIRAL LOOP</span>
    <h3 style="margin:10px 0 6px 0;">Why It Converts Friends</h3>
    <p style="color:#CBD5E1; font-size:0.92rem; line-height:1.55; margin-bottom:0;">
        Tap <b>Generate Unique Invite Link</b> to put your join link on the card.<br>
        <b>Copy link</b> copies it. <b>Instagram</b>, <b>WhatsApp</b> and <b>Facebook</b> share the card with your link.
    </p>
</div>
""",
            unsafe_allow_html=True,
        )

        st.button("📲 Generate Unique Invite Link", key="vibe_generate_invite_btn", on_click=generate_vibe_invite)

        if st.session_state.vibe_invite_token:
            st.session_state.invite_link = make_invite_link(st.session_state.vibe_invite_token)
            st.caption("Share this link with friends so they can join your squad with a valid ticket code.")
            squad_code = str(st.session_state.get("squad_id") or "SQAD2027").replace("-", "").upper()[:8]
            render_share_panel(
                st.session_state.invite_link,
                st.session_state.squad_name.strip() or "my squad",
                top_artist,
                card_data={
                    "squad": st.session_state.squad_name.strip().upper() or "YOUR SQUAD",
                    "code": squad_code,
                    "compat": compat_score,
                    "vibe": meta["vibe"],
                    "members": card_members,
                    "paid": stats["paid_count"],
                    "url": st.session_state.invite_link,
                    "festival": festival,
                    "headliner": top_artist.upper(),
                    "display_url": st.session_state.invite_link,
                    "w": fmt["w"],
                    "h": fmt["h"],
                    "file": f"sqad-vibe-card-{fmt['file']}.png",
                    "accent": accent,
                },
            )
        else:
            st.session_state.invite_link = ""


def render_mystery_drops_tab(stats: dict) -> None:
    """Render Tab 3: In-festival geo-quests and squad-size mystery drops."""
    paid_count = stats["paid_count"]
    st.markdown("### In-Festival Mystery Drops & Secret Quests")
    st.markdown(
        f"Squad Status: <span class='badge green-badge'>{paid_count} CONFIRMED MEMBERS</span> &nbsp; "
        "<span style='color:#94A3B8; font-size:0.92rem;'>Larger squads unlock hidden zones and flash drops across festival grounds.</span>",
        unsafe_allow_html=True,
    )
    st.write("")

    drops = [
        {
            "id": "hydration",
            "req": 2,
            "tag": "HYDRATION · 22:00–00:00",
            "title": "⚡ SECRET HYDRATION POINT",
            "desc": "Next to Secondary Stage. Free chilled water + instant powerbank swap for the whole squad.",
            "code": "SQAD-HYDRO-26",
        },
        {
            "id": "bar",
            "req": 4,
            "tag": "FLASH DROP · 23:30 (15 MIN)",
            "title": "🍹 POP-UP BAR 1+1",
            "desc": "Secret QR code pushed via push notification. 15 minutes to reach East Bar for 1+1 on any drink.",
            "code": "SQAD-BAR11-EAST",
        },
        {
            "id": "secret_set",
            "req": 6,
            "tag": "VIP ACCESS · SURPRISE SET",
            "title": "🎤 SECRET SET ACCESS",
            "desc": "Backstage / elevated deck access for a surprise headliner announced 20 minutes before doors.",
            "code": "SQAD-STAGE-VIP6",
        },
    ]

    cols = st.columns(3, gap="medium")
    for col, drop in zip(cols, drops):
        unlocked = paid_count >= drop["req"]
        card_cls = "squad-card squad-card-neon" if unlocked else "squad-card"
        badge = (
            f"<span class='badge green-badge'>UNLOCKED ({drop['req']}+ MEMBERS)</span>"
            if unlocked
            else f"<span class='badge yellow-badge'>REQUIRES {drop['req']} MEMBERS</span>"
        )
        opacity = "1" if unlocked else "0.72"

        with col:
            st.markdown(
                f"""
<div class="{card_cls}" style="opacity:{opacity}; min-height:225px; display:flex; flex-direction:column; justify-content:space-between;">
    <div>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:10px;">
            {badge}
        </div>
        <div style="font-family:JetBrains Mono,monospace; font-size:0.72rem; color:{TEXT_MUTED}; letter-spacing:0.08em;">
            {drop['tag']}
        </div>
        <h3 style="margin:6px 0 8px 0; font-size:1.18rem; color:{ACCENT_COLOR if unlocked else '#F8FAFC'};">{drop['title']}</h3>
        <p style="color:#CBD5E1; font-size:0.90rem; line-height:1.5;">{drop['desc']}</p>
    </div>
        <div style="font-family:JetBrains Mono,monospace; font-size:0.76rem; color:{ACCENT_COLOR if unlocked else TEXT_MUTED}; border-top:1px solid {BORDER_SUBTLE}; padding-top:10px;">
        {'● PASS READY TO CLAIM' if unlocked else f'○ {drop["req"] - paid_count} MORE MEMBER(S) NEEDED'}
    </div>
</div>
""",
                unsafe_allow_html=True,
            )
            if unlocked:
                if st.button("Reveal QR Pass", key=f"drop_{drop['id']}", type="secondary"):
                    st.session_state.revealed_drop = drop["code"]

    if st.session_state.revealed_drop:
        st.markdown(
            f"""
<div class="squad-card squad-card-gold" style="margin-top:8px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
    <div>
        <span class="badge yellow-badge">ACTIVE QUEST PASS</span>
        <div style="font-weight:700; font-size:1.05rem; margin-top:6px;">Show this code to festival staff at the drop point:</div>
    </div>
    <div style="font-family:JetBrains Mono,monospace; font-size:1.35rem; font-weight:800; color:{NEON_YELLOW}; background:#050608; padding:10px 18px; border-radius:10px; border:1px solid {NEON_YELLOW};">
        {st.session_state.revealed_drop}
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown(
        "<div style='margin:28px 0 12px; font:700 .72rem JetBrains Mono,monospace; letter-spacing:.12em; color:#94A3B8;'>MORE MYSTERY DROPS · UNLOCKING LATER</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        """<style>
        div[class*="st-key-future_drop_card_"] { position:relative; min-height:170px; padding:16px 18px; overflow:hidden; background:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.09 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"),linear-gradient(155deg,#2A2D33 0%,#1B1D22 55%,#141519 100%); border:1px solid #3A3D44; border-top-color:#565A63; border-bottom-color:#0B0C0E; border-radius:12px; backdrop-filter:none; -webkit-backdrop-filter:none; box-shadow:inset 0 1px 0 rgba(255,255,255,.10),inset 0 -2px 0 rgba(0,0,0,.45),0 3px 0 #0A0B0D,0 16px 30px rgba(0,0,0,.55); }
        div[class*="st-key-future_drop_card_"] [data-testid="stElementContainer"]:has(button) *, div[class*="st-key-future_drop_card_"] [data-testid="stElementContainer"]:has(button) { border:0 !important; outline:0 !important; box-shadow:none !important; background:transparent !important; }
        div[class*="st-key-future_drop_card_"] [data-testid="stElementContainer"]:has(button) { position:absolute !important; left:50% !important; top:50% !important; transform:translate(-50%,-50%) !important; z-index:5; width:auto !important; margin:0 !important; background:transparent !important; }
        div[class*="st-key-future_drop_card_"] [data-testid="stButton"], div[class*="st-key-future_drop_card_"] div.stButton { background:transparent !important; width:auto !important; margin:0 !important; padding:0 !important; display:flex; align-items:center; justify-content:center; }
        div[class*="st-key-future_drop_card_"] div.stButton > button, div[class*="st-key-future_drop_card_"] div.stButton > button:disabled, div[class*="st-key-future_drop_card_"] div.stButton > button:hover { width:auto !important; height:auto !important; min-height:0 !important; min-width:0 !important; padding:0 !important; margin:0 !important; border:0 !important; border-radius:0 !important; background:transparent !important; box-shadow:none !important; backdrop-filter:none !important; -webkit-backdrop-filter:none !important; color:#FFFFFF !important; opacity:1 !important; cursor:not-allowed !important; line-height:1 !important; filter:drop-shadow(0 2px 8px rgba(0,0,0,.65)); }
        div[class*="st-key-future_drop_card_"] div.stButton > button::before, div[class*="st-key-future_drop_card_"] div.stButton > button::after { display:none !important; content:none !important; }
        div[class*="st-key-future_drop_card_"] div.stButton > button *, div[class*="st-key-future_drop_card_"] div.stButton > button [data-testid="stIconMaterial"] { font-size:3.5rem !important; width:3.5rem !important; height:3.5rem !important; line-height:1 !important; color:#FFFFFF !important; background:transparent !important; }
        </style>""",
        unsafe_allow_html=True,
    )
    future_drops = [
        ("DROP 04", "HIDDEN AFTERPARTY LOCATION", "A secret late-night spot is waiting for your squad."),
        ("DROP 05", "SQUAD SURPRISE", "Unlock a special festival moment together."),
        ("DROP 06", "THE FINAL SECRET", "One last surprise will be revealed at the right time."),
    ]
    future_cols = st.columns(3, gap="medium")
    for index, (col, (drop_label, hidden_title, hidden_desc)) in enumerate(zip(future_cols, future_drops), start=4):
        with col:
            with st.container(key=f"future_drop_card_{index}"):
                st.markdown(
                    f"""
  <div style="font:700 .66rem 'JetBrains Mono',monospace; letter-spacing:.12em; color:#94A3B8;">{drop_label} · CLASSIFIED</div>
  <div style="margin-top:14px; filter:blur(5px); user-select:none;">
    <div style="font:800 1rem 'Space Grotesk',sans-serif; color:#E2E8F0;">{hidden_title}</div>
    <div style="margin-top:8px; font:500 .82rem 'Outfit','Space Grotesk',sans-serif; line-height:1.4; color:#CBD5E1;">{hidden_desc}</div>
  </div>
""",
                    unsafe_allow_html=True,
                )
                st.button(":material/lock:", key=f"future_drop_lock_{index}", disabled=True)

@st.cache_data(show_spinner=False, max_entries=24)
def build_memory_collage_html(media_files) -> str:
    """Build one responsive grid mixing photos and videos in upload order."""
    tiles = []
    for item in media_files:
        uploader_name = html.escape(str(item.get("uploaded_by") or "Squad member"))
        mime = str(item.get("type", ""))
        try:
            if mime.startswith("video/"):
                encoded = base64.b64encode(item["data"]).decode("ascii")
                media = (
                    f'<video src="data:{html.escape(mime, quote=True)};base64,{encoded}" muted loop playsinline autoplay '
                    f'preload="metadata" style="width:100%; height:100%; object-fit:cover; display:block;"></video>'
                    f'<div class="vbadge">&#9654; VIDEO</div>'
                )
            elif mime.startswith("image/"):
                with Image.open(io.BytesIO(item["data"])) as source:
                    photo = ImageOps.exif_transpose(source).convert("RGB")
                    photo.thumbnail((900, 900), Image.Resampling.LANCZOS)
                    buffer = io.BytesIO()
                    photo.save(buffer, format="JPEG", quality=82, optimize=True)
                encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
                media = (
                    f'<img src="data:image/jpeg;base64,{encoded}" alt="Squad memory" '
                    f'style="width:100%; height:100%; object-fit:cover; display:block;">'
                )
            else:
                continue
        except Exception:
            continue
        tiles.append(f'<div class="tile">{media}<div class="credit">{uploader_name}</div></div>')
    if not tiles:
        return ""
    return f"""<style>
        .collage {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(160px, 1fr)); gap:10px; }}
        .collage .tile {{ position:relative; aspect-ratio:1/1; overflow:hidden; border-radius:14px; background:#080a0f;
                          border:1px solid rgba(255,255,255,.12); }}
        .collage .credit {{ position:absolute; left:8px; bottom:8px; padding:4px 8px; border-radius:8px; background:rgba(0,0,0,.62);
                            color:#fff; font-size:12px; font-weight:700; font-family:Arial,sans-serif; }}
        .collage .vbadge {{ position:absolute; right:8px; top:8px; padding:3px 8px; border-radius:99px; background:rgba(240,0,212,.85);
                            color:#fff; font-size:10px; font-weight:800; font-family:Arial,sans-serif; letter-spacing:.05em; }}
    </style>
    <div class="collage">{''.join(tiles)}</div>"""


RECAP_W, RECAP_H, RECAP_FPS = 1280, 720, 30
RECAP_PHOTO_SECS, RECAP_VIDEO_SECS, RECAP_FADE, RECAP_MAX_ITEMS = 2.5, 3.5, 0.5, 12
RECAP_WATERMARK = "SQ\u25BCD! \u2022 BEACH, PLEASE! 2027"


def find_ffmpeg() -> str | None:
    """System ffmpeg first, then the binary bundled with imageio-ffmpeg."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def _watermark_png(path: str) -> None:
    from PIL import ImageDraw, ImageFont
    layer = Image.new("RGBA", (RECAP_W, RECAP_H), (0, 0, 0, 0))
    font = ImageFont.load_default()
    for candidate in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ):
        try:
            font = ImageFont.truetype(candidate, 26)
            break
        except Exception:
            continue
    draw = ImageDraw.Draw(layer)
    box = draw.textbbox((0, 0), RECAP_WATERMARK, font=font)
    x, y = RECAP_W - (box[2] - box[0]) - 28, RECAP_H - (box[3] - box[1]) - 28
    draw.text((x + 2, y + 2), RECAP_WATERMARK, font=font, fill=(0, 0, 0, 150))
    draw.text((x, y), RECAP_WATERMARK, font=font, fill=(255, 255, 255, 170))
    layer.save(path)


@st.cache_data(show_spinner="Stitching your squad recap video...", max_entries=4)
def build_recap_video(items: tuple) -> bytes | None:
    """Stitch (mime, bytes) photos/videos into one 1280x720 30fps H.264 mp4 with crossfades + watermark."""
    ffmpeg = find_ffmpeg()
    if not ffmpeg or not items:
        return None
    try:
        with tempfile.TemporaryDirectory() as tmp:
            segs: list[tuple[str, float]] = []

            def run(cmd, timeout=180):
                return subprocess.run(cmd, capture_output=True, timeout=timeout, text=True, errors="ignore")

            for i, (mime, data) in enumerate(items[:RECAP_MAX_ITEMS]):
                out = os.path.join(tmp, f"seg{i}.mp4")
                if mime.startswith("image/"):
                    src = os.path.join(tmp, f"in{i}.jpg")
                    with Image.open(io.BytesIO(data)) as im:
                        im = ImageOps.exif_transpose(im).convert("RGB")
                        im = ImageOps.fit(im, (RECAP_W * 2, RECAP_H * 2), Image.Resampling.LANCZOS)
                        im.save(src, quality=90)
                    frames = int(RECAP_PHOTO_SECS * RECAP_FPS)
                    zoom_in = i % 2 == 0
                    z = "min(zoom+0.0007,1.12)" if zoom_in else "if(eq(on,0),1.12,max(zoom-0.0007,1.0))"
                    x = "iw/2-(iw/zoom/2)" if zoom_in else f"(iw-iw/zoom)*on/{frames}"
                    cmd = [ffmpeg, "-y", "-loop", "1", "-i", src, "-vf",
                           f"zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={frames}:s={RECAP_W}x{RECAP_H}:fps={RECAP_FPS},format=yuv420p",
                           "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-an", out]
                elif mime.startswith("video/"):
                    src = os.path.join(tmp, f"in{i}.mp4")
                    with open(src, "wb") as fh:
                        fh.write(data)
                    cmd = [ffmpeg, "-y", "-i", src, "-t", str(RECAP_VIDEO_SECS), "-vf",
                           f"scale={RECAP_W}:{RECAP_H}:force_original_aspect_ratio=increase,crop={RECAP_W}:{RECAP_H},setsar=1,fps={RECAP_FPS},format=yuv420p",
                           "-c:v", "libx264", "-preset", "veryfast", "-an", out]
                else:
                    continue
                if run(cmd).returncode != 0 or not os.path.exists(out):
                    continue
                info = run([ffmpeg, "-i", out]).stderr
                m = _re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", info)
                dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
                if dur > RECAP_FADE * 2:
                    segs.append((out, dur))
            if not segs:
                return None

            wm = os.path.join(tmp, "wm.png")
            _watermark_png(wm)
            final = os.path.join(tmp, "recap.mp4")
            cmd = [ffmpeg, "-y"]
            for path, _ in segs:
                cmd += ["-i", path]
            cmd += ["-loop", "1", "-i", wm]
            wm_idx = len(segs)
            parts, last, elapsed = [], "[0:v]", segs[0][1]
            for k in range(1, len(segs)):
                offset = elapsed - RECAP_FADE
                parts.append(f"{last}[{k}:v]xfade=transition=fade:duration={RECAP_FADE}:offset={offset:.3f}[x{k}]")
                last, elapsed = f"[x{k}]", offset + segs[k][1]
            parts.append(f"{last}[{wm_idx}:v]overlay=0:0:shortest=1,format=yuv420p[v]")
            cmd += ["-filter_complex", ";".join(parts), "-map", "[v]", "-t", f"{elapsed:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-r", str(RECAP_FPS),
                    "-movflags", "+faststart", "-an", final]
            if run(cmd, timeout=300).returncode != 0 or not os.path.exists(final):
                return None
            with open(final, "rb") as fh:
                return fh.read()
    except Exception:
        return None


def build_recap_canvas_html(media_files) -> str:
    """Browser fallback (no ffmpeg): canvas + MediaRecorder assembles the recap client-side."""
    import json
    items = []
    for item in media_files[:RECAP_MAX_ITEMS]:
        mime = str(item.get("type", ""))
        try:
            if mime.startswith("image/"):
                with Image.open(io.BytesIO(item["data"])) as im:
                    im = ImageOps.exif_transpose(im).convert("RGB")
                    im.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
                    buf = io.BytesIO()
                    im.save(buf, format="JPEG", quality=80)
                items.append({"k": "i", "u": "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")})
            elif mime.startswith("video/"):
                items.append({"k": "v", "u": f"data:{mime};base64," + base64.b64encode(item["data"]).decode("ascii")})
        except Exception:
            continue
    if not items:
        return ""
    data = json.dumps(items).replace("<", "\\u003c")
    wm = json.dumps(RECAP_WATERMARK)
    return f"""
<style>body{{margin:0;font-family:Arial,sans-serif;background:transparent;color:#fff}}
video{{width:100%;border-radius:14px;display:block;background:#080a0f}}
a{{display:inline-block;margin-top:8px;padding:8px 14px;border-radius:999px;background:#F000D4;color:#fff;font-weight:700;text-decoration:none}}
#st{{font-size:13px;margin:6px 0}}</style>
<canvas id="c" width="{RECAP_W}" height="{RECAP_H}" style="display:none"></canvas>
<div id="st">Assembling recap in your browser...</div><div id="out"></div>
<script>
const W={RECAP_W},H={RECAP_H},ITEMS={data},WM={wm},PH={RECAP_PHOTO_SECS},VD={RECAP_VIDEO_SECS},FD={RECAP_FADE};
const cv=document.getElementById('c'),g=cv.getContext('2d');
function cover(el,w,h,t,zoom){{const s=Math.max(W/w,H/h)*zoom;g.drawImage(el,(W-w*s)/2,(H-h*s)/2,w*s,h*s);}}
function load(it){{return new Promise(r=>{{
  if(it.k==='i'){{const i=new Image();i.onload=()=>r({{el:i,w:i.width,h:i.height,d:PH,k:'i'}});i.onerror=()=>r(null);i.src=it.u;}}
  else{{const v=document.createElement('video');v.muted=true;v.playsInline=true;v.preload='auto';
    v.onloadedmetadata=()=>r({{el:v,w:v.videoWidth,h:v.videoHeight,d:Math.min(VD,v.duration||VD),k:'v'}});v.onerror=()=>r(null);v.src=it.u;}}
}});}}
(async()=>{{
  const clips=(await Promise.all(ITEMS.map(load))).filter(Boolean);
  if(!clips.length||!cv.captureStream||!window.MediaRecorder){{document.getElementById('st').textContent='Recap video is not supported in this browser.';return;}}
  const mt=['video/mp4;codecs=avc1','video/mp4','video/webm;codecs=vp9','video/webm'].find(t=>MediaRecorder.isTypeSupported(t))||'';
  const rec=new MediaRecorder(cv.captureStream(30),mt?{{mimeType:mt,videoBitsPerSecond:4e6}}:{{}});
  const chunks=[];rec.ondataavailable=e=>e.data.size&&chunks.push(e.data);
  const done=new Promise(r=>rec.onstop=r);
  const starts=[];let t=0;clips.forEach(c=>{{starts.push(t);t+=c.d-FD;}});const total=t+FD;
  clips.forEach(c=>{{if(c.k==='v')c.el.currentTime=0;}});
  const t0=performance.now();rec.start();
  function frame(){{
    const now=(performance.now()-t0)/1000;
    if(now>=total){{rec.stop();return;}}
    g.fillStyle='#000';g.fillRect(0,0,W,H);
    clips.forEach((c,i)=>{{
      const lt=now-starts[i];if(lt<0||lt>c.d)return;
      let a=1;if(i>0&&lt<FD)a=lt/FD;else if(i<clips.length-1&&lt>c.d-FD)a=1;
      if(c.k==='v'&&c.el.paused)c.el.play().catch(()=>{{}});
      g.globalAlpha=a;cover(c.el,c.w,c.h,lt,c.k==='i'?1+0.1*(lt/c.d):1);
    }});
    g.globalAlpha=1;g.font='bold 26px Arial';g.textAlign='right';
    g.fillStyle='rgba(0,0,0,.6)';g.fillText(WM,W-26,H-26);g.fillStyle='rgba(255,255,255,.7)';g.fillText(WM,W-28,H-28);
    requestAnimationFrame(frame);
  }}
  frame();await done;
  clips.forEach(c=>{{if(c.k==='v')c.el.pause();}});
  const blob=new Blob(chunks,{{type:rec.mimeType||'video/webm'}}),url=URL.createObjectURL(blob);
  const ext=(rec.mimeType||'').includes('mp4')?'mp4':'webm';
  document.getElementById('st').textContent='';
  document.getElementById('out').innerHTML='<video src="'+url+'" controls autoplay muted loop playsinline></video><a href="'+url+'" download="sqad-recap.'+ext+'">Download Recap Video (.'+ext+')</a>';
}})();
</script>"""


def build_memory_reel_html(image_files) -> str:
    """Build a lightweight, autoplaying photo reel from uploaded images."""
    frames = []
    for item in image_files[:12]:
        try:
            uploaded_image = io.BytesIO(item["data"])
            uploaded_image.seek(0)
            with Image.open(uploaded_image) as source:
                photo = ImageOps.exif_transpose(source).convert("RGB")
                photo.thumbnail((1440, 1000), Image.Resampling.LANCZOS)
                buffer = io.BytesIO()
                photo.save(buffer, format="JPEG", quality=82, optimize=True)
            encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
            uploader_name = html.escape(str(item.get("uploaded_by") or "Squad member"))
            frames.append(
                f'<img src="data:image/jpeg;base64,{encoded}" alt="Squad memory">'
                f'<div class="credit">{uploader_name}</div>'
            )
        except Exception:
            continue

    if not frames:
        return ""
    count = len(frames)
    interval = 3.2
    duration = count * interval
    layers = []
    for index, frame in enumerate(frames):
        delay = index * interval
        layers.append(
            f'<div class="frame" style="animation-delay:{delay:.1f}s">{frame}</div>'
        )
    return f"""<style>
        * {{ box-sizing:border-box; }}
        body {{ margin:0; background:#080a0f; color:#f8fafc; font-family:Arial,sans-serif; }}
        .reel {{ position:relative; height:clamp(260px,48vw,480px); overflow:hidden; border-radius:18px;
                 background:#080a0f; isolation:isolate; border:1px solid rgba(255,255,255,.12); }}
        .frame {{ position:absolute; inset:0; opacity:0; animation:reel {duration:.1f}s infinite; }}
        .frame img {{ width:100%; height:100%; display:block; object-fit:cover; animation:drift {interval:.1f}s ease-in-out infinite alternate; }}
        .credit {{ position:absolute; z-index:2; left:22px; bottom:22px; padding:7px 11px; border-radius:8px;
                   background:rgba(0,0,0,.62); color:#fff; font-size:14px; font-weight:700; }}
        .shade {{ position:absolute; inset:35% 0 0; z-index:2; background:linear-gradient(transparent,rgba(0,0,0,.78)); pointer-events:none; }}
        .label {{ position:absolute; z-index:3; left:22px; top:18px; font-size:clamp(18px,3vw,28px); font-weight:800; letter-spacing:.04em; }}
        .count {{ position:absolute; z-index:3; right:18px; top:16px; padding:7px 11px; border-radius:99px; background:rgba(0,0,0,.56); font-size:12px; }}
        .progress {{ position:absolute; z-index:3; left:0; right:0; bottom:0; height:3px; background:rgba(255,255,255,.18); }}
        .progress:after {{ content:''; display:block; height:100%; background:#F000D4; transform-origin:left; animation:progress {duration:.1f}s linear infinite; }}
        @keyframes reel {{ 0% {{opacity:0}} 3% {{opacity:1}} 29% {{opacity:1}} 33% {{opacity:0}} 100% {{opacity:0}} }}
        @keyframes drift {{ from {{transform:scale(1)}} to {{transform:scale(1.08)}} }}
        @keyframes progress {{ from {{transform:scaleX(0)}} to {{transform:scaleX(1)}} }}
    </style>
    <div class="reel">{''.join(layers)}<div class="shade"></div>
        <div class="label">SQUAD MEMORIES</div><div class="count">{count} PHOTOS · AUTOPLAY</div><div class="progress"></div>
    </div>"""


def render_memory_capsule_tab(stats: dict) -> None:
    """Render Tab 4: Post-festival Memory Capsule & 2027 Early Re-Lock."""
    st.markdown("### Squad Memory Capsule (Next-Year Retention)")
    st.caption(
        "Photos and clips captured by your squad stay sealed in a shared vault until Monday morning — driving instant 2027 re-locks."
    )

    c_cap1, c_cap2 = st.columns([1, 1.15], gap="large")
    with c_cap1:
        uploaded = st.file_uploader(
            "Drop festival memories into your squad capsule",
            accept_multiple_files=True,
            type=["png", "jpg", "jpeg", "webp", "mp4", "mov"],
            key=f"capsule_upload_{st.session_state.squad_id}",
        )
        shared_media = store_capsule_uploads(uploaded)
        b_unlock, b_seal = st.columns([2, 1])
        with b_unlock:
            if st.button("Simulate Monday Morning: Unlock Capsule", key="capsule_unlock_btn"):
                set_capsule_unlocked(True)
                st.rerun()
        with b_seal:
            if st.button("Re-Seal", key="capsule_reseal_btn", type="secondary"):
                set_capsule_unlocked(False)
                st.rerun()

        upload_count = len(shared_media)
        st.markdown(
            f"""
<div class="squad-card" style="margin-top:12px;">
    <div style="font-family:JetBrains Mono,monospace; font-size:0.74rem; color:{TEXT_MUTED};">VAULT TELEMETRY</div>
    <div style="display:flex; justify-content:space-between; margin-top:8px;">
        <span>Uploaded clips/photos</span>
        <b style="color:{ACCENT_COLOR};">{upload_count} file(s)</b>
    </div>
    <div style="display:flex; justify-content:space-between; margin-top:6px;">
        <span>Contributors</span>
        <b>{stats['total_count']} squad members</b>
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

    with c_cap2:
        safe_squad = html.escape(st.session_state.squad_name.strip().upper() or "YOUR SQUAD")
        top_artist = html.escape(stats["top_artist"])

        if st.session_state.capsule_unlocked:
            st.markdown(
                f"""
<div class="squad-card squad-card-gold">
    <span class="badge yellow-badge">CAPSULE UNLOCKED · MONDAY 10:00</span>
    <h2 style="margin:12px 0 14px 0;">🎬 {safe_squad} — AFTERMOVIE READY</h2>
    <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:10px; margin-bottom:16px;">
        <div style="background:#0B0E13; border:1px solid {BORDER_SUBTLE}; border-radius:10px; padding:12px;">
            <div style="font-family:JetBrains Mono,monospace; font-size:0.68rem; color:{TEXT_MUTED};">MAINSTAGE</div>
            <div style="font-size:1.3rem; font-weight:800; color:#F8FAFC;">14.5 hrs</div>
        </div>
        <div style="background:#0B0E13; border:1px solid {BORDER_SUBTLE}; border-radius:10px; padding:12px;">
            <div style="font-family:JetBrains Mono,monospace; font-size:0.68rem; color:{TEXT_MUTED};">GROUP ORDERS</div>
            <div style="font-size:1.3rem; font-weight:800; color:#F8FAFC;">28 drinks</div>
        </div>
        <div style="background:#0B0E13; border:1px solid {BORDER_SUBTLE}; border-radius:10px; padding:12px;">
            <div style="font-family:JetBrains Mono,monospace; font-size:0.68rem; color:{TEXT_MUTED};">TOP SET</div>
            <div style="font-size:1.05rem; font-weight:800; color:{ACCENT_COLOR}; margin-top:3px;">{top_artist}</div>
        </div>
    </div>
    <div style="background:rgba(240, 0, 212, 0.10); border:1px solid rgba(240, 0, 212, 0.45); border-radius:12px; padding:14px;">
        <div style="font-weight:800; color:{ACCENT_COLOR}; font-size:0.98rem;">🔥 2027 EARLY RE-LOCK WINDOW OPEN</div>
        <div style="color:#E2E8F0; font-size:0.88rem; margin-top:4px;">
            Re-register your squad in the next <b>48 hours</b> to lock the lowest ticket tier of the year (<b>499 RON</b>).
        </div>
    </div>
</div>
""",
                unsafe_allow_html=True,
            )

            recap_media = [m for m in shared_media if m["type"].startswith(("image/", "video/"))]
            if recap_media:
                st.caption("Your squad's photos and clips, stitched into one recap video:")
                recap_bytes = build_recap_video(
                    tuple((m["type"], bytes(m["data"])) for m in recap_media)
                )
                if recap_bytes:
                    recap_b64 = base64.b64encode(recap_bytes).decode("ascii")
                    st.html(
                        '<video controls autoplay muted loop playsinline '
                        'style="width:100%; border-radius:18px; display:block; background:#080a0f; '
                        'border:1px solid rgba(255,255,255,.12);" '
                        f'src="data:video/mp4;base64,{recap_b64}"></video>'
                    )
                    st.download_button(
                        "Download Recap Video (.mp4)",
                        data=recap_bytes,
                        file_name="sqad-recap.mp4",
                        mime="video/mp4",
                        key="recap_download_btn",
                    )
                else:
                    canvas_html = build_recap_canvas_html(recap_media)
                    if canvas_html:
                        st.iframe(canvas_html, height=520)
        else:
            with st.container(key="capsule_lock_card"):
                st.markdown(
                    f"""
<div class="squad-card" style="text-align:center; padding:28px 26px 42px;">
    <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" style="width: 48px !important; height: 48px !important; min-width: 48px !important; min-height: 48px !important; display: block; margin: 0 auto 16px auto;"><title>The capsule opens Monday morning</title><rect x="4" y="10.5" width="16" height="10.5" rx="2.5"/><path d="M8 10.5V7a4 4 0 0 1 8 0v3.5"/><circle cx="12" cy="15.7" r="1.2" fill="#FFFFFF"/></svg>
    <span class="badge muted-badge">TIME-LOCKED VAULT</span>
    <h3 style="margin:12px 0 8px 0;">Sealed Until Monday Morning</h3>
    <p style="color:{TEXT_MUTED}; font-size:0.92rem; max-width:420px; margin:0 auto;">
        All photos &amp; videos stay hidden while the festival is live so everyone stays in the moment.
        Click <b>Simulate Monday Morning</b> on the left to preview the aftermovie &amp; 2027 re-lock hook.
    </p>
</div>
""",
                    unsafe_allow_html=True,
                )


def render_organizer_roi_tab() -> None:
    """Render Tab 5: Financial impact, unit economics, and virality simulator."""
    st.markdown("### Financial Impact & Virality (Organizer Dashboard)")
    st.caption(
        "Model how Split & Lock + wristband credits convert referral virality into high-margin ticket & bar revenue."
    )

    s1, s2, s3 = st.columns(3, gap="medium")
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

    st.write("")
    kpis = [
        ("Viral Coefficient (K-Factor)", "1.42", "+42% organic squad growth", ACCENT_COLOR),
        (
            "Real Cost of Wristband Bonus",
            f"{real_cost_bonus:.0f} RON",
            f"Perceived value: {bonus_credit} RON (30% COGS)",
            NEON_YELLOW,
        ),
        (
            "New Revenue / Referred Friend",
            f"{revenue_per_new_friend} RON",
            f"{ticket_price} ticket + {avg_bar_spend} bar spend",
            ACCENT_COLOR,
        ),
        (
            "Squad Campaign ROI",
            f"{roi_multiplier}x",
            "Net return vs. Paid Meta/TikTok Ads",
            NEON_YELLOW,
        ),
    ]

    m_cols = st.columns(4, gap="medium")
    for col, (label, value, sub, color) in zip(m_cols, kpis):
        with col:
            st.markdown(
                f"""
<div class="roi-card">
    <div style="font-family:JetBrains Mono,monospace; font-size:0.72rem; color:{TEXT_MUTED}; text-transform:uppercase; letter-spacing:0.06em;">
        {label}
    </div>
    <div class="roi-value" style="color:{color};">{value}</div>
    <div style="font-size:0.82rem; color:#CBD5E1;">{sub}</div>
</div>
""",
                unsafe_allow_html=True,
            )

    ticket_pct = int((ticket_price / max(revenue_per_new_friend, 1)) * 100)
    bar_pct = 100 - ticket_pct
    cost_pct = min(int((real_cost_bonus / max(revenue_per_new_friend, 1)) * 100), 100)

    st.markdown(
        f"""
<div class="squad-card" style="margin-top:16px;">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px;">
        <div>
            <span class="badge green-badge">UNIT ECONOMICS PER REFERRED ATTENDEE</span>
            <h3 style="margin:8px 0 4px 0;">Net Gain: <span style="color:{ACCENT_COLOR};">{net_gain_per_referral:,.0f} RON</span> per friend</h3>
        </div>
        <div style="font-family:JetBrains Mono,monospace; font-size:0.82rem; color:{TEXT_MUTED};">
            70% Margin on Wristband Credit · Zero Ad Spend CAC
        </div>
    </div>
    <div style="margin-top:14px;">
        <div style="display:flex; justify-content:space-between; font-size:0.84rem; margin-bottom:5px;">
            <span>Revenue Mix (Ticket {ticket_pct}% + Bar {bar_pct}%)</span>
            <b>{revenue_per_new_friend} RON</b>
        </div>
        <div style="height:12px; background:#1B222C; border-radius:999px; overflow:hidden; display:flex;">
            <div style="width:{ticket_pct}%; background:{ACCENT_COLOR};"></div>
            <div style="width:{bar_pct}%; background:{NEON_YELLOW};"></div>
        </div>
        <div style="display:flex; justify-content:space-between; font-size:0.84rem; margin:12px 0 5px 0;">
            <span>Actual COGS Cost of Wristband Perk</span>
            <b style="color:{NEON_YELLOW};">{real_cost_bonus:.0f} RON ({cost_pct}% of gross revenue)</b>
        </div>
        <div style="height:10px; background:#1B222C; border-radius:999px; overflow:hidden;">
            <div style="width:{max(cost_pct, 2)}%; background:#F97316; border-radius:999px;"></div>
        </div>
    </div>
</div>
""",
        unsafe_allow_html=True,
    )


def toggle_artist_tile(key_prefix: str, index: int) -> None:
    """Toggle an artist tile while enforcing the five-artist limit."""
    selection_key = f"{key_prefix}_artist_{index}"
    if st.session_state.get(selection_key, False):
        st.session_state[selection_key] = False
        return
    selected_count = sum(
        bool(st.session_state.get(f"{key_prefix}_artist_{artist_index}", False))
        for artist_index in range(len(ARTISTS_POOL))
    )
    if selected_count < 5:
        st.session_state[selection_key] = True


@st.fragment
def render_artist_tiles(key_prefix: str) -> list[str]:
    """Show the artist choices as selectable square tiles."""
    st.markdown(
        """<style>
        div[class*="st-key-artist_tile_"] {
            aspect-ratio: 1 / 1;
            min-height: 100px;
            position: relative !important;
            position: relative;
            overflow: hidden;
            padding: 0 !important;
            background: linear-gradient(145deg, rgba(255,255,255,.07), rgba(255,255,255,.025));
            border-color: rgba(255,255,255,.14);
            transition: transform .28s cubic-bezier(.22,1,.36,1), border-color .25s ease, box-shadow .28s ease, filter .25s ease;
            animation: artist-tile-in .5s cubic-bezier(.22,1,.36,1) backwards;
            cursor: pointer;
            touch-action: manipulation;
            -webkit-user-select: none;
            user-select: none;
            -webkit-tap-highlight-color: transparent;
        }
        @keyframes artist-tile-in {
            from { opacity: 0; transform: translateY(18px) scale(.94); }
            to { opacity: 1; transform: none; }
        }
        @keyframes artist-pop {
            0% { transform: scale(1); }
            45% { transform: scale(1.12); }
            100% { transform: scale(1.045); }
        }
        @keyframes artist-badge-in {
            from { opacity: 0; transform: scale(.2) rotate(-90deg); }
            to { opacity: 1; transform: scale(1) rotate(0); }
        }
        div[class*="st-key-artist_tile_"]:hover {
            transform: translateY(-6px) scale(1.04);
            border-color: rgba(240,0,212,.75) !important;
            box-shadow: 0 14px 30px rgba(240,0,212,.35), 0 0 0 1px rgba(240,0,212,.4);
            filter: brightness(1.12) saturate(1.15);
            z-index: 4;
        }
        div[class*="st-key-artist_tile_"]:active { transform: scale(.96); }
        div[class*="st-key-artist_tile_"]:has(button:disabled) {
            filter: grayscale(.85) brightness(.55);
            cursor: not-allowed;
        }
        div[class*="st-key-artist_tile_"]:has(button:disabled):hover {
            transform: none; box-shadow: none; border-color: rgba(255,255,255,.14) !important;
        }
        .artist-counter {
            display:flex; align-items:center; justify-content:space-between; gap:14px;
            margin: 6px 0 14px; padding: 10px 14px; border-radius: 14px;
            background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.12);
            font-family: 'Space Grotesk', sans-serif; font-weight: 700; font-size: .9rem;
        }
        .artist-counter .dots { display:flex; gap:8px; }
        .artist-counter .dot {
            width:14px; height:14px; border-radius:50%;
            background: rgba(255,255,255,.14);
            transition: background .3s ease, transform .3s cubic-bezier(.34,1.56,.64,1), box-shadow .3s ease;
        }
        .artist-counter .dot.on {
            background:#FAD52F; transform: scale(1.3); box-shadow: 0 0 12px rgba(250,213,47,.8);
        }
        .artist-counter .hint { color:#94A3B8; font-weight:600; }
        .artist-counter.full .hint { color:#FAD52F; }
        div[class*="st-key-artist_tile_"] [class*="st-key-artist_select_"],
        div[class*="st-key-artist_tile_"] [data-testid="stButton"] {
            position: absolute !important;
            inset: 0 !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
        }
        div[class*="st-key-artist_tile_"] [class*="st-key-artist_select_"] button,
        div[class*="st-key-artist_tile_"] [data-testid="stButton"] button {
            position: absolute !important;
            inset: 0 !important;
            display: flex !important;
            align-items: flex-end !important;
            justify-content: center !important;
            width: 100% !important;
            height: 100% !important;
            min-height: 100px !important;
            padding: 12px 8px !important;
            border: 0 !important;
            border-radius: inherit !important;
            background: transparent !important;
            backdrop-filter: none !important;
            -webkit-backdrop-filter: none !important;
            filter: none !important;
            color: #FFFFFF !important;
            font-weight: 800;
            letter-spacing: .035em;
            text-align: center !important;
            text-shadow: 0 1px 5px rgba(0,0,0,.95), 0 1px 12px rgba(0,0,0,.9);
            white-space: normal !important;
            cursor: pointer !important;
            transition: none !important;
            animation: none !important;
            box-shadow: none !important;
        }
        div[class*="st-key-artist_tile_"] [class*="st-key-artist_select_"] button > div {
            position: absolute !important;
            right: 8px !important;
            bottom: 8px !important;
            left: 8px !important;
            width: auto !important;
            margin: 0 !important;
        }
        div[class*="st-key-artist_tile_"] [class*="st-key-artist_select_"] button:hover,
        div[class*="st-key-artist_tile_"] [class*="st-key-artist_select_"] button:focus-visible {
            background: transparent !important;
            color: #FFFFFF !important;
            transform: none !important;
            box-shadow: none !important;
        }
        </style>""",
        unsafe_allow_html=True,
    )
    artist_image_rules = "\n".join(
        f"""div.st-key-artist_tile_{key_prefix}_{index} {{
            background-image: linear-gradient(to top, rgba(3,4,8,.96) 0%, rgba(3,4,8,.58) 38%, rgba(3,4,8,.06) 100%), url(\"{image_url}\") !important;
            background-size: cover !important;
            background-position: center !important;
            background-repeat: no-repeat !important;
        }}"""
        for index, artist in enumerate(ARTISTS_POOL)
        if (image_url := ARTIST_IMAGES.get(artist))
    )
    selected_artist_rules = "\n".join(
        f"""div.st-key-artist_tile_{key_prefix}_{index} {{
            transform: scale(1.045) !important;
            z-index: 5 !important;
            border: 2px solid {NEON_YELLOW} !important;
            box-shadow: 0 0 0 2px rgba(250,213,47,.34), 0 0 24px rgba(250,213,47,.32) !important;
        }}
        div.st-key-artist_tile_{key_prefix}_{index}::after {{
            content: "✓";
            position: absolute; top: 8px; right: 8px; z-index: 6;
            width: 26px; height: 26px; border-radius: 50%;
            display: flex; align-items: center; justify-content: center;
            background: {NEON_YELLOW}; color: #050608; font-weight: 900; font-size: 15px;
            box-shadow: 0 2px 10px rgba(0,0,0,.5);
            animation: artist-badge-in .35s cubic-bezier(.34,1.56,.64,1) both;
            pointer-events: none;
        }}"""
        for index in range(len(ARTISTS_POOL))
        if st.session_state.get(f"{key_prefix}_artist_{index}", False)
    )
    st.markdown(f"<style>{artist_image_rules}\n{selected_artist_rules}</style>", unsafe_allow_html=True)
    columns = st.columns(4, gap="small")
    selected_count = sum(
        bool(st.session_state.get(f"{key_prefix}_artist_{index}", False))
        for index in range(len(ARTISTS_POOL))
    )
    stagger_rules = "\n".join(
        f"div.st-key-artist_tile_{key_prefix}_{i} {{ animation-delay: {min(i, 15) * 35}ms; }}"
        for i in range(len(ARTISTS_POOL))
    )
    st.markdown(f"<style>{stagger_rules}</style>", unsafe_allow_html=True)
    dots = "".join(f"<span class='dot{' on' if i < selected_count else ''}'></span>" for i in range(5))
    hint = "Squad lineup locked in!" if selected_count == 5 else f"Pick {5 - selected_count} more"
    st.markdown(
        f"<div class='artist-counter{' full' if selected_count == 5 else ''}'>"
        f"<span>Your top 5 · {selected_count}/5</span><span class='dots'>{dots}</span>"
        f"<span class='hint'>{hint}</span></div>",
        unsafe_allow_html=True,
    )
    pulse_css = """
        @keyframes artist-continue-pulse {
            0%, 100% { transform:scale(1); box-shadow:0 0 0 rgba(240,0,212,0); }
            50% { transform:scale(1.035); box-shadow:0 0 26px rgba(240,0,212,.8); }
        }
        .st-key-artist_continue_bar button {
            animation:artist-continue-pulse 1.15s ease-in-out infinite !important;
        }
    """ if selected_count == 5 else ""
    st.markdown(
        f"""<style>
        .st-key-artist_continue_bar {{
            position:fixed !important;
            left:50% !important;
            bottom:max(12px, env(safe-area-inset-bottom)) !important;
            transform:translateX(-50%) !important;
            z-index:10000 !important;
            width:min(680px, calc(100vw - 32px)) !important;
            margin:0 !important;
            padding:0 !important;
            border:0 !important;
            border-radius:0 !important;
            background:transparent !important;
            box-shadow:none !important;
            backdrop-filter:none !important;
            -webkit-backdrop-filter:none !important;
        }}
        .st-key-artist_continue_bar [data-testid="stButton"] {{ margin:0 !important; padding:0 !important; }}
        .st-key-artist_continue_bar div.stButton > button,
        .st-key-artist_continue_bar div.stButton > button:hover,
        .st-key-artist_continue_bar div.stButton > button:focus,
        .st-key-artist_continue_bar div.stButton > button:active {{
            width:100%; min-height:48px; margin:0 !important;
            background:linear-gradient(120deg, #F000D4, #AA1CDC) !important;
            color:#FFFFFF !important;
            border:1px solid rgba(255,255,255,.28) !important;
            opacity:1 !important; filter:none !important;
            transition:none !important;
        }}
        {pulse_css}
        </style>""",
        unsafe_allow_html=True,
    )
    for index, artist in enumerate(ARTISTS_POOL):
        with columns[index % len(columns)]:
            with st.container(key=f"artist_tile_{key_prefix}_{index}", border=True):
                checked = bool(st.session_state.get(f"{key_prefix}_artist_{index}", False))
                st.button(
                    artist.upper(),
                    key=f"artist_select_{key_prefix}_{index}",
                    disabled=selected_count >= 5 and not checked,
                    on_click=toggle_artist_tile,
                    args=(key_prefix, index),
                    width="stretch",
                )
    return [
        artist for index, artist in enumerate(ARTISTS_POOL)
        if st.session_state.get(f"{key_prefix}_artist_{index}", False)
    ]


def render_artist_continue_button(label: str, key: str) -> bool:
    """Keep the artist page's primary action visible while the tiles scroll."""
    st.markdown(
        "<div aria-hidden='true' style='height:88px;'></div>",
        unsafe_allow_html=True,
    )
    with st.container(key="artist_continue_bar"):
        return st.button(label, key=key, type="primary", width="stretch")


def render_entry_flow() -> None:
    """Render the login/entry flow shown on fresh page load or when opening Login."""
    with st.container(key="bp_topbar"):
        brand_col, spacer_col, controls_col = st.columns([1.5, 2, 1.5], vertical_alignment="center")
        with brand_col:
            st.markdown(
                f"""<div class="bp-brand">
                    <span class="bp-brand-mark">{brand_logo(40)}</span>
                    <span class="bp-brand-tag">BEACH, PLEASE! 2027</span>
                </div>""",
                unsafe_allow_html=True,
            )
        with spacer_col:
            st.markdown(
                "<div class='bp-portal-label' style='text-align:center; font-family:Inter,sans-serif; font-size:12px; font-weight:700; letter-spacing:0.06em; text-transform:uppercase; color:rgba(255,255,255,0.58);'>Squad Access Portal</div>",
                unsafe_allow_html=True,
            )
        with controls_col:
            action_col, language_col = st.columns([1.15, 0.95], gap="small", vertical_alignment="center")
            with action_col:
                if st.button("Login", key="topbar_skip_login_btn"):
                    # Login starts the clean Create Squad flow instead of auto-logging in as owner.
                    st.session_state.entry_view = "create"
                    st.rerun()
            with language_col:
                st.radio("Language", ["EN", "RO"], horizontal=True, label_visibility="collapsed", key="language")

    st.markdown(
        f"""<div class="hero-shell" style="max-width:760px; margin:14px auto 12px auto;">
            <h1 class="brand-wordmark">{brand_logo(108)}</h1>
            <div class="brand-sub">Your Beach, Please! 2027 squad starts here</div>
        </div>""",
        unsafe_allow_html=True,
    )

    _, center_col, _ = st.columns([0.15, 1, 0.15])
    with center_col:
        if st.session_state.entry_view == "welcome":
            st.markdown(
                """<div class="squad-card squad-card-neon" style="margin-bottom:16px;">
                    <span class="badge green-badge">CREATE YOUR SQUAD</span>
                    <h2 style="margin:10px 0 4px 0;">Start your squad</h2>
                    <p style="color:#94A3B8; font-size:0.94rem; margin-bottom:0;">
                        Create a squad and you’ll be its first member. Invite friends from your Vibe Card.
                    </p>
                </div>""",
                unsafe_allow_html=True,
            )
            if st.button("Create Squad", type="primary", use_container_width=True):
                st.session_state.entry_view = "create"
                st.rerun()
            if st.button("Reset demo (free all tickets)", key="reset_demo_btn", type="secondary", use_container_width=True):
                reset_demo_registry()
                reset_local_session()
                st.rerun()
        elif st.session_state.entry_view == "create":
            st.markdown("### Set up your squad")
            with st.form("create_squad_form"):
                new_squad_name = st.text_input("Squad name", placeholder="My Squad", max_chars=28)
                owner_name = st.text_input("Your name", placeholder="You")
                owner_ticket_code = st.text_input(
                    "Your ticket code",
                    placeholder="TICKET-0000",
                )
                st.caption("Enter a demo ticket code: TICKET-0000 through TICKET-0005.")
                create_submitted = st.form_submit_button("Continue to artists", type="primary")
            if create_submitted:
                if not new_squad_name.strip():
                    st.error("Add a name for your squad.")
                elif not owner_name.strip():
                    st.error("Add your name to the squad.")
                elif not owner_ticket_code.strip():
                    st.error("Enter your ticket code.")
                elif owner_ticket_code.strip().upper() not in DEMO_TICKET_CODES:
                    st.error("Enter a valid demo ticket code, from TICKET-0000 through TICKET-0005.")
                else:
                    st.session_state.pending_squad_name = new_squad_name.strip()
                    st.session_state.pending_owner_name = owner_name.strip()
                    st.session_state.pending_owner_ticket_code = owner_ticket_code.strip().upper()
                    st.session_state.entry_view = "create_artists"
                    st.rerun()
            if st.button("Back", type="secondary"):
                st.session_state.entry_view = "welcome"
                st.rerun()
        elif st.session_state.entry_view == "create_artists":
            st.markdown("### Choose your artists")
            st.caption("Pick up to 5 favorites. You can also skip this step.")
            if st.button("Back to details", type="secondary"):
                st.session_state.entry_view = "create"
                st.rerun()
            owner_artists = render_artist_tiles("create")
            if len(owner_artists) > 5:
                st.warning("Choose no more than 5 artists.")
            if render_artist_continue_button("Create Squad", "artist_continue_create"):
                if len(owner_artists) <= 5:
                    created, error = create_squad(
                        st.session_state.pending_squad_name,
                        st.session_state.pending_owner_name,
                        owner_artists,
                        st.session_state.get("pending_owner_ticket_code", ""),
                    )
                    if created:
                        st.rerun()
                    else:
                        st.error(error)
        elif st.session_state.entry_view == "login":
            st.markdown("### Owner Login")
            with st.form("owner_login_form"):
                owner_code = st.text_input("Owner access code", placeholder="OWNER-0000")
                owner_login = st.form_submit_button("Log in", type="primary")
            if owner_login:
                if owner_code.strip().upper() == OWNER_ACCESS_CODE:
                    st.session_state.is_squad_owner = True
                    st.session_state.entry_view = "owner_ready"
                    st.rerun()
                else:
                    st.error("Owner code not recognized. For this demo, enter OWNER-0000.")
            if st.button("Back", type="secondary"):
                st.session_state.entry_view = "welcome"
                st.rerun()
        elif st.session_state.entry_view == "owner_ready":
            st.success("Owner login successful. Your squad is ready.")
            if st.button("See my squad", type="primary", use_container_width=True):
                st.session_state.squad_id = "default"
                st.session_state.current_member_id = "default-owner"
                st.session_state.entry_view = "squad"
                sync_from_shared()
                st.rerun()
        elif st.session_state.entry_view == "invite":
            token = st.session_state.join_invite_token
            registry = get_shared_registry()
            with registry["lock"]:
                for squad_key in list(registry["squads"]):
                    clear_expired_reservations(registry, squad_key)
                invite = registry["invites"].get(token)
                squad = registry["squads"].get(invite["squad_id"]) if invite else None
            if not invite or not squad:
                st.error("This invite link is invalid or expired.")
            else:
                is_reserved_invite = invite["member_id"] is not None
                st.markdown(f"### Join {html.escape(squad['name'])}")
                st.caption("This link is for a reserved ticket." if is_reserved_invite else "Enter a valid ticket code to join this squad.")
                with st.form("invite_join_form"):
                    invite_name = st.text_input("Your name", placeholder="e.g. Alex")
                    invite_ticket = "" if is_reserved_invite else st.text_input("Ticket code", placeholder="TICKET-0000")
                    continue_invite = st.form_submit_button("Continue to artists", type="primary")
                if continue_invite:
                    if not invite_name.strip():
                        st.error("Add your name to join the squad.")
                    else:
                        st.session_state.pending_invite_name = invite_name.strip()
                        st.session_state.pending_invite_ticket = invite_ticket.strip().upper()
                        st.session_state.entry_view = "invite_artists"
                        st.rerun()
        elif st.session_state.entry_view == "invite_artists":
            token = st.session_state.join_invite_token
            st.markdown("### Pick your favorite artists")
            st.caption("Choose up to 5 artists for your squad profile.")
            if st.button("Back to details", type="secondary"):
                st.session_state.entry_view = "invite"
                st.rerun()
            invite_artists = render_artist_tiles("invite")
            if len(invite_artists) > 5:
                st.warning("Choose no more than 5 artists.")
            if render_artist_continue_button("Join the squad", "artist_continue_invite"):
                if not invite_artists:
                    st.error("Choose at least one favorite artist.")
                elif len(invite_artists) > 5:
                    st.error("Choose no more than 5 artists.")
                else:
                    joined, error, _ = join_from_invite(
                        token,
                        st.session_state.pending_invite_name,
                        invite_artists,
                        st.session_state.pending_invite_ticket,
                    )
                    if joined:
                        st.rerun()
                    else:
                        st.error(error)
        elif st.session_state.entry_view == "ticket":
            st.markdown(
                """<div class="squad-card">
                    <span class="badge yellow-badge">STEP 1 · TICKET CHECK</span>
                    <h2 style="margin:10px 0 4px 0;">Enter your ticket</h2>
                    <p style="color:#94A3B8; font-size:0.90rem; margin-bottom:0;">
                        Valid demo codes: <code>TICKET-0000</code> through <code>TICKET-0005</code>
                    </p>
                </div>""",
                unsafe_allow_html=True,
            )
            with st.form("ticket_form"):
                ticket = st.text_input("Ticket code", placeholder="TICKET-0000 through TICKET-0005")
                member_name = st.text_input("Your name", placeholder="e.g. Alex")
                submitted = st.form_submit_button("Verify ticket", type="primary")
            if submitted:
                if not member_name.strip():
                    st.error("Add your name before continuing.")
                elif ticket.strip().upper() in DEMO_TICKET_CODES:
                    st.session_state.ticket_verified = True
                    st.session_state.pending_ticket_code = ticket.strip().upper()
                    st.session_state.pending_member_name = member_name.strip()
                    st.session_state.entry_view = "artists"
                    st.rerun()
                else:
                    st.error("Use a valid demo ticket: TICKET-0000 through TICKET-0005.")
            if st.button("Back", type="secondary"):
                st.session_state.entry_view = "welcome"
                st.rerun()
        elif st.session_state.entry_view == "artists":
            st.markdown(
                """<div class="squad-card">
                    <span class="badge green-badge">STEP 2 · VIBE PROFILE</span>
                    <h2 style="margin:10px 0 4px 0;">Pick your favorite artists</h2>
                    <p style="color:#94A3B8; font-size:0.90rem; margin-bottom:0;">
                        Choose up to 5 artists to build your squad compatibility score.
                    </p>
                </div>""",
                unsafe_allow_html=True,
            )
            if st.button("Back to details", type="secondary"):
                st.session_state.entry_view = "ticket"
                st.rerun()
            favorites = render_artist_tiles("join")
            if len(favorites) > 5:
                st.warning("Choose no more than 5 artists.")
            if render_artist_continue_button("Join the squad", "artist_continue_join"):
                if len(st.session_state.members) >= 6:
                    st.error("This squad is full. A squad can have up to 6 members.")
                elif not favorites:
                    st.error("Choose at least one favorite artist.")
                elif len(favorites) > 5:
                    st.error("Choose no more than 5 artists.")
                else:
                    joined, error = join_with_ticket(
                        st.session_state.pending_ticket_code,
                        st.session_state.pending_member_name,
                        favorites,
                    )
                    if joined:
                        st.session_state.squad_id = "default"
                        st.session_state.ticket_verified = False
                        st.session_state.entry_view = "squad"
                        sync_from_shared()
                        st.rerun()
                    else:
                        st.error(error)


@st.fragment
def render_squad_dashboard() -> None:
    """Render the active squad in an isolated component."""
    sync_from_shared()
    stats = get_squad_stats(st.session_state.members)
    festival, meta = render_header(stats)

    active_section = st.session_state.active_section
    if active_section == "Squad Meter":
        render_squad_meter_tab(stats, meta)
    elif active_section == "Vibe Card":
        render_vibe_card_tab(festival, meta, stats)
    elif active_section == "Mystery Drops":
        render_mystery_drops_tab(stats)
    else:
        render_memory_capsule_tab(stats)


SESSION_PARAM = "session"


def persist_session() -> None:
    """Keep the logged-in session in the URL so a browser refresh restores it."""
    registry = get_shared_registry()
    with registry["lock"]:
        sessions = registry.setdefault("sessions", {})
        token = st.session_state.get("auth_token")
        if not token or token not in sessions:
            token = secrets.token_urlsafe(16)
            st.session_state.auth_token = token
        sessions[token] = {
            "squad_id": st.session_state.get("squad_id", "default"),
            "member_id": st.session_state.get("current_member_id"),
            "is_owner": bool(st.session_state.get("is_squad_owner")),
        }
    if st.query_params.get(SESSION_PARAM) != token:
        st.query_params[SESSION_PARAM] = token


def restore_session() -> None:
    """Restore a persisted login (squad + member) after a page refresh."""
    token = st.query_params.get(SESSION_PARAM)
    if not token or st.session_state.get("entry_view") == "squad":
        return
    registry = get_shared_registry()
    with registry["lock"]:
        record = registry.setdefault("sessions", {}).get(str(token))
        squad_ok = bool(record) and record["squad_id"] in registry["squads"]
    if not squad_ok:
        if SESSION_PARAM in st.query_params:
            del st.query_params[SESSION_PARAM]
        return
    st.session_state.auth_token = str(token)
    st.session_state.squad_id = record["squad_id"]
    st.session_state.current_member_id = record["member_id"]
    st.session_state.is_squad_owner = record["is_owner"]
    st.session_state.entry_view = "squad"
    sync_from_shared()


def end_session() -> None:
    """Log out and restore the demo so claimed tickets and spots are released."""
    reset_demo_registry()
    reset_local_session()


def main() -> None:
    """Entry point for the SQ▲D! Streamlit application."""
    install_localization_wrappers()
    init_state()
    invite_token = st.query_params.get("invite")
    if not invite_token:
        restore_session()
    if invite_token and st.session_state.entry_view not in {"squad", "invite_artists"}:
        st.session_state.join_invite_token = str(invite_token)
        st.session_state.entry_view = "invite"
    inject_custom_css()

    if st.session_state.entry_view != "squad":
        render_entry_flow()
        return

    persist_session()
    render_squad_dashboard()
    pending_reward = st.session_state.pending_tier_reward
    if pending_reward:
        _, reward_title, reward_desc = pending_reward
        show_tier_reward_dialog(reward_title, reward_desc)


if __name__ == "__main__":
    main()
