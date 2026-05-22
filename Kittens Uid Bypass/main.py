"""
╔══════════════════════════════════════════════════════════════╗
║         Script Kittens — Free Fire UID Bypass                ║
║         MITMPROXY Interceptor + Discord Control Panel        ║
║         Educational / Research Release                       ║
╠══════════════════════════════════════════════════════════════╣
║  Developers  :  1shot  &  Zen                                ║
║  Discord     :  discord.gg/8C3hw3Cyb2                        ║
║  Join us for more projects, tools & community support!       ║
╚══════════════════════════════════════════════════════════════╝

Usage:
    python main.py
    Starts mitmproxy on 0.0.0.0:8082 and Discord bot simultaneously.
"""

import sys
import subprocess
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
from dotenv import load_dotenv
load_dotenv()

import os
import time
import asyncio
import threading
import sqlite3
import requests
import copy
import json
from collections import deque
from datetime import datetime

from mitmproxy import http

import discord
from discord import app_commands

# Use common utils instead of old new_utils
from common.utils import aes_decrypt, encrypt_api, get_available_room, CrEaTe_ProTo
# Import regions from config
from config import regions
import CSGetAccountBriefInfoBeforeLoginRes_pb2

# ===================== CONFIG =====================

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")         # set this in env
OWNER_USER_ID =        1494568366613069885              # <--- CHANGE TO YOUR ID
LOGIN_LOG_CHANNEL_ID = 1502029455282147491         # ← put your channel ID here

CHECK_INTERVAL = 1                                 # seconds between sync checks
UID_TTL_SECONDS = 24 * 60 * 60                     # UID expiry (1 day)

UID_SERVERS = {
    "MAIN":   "http://13.67.77.249/raw/uid",
}

DB_FILE = "bot_data.db"

# ===================== NEW BYPASS LOGIC =====================

MOBILE_PROTO = "25f16c42b17c8239fccb04095cf57404c3b0bb26906e7ba86f20ce787935f3b9eea0e0cf108b16269a322d06d9cadf6b4e6822d26490eb78ac78ea85705321894d288f6517b2a17b6027ebfd00ed9b336a2ec1c6bed513c218e0bb142bbc045782b578328fe0cea774f6e60f3e278794110dc58ed62a87948fc4005882a1ac2a10d18762c6789d2c148d1924b3e04eff87b8538dfc5f8bfe8ff503dc2849f2343fa13bb892005d68bad712508475f1735869b65b24a48f96c95937794363497b7897600cf8786407d6d8bc01d87eaee4a00da554fc96b6f415119e29efe1fe491c244edcc3091e5a2148954e870a3a1c5cddcf022ca8453a030013b4f2a8dd18d8e5e5be88c04cab6c0933d96bcc44600f619b424e89f95f979b46f457e51d6742a4398ca4c8d4b9f5a3e8c9c3c08363bfcd8d072518973c099abf69958e130b027f36dc007d449e544037f61a21fbd7735c2014028c3d29ccefcf3a25f2a65bd574f75a8ac8325106b75155ede5ee1919fbc12b3d86f34e564f3728cdf8165d399f1de23a2cee57ec283d36e1525d2392cbcffd5a3bf7766867eda25720864aeb06c729bc9fe254059376fcd70e4879ea6f77355948843585e6380c220793065084ecb64a8596183815c297d5bf878927a5205c57601ea87bbf7451d3c4d83ffdaec2f891e9da8959cfc5a655c5be056712538eee05518dfa80072a4c27d2203c2fd3c5dd2b20c0fbb1f2fd7db64d5d3e08e7141a3093007909f98c7984dcc940e9000ac573af6cd81f78d8e20f2fb0b34e6bf01dee9100f458019641dc854920cd8be6f5599e239d68e4b5fef9c257710f4b4009b45086391c6cda3314638dae22a96cfeedf97b52d1fa6c30195f2ce4b1064db23929a38a1103d3d4edd6c9e29203a7b1ba975b681fbcff1e4c6d910dc9e98a02339d1d7d748c877a9726dd653547c8442aa12577a62954c19c24857ea605decf1ede72ce5b159398bd4082cafeaad73cdb5563c45f9476b6069f87dec9e0c18fa2c944806f35c8a07f52e3bf66b545f5457e06d04754a869388596f1653cf951caae15f2d48191ec8db0ec813682cbda38b4aaa3defcef332256fa549ff4fcc9f0b7e08f5c71d4ce6bc366f960e15c0018526b93c58f445e339b14ba5b296c546314de30f2c66508bf4436b6787b095603b918aaff638711ddb8255e1e782d299f48aa9fba0b334cff16e3cc1c43225e17cc51f39215e0d2c2afceaed18358787074475d928a6665130bb8cff4a901a7b8f5ec67298fb9b4d665a0182a11abb55109b838c58ebcb56e29c617fb82b1e1a7c49b934de0d12bd4775ae8abd216848a6cea02ebc44fcd14a7aa9ac09b641fee138d5cad7eeb0a3c23df06846f2bfc8c0a87e4a884915909726c34dddd35111a003f524437bdcbe10b3e60b7d442f39666ad7916c784160be8df"

# Initialize template for MajorLogin
try:
    decrypted_bytes = aes_decrypt(MOBILE_PROTO)
    decrypted_hex = decrypted_bytes.hex()
    proto_json = get_available_room(decrypted_hex)
    proto_fields = json.loads(proto_json)
    proto_template = copy.deepcopy(proto_fields)
    print("✅ Successfully loaded and parsed MOBILE_PROTO template")
except Exception as e:
    print(f"❌ Error loading MOBILE_PROTO template: {e}")
    proto_template = {}

# Initialize second template for GetLoginData (same proto, separate deepcopy)
try:
    decrypted_bytes1 = aes_decrypt(MOBILE_PROTO)
    decrypted_hex1 = decrypted_bytes1.hex()
    proto_json1 = get_available_room(decrypted_hex1)
    proto_fields1 = json.loads(proto_json1)
    proto_template1 = copy.deepcopy(proto_fields1)
    print("✅ Successfully loaded proto_template1 for GetLoginData")
except Exception as e:
    print(f"❌ Error loading proto_template1: {e}")
    proto_template1 = {}

# ===================== GLOBALS =====================

BLOCK_ENABLED = True
stats = {"total": 0, "allowed": 0, "blocked": 0}
blocked_times = deque(maxlen=50)

uid_caches = {}            # {server_name: set(uids)}
server_states = {}         # {server_name: "up"|"down"|"unknown"}
synced_once = False        # first-time sync flag

# For heavy abuse detection
LAST_ABUSE_ALERT = 0
ABUSE_WINDOW = 10      # seconds
ABUSE_THRESHOLD = 10   # blocked logins needed
ABUSE_COOLDOWN = 60    # seconds between alerts


# ===================== SQLITE SETUP =====================

db = sqlite3.connect(DB_FILE, check_same_thread=False)
cur = db.cursor()

# Updated whitelist table with region, name, and expiry
try:
    cur.execute("ALTER TABLE whitelist ADD COLUMN region TEXT DEFAULT 'GLOBAL'")
except sqlite3.OperationalError:
    # Column likely already exists
    pass

try:
    cur.execute("ALTER TABLE whitelist ADD COLUMN name TEXT")
except sqlite3.OperationalError:
    # Column likely already exists
    pass

try:
    cur.execute("ALTER TABLE whitelist ADD COLUMN expiry TEXT")
except sqlite3.OperationalError:
    # Column likely already exists
    pass

cur.execute("""
CREATE TABLE IF NOT EXISTS whitelist (
    uid TEXT PRIMARY KEY,
    region TEXT DEFAULT 'GLOBAL',
    name TEXT,
    expiry TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS blacklist (
    uid TEXT PRIMARY KEY
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS uid_cache (
    server_name TEXT,
    uid TEXT,
    last_seen INTEGER,
    PRIMARY KEY (server_name, uid)
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS server_rules (
    server_name TEXT PRIMARY KEY,
    mode TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS login_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uid TEXT,
    ip TEXT,
    country TEXT,
    region TEXT,
    city TEXT,
    ts INTEGER,
    status TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS admins (user_id INTEGER PRIMARY KEY)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS stats (
    key TEXT PRIMARY KEY,
    value INTEGER
)
""")

db.commit()

for k in ("total", "allowed", "blocked"):
    cur.execute(
        "INSERT OR IGNORE INTO stats (key, value) VALUES (?, ?)",
        (k, 0)
    )

db.commit()


# insert default server rules if not present
for name in UID_SERVERS.keys():
    cur.execute("INSERT OR IGNORE INTO server_rules (server_name, mode) VALUES (?, ?)",
                (name, "on"))
db.commit()

# ===================== HELPERS =====================

def is_expiry_valid(expiry_str: str) -> bool:
    """Check if expiry date (DD.MM.YYYY format) has not passed."""
    if not expiry_str:
        return True  # No expiry = always valid
    try:
        expiry_date = datetime.strptime(expiry_str.strip(), "%d.%m.%Y")
        current_date = datetime.now()
        return current_date <= expiry_date
    except (ValueError, AttributeError):
        return True  # Invalid format = assume valid

async def cleanup_expired_uids(bot):
    """Periodically remove expired UIDs from whitelist and notify admins."""
    await bot.wait_until_ready()
    while True:
        try:
            current_date = datetime.now()
            cur.execute("SELECT uid, expiry, name FROM whitelist WHERE expiry IS NOT NULL AND expiry != ''")
            rows = cur.fetchall()
            
            expired_uids = []
            for uid, expiry_str, name in rows:
                if not is_expiry_valid(expiry_str):
                    cur.execute("DELETE FROM whitelist WHERE uid=?", (uid,))
                    expired_uids.append((uid, expiry_str, name))
                    print(f"[EXPIRY] Removed expired UID: {uid} (expired on {expiry_str})")
            
            db.commit()
            
            # Notify admins about expired UIDs
            if expired_uids:
                for channel in bot.log_channels:
                    try:
                        embed = discord.Embed(
                            title="⏰ UIDs Expired",
                            color=0xFF6B6B,
                            timestamp=discord.utils.utcnow()
                        )
                        for uid, expiry_str, name in expired_uids:
                            name_str = f" ({name})" if name else ""
                            embed.add_field(
                                name=f"UID: {uid}",
                                value=f"Expired: {expiry_str}{name_str}",
                                inline=False
                            )
                        await channel.send(embed=embed)
                    except Exception as e:
                        print(f"[EXPIRY] Failed to send notification: {e}")
            
            await asyncio.sleep(3600)  # Check every hour
        except Exception as e:
            print(f"[EXPIRY] Cleanup error: {e}")
            await asyncio.sleep(3600)


def checkUIDExists(uid: str) -> bool:
    """Check if UID exists in ANY whitelist (JSON files first, then SQLite cache)."""
    from pathlib import Path
    uid = str(uid).strip()
    current_time = int(time.time())
     
    print(f"\n[WHITELIST CHECK] Checking UID: {uid}")





    try:
        cur.execute("SELECT expiry FROM whitelist WHERE uid=?", (uid,))
        result = cur.fetchone()
        if result is not None:
            expiry_str = result[0]
            if is_expiry_valid(expiry_str):
                print(f"[WHITELIST CHECK] Found in SQLite whitelist table")
                return True
            else:
                print(f"[WHITELIST CHECK] Found but expired: {expiry_str}")
                return False
    except Exception as e:
        print(f"[WHITELIST CHECK] SQLite whitelist error: {e}")

    # 1. Check main whitelist.json
    try:
        whitelist_path = Path("whitelist.json")
        if whitelist_path.exists():
            with open(whitelist_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, list):
                if uid in [str(u) for u in data]:
                    print(f"[WHITELIST CHECK] Found in whitelist.json (list)")
                    return True
            elif isinstance(data, dict):
                if "whitelisted_uids" in data:
                    if uid in data["whitelisted_uids"]:
                        expiry = int(data["whitelisted_uids"][uid])
                        if current_time < expiry:
                            print(f"[WHITELIST CHECK] Found in whitelist.json (expires: {expiry})")
                            return True
                        else:
                            print(f"[WHITELIST CHECK] Expired in whitelist.json")
                            return False
                elif uid in data:
                    expiry = int(data[uid])
                    if current_time < expiry:
                        print(f"[WHITELIST CHECK] Found in whitelist.json (expires: {expiry})")
                        return True
                    else:
                        print(f"[WHITELIST CHECK] Expired in whitelist.json")
                        return False
    except Exception as e:
        print(f"[WHITELIST CHECK] Error reading whitelist.json: {e}")

    # 2. Check server-specific whitelist_*.json files
    server_files = [
        "whitelist_bd.json", "whitelist_br.json", "whitelist_europe.json",
        "whitelist_id.json", "whitelist_ind.json", "whitelist_me.json",
        "whitelist_na.json", "whitelist_pk.json", "whitelist_ru.json",
        "whitelist_sac.json", "whitelist_sg.json", "whitelist_th.json",
        "whitelist_us.json", "whitelist_vn.json"
    ]
    for server_file in server_files:
        try:
            fp = Path(server_file)
            if fp.exists():
                with open(fp, 'r', encoding='utf-8') as f:
                    server_data = json.load(f)
                if isinstance(server_data, dict) and uid in server_data:
                    expiry_data = server_data[uid]
                    expiry_timestamp = int(expiry_data.get("expiry", 0)) if isinstance(expiry_data, dict) else int(float(expiry_data))
                    if current_time < expiry_timestamp:
                        print(f"[WHITELIST CHECK] Found in {server_file} (expires: {expiry_timestamp})")
                        return True
                    else:
                        print(f"[WHITELIST CHECK] Expired in {server_file}")
                        return False
        except Exception as e:
            print(f"[WHITELIST CHECK] Error reading {server_file}: {e}")
            continue

    # 3. Fall back to SQLite uid_cache
    try:
        cur.execute("""
            SELECT 1
            FROM uid_cache uc
            JOIN server_rules sr ON uc.server_name = sr.server_name
            WHERE uc.uid = ?
              AND uc.last_seen >= ?
              AND sr.mode = 'on'
            LIMIT 1
        """, (uid, current_time - UID_TTL_SECONDS))
        if cur.fetchone() is not None:
            print(f"[WHITELIST CHECK] Found in SQLite uid_cache")
            return True
    except Exception as e:
        print(f"[WHITELIST CHECK] SQLite error: {e}")

    print(f"[WHITELIST CHECK] UID {uid} NOT FOUND in any whitelist")
    return False

def is_admin(user_id: int) -> bool:
    if user_id == OWNER_USER_ID:
        return True
    cur.execute("SELECT 1 FROM admins WHERE user_id=?", (user_id,))
    return cur.fetchone() is not None

def fetch_uids(server_name: str, url: str) -> set | None:
    """
    Fetch UIDs from server and keep SQLite cache perfectly in sync.
    """
    try:
        r = requests.get(url, timeout=10, proxies={"http": None, "https": None})
        r.raise_for_status()

        # ✅ clean & normalize UID list
        uids = {
            line.strip()
            for line in r.text.splitlines()
            if line.strip().isdigit()
        }

        now = int(time.time())

        # ✅ delete removed UIDs for this server
        cur.execute("""
            DELETE FROM uid_cache
            WHERE server_name = ?
              AND uid NOT IN ({})
        """.format(",".join("?" * len(uids))),
        (server_name, *uids) if uids else (server_name,)
        )

        # ✅ insert/update active UIDs
        for uid in uids:
            cur.execute("""
                INSERT OR REPLACE INTO uid_cache
                (server_name, uid, last_seen)
                VALUES (?, ?, ?)
            """, (server_name, uid, now))

        db.commit()
        return uids

    except Exception as e:
        print(f"[UID SERVER] {server_name} DOWN: {e}")
        return None

def lookup_geo(ip: str):
    if not ip:
        return None, None, None
    try:
        r = requests.get(f"http://ip-api.com/json/{ip}", timeout=5, proxies={"http": None, "https": None})
        j = r.json()
        return j.get("country"), j.get("regionName"), j.get("city")
    except:
        return None, None, None

def log_login_db(uid: str, ip: str, country: str, region: str, city: str, status: str):
    ts = int(time.time())
    cur.execute("""
        INSERT INTO login_logs (uid, ip, country, region, city, ts, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (uid, ip, country, region, city, ts, status))
    db.commit()

def sync_all_servers():
    """One-shot full sync, used on first UID check and also by loop."""
    global uid_caches, server_states
    now = int(time.time())
    for name, url in UID_SERVERS.items():
        uids = fetch_uids(name, url)

        if uids is None:
            server_states[name] = "down"
            continue
        server_states[name] = "up"
        uid_caches[name] = uids
        for uid in uids:
            cur.execute("""
                INSERT OR REPLACE INTO uid_cache (server_name, uid, last_seen)
                VALUES (?, ?, ?)
            """, (name, uid, now))
    db.commit()
    # TTL cleanup
    cur.execute("DELETE FROM uid_cache WHERE last_seen < ?", (now - UID_TTL_SECONDS,))
    db.commit()

def checkUIDStatus(uid: str):
    now = int(time.time())
    cur.execute("""
        SELECT uc.last_seen
        FROM uid_cache uc
        JOIN server_rules sr ON uc.server_name = sr.server_name
        WHERE uc.uid = ?
          AND sr.mode = 'on'
        LIMIT 1
    """, (uid,))
    row = cur.fetchone()

    if not row:
        return "NOT_FOUND"

    if row[0] < now - UID_TTL_SECONDS:
        return "EXPIRED"

    return "ACTIVE"

def inc_stat(name: str):
    cur.execute("UPDATE stats SET value = value + 1 WHERE key=?", (name,))
    db.commit()

def get_stats() -> dict:
    cur.execute("SELECT key, value FROM stats")
    return dict(cur.fetchall())

# ===================== DISCORD BOT =====================

class Bot(discord.Client):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(intents=intents)

        self.tree = app_commands.CommandTree(self)
        self.log_channels = set()
        self.dashboard_message = {}

    async def setup_hook(self):
        await self.tree.sync()

    async def on_ready(self):
        print(f"[Discord] Logged in as {self.user}")

        for guild in self.guilds:
            for channel in guild.text_channels:
                if channel.permissions_for(guild.me).send_messages:
                    self.log_channels.add(channel)
                    break

        asyncio.create_task(self.monitor_loop())
        asyncio.create_task(self.dashboard_loop())
        asyncio.create_task(cleanup_expired_uids(self))

    async def dashboard_loop(self):
        await self.wait_until_ready()

        while not self.is_closed():
            stats = get_stats()

            for guild in self.guilds:
                target_channel = None
                for ch in self.log_channels:
                    if ch.guild.id == guild.id:
                        target_channel = ch
                        break
                if not target_channel:
                    continue

                embed = discord.Embed(
                    title="🟥 UID BYPASS CONTROL PANEL",
                    color=0xE10600,
                    timestamp=discord.utils.utcnow()
                )

                embed.add_field(
                    name="📊 STATISTICS",
                    value=(
                        f"**Total Requests** ➜ `{stats.get('total', 0)}`\n"
                        f"🟢 **Allowed** ➜ `{stats.get('allowed', 0)}`\n"
                        f"🔴 **Blocked** ➜ `{stats.get('blocked', 0)}`"
                    ),
                    inline=False
                )

                server_lines = []
                for name in UID_SERVERS:
                    state = server_states.get(name, "unknown")
                    if state == "up":
                        server_lines.append(f"🟢 **{name}** — `{len(uid_caches.get(name, []))}` UIDs")
                    elif state == "down":
                        server_lines.append(f"🔴 **{name}** — OFFLINE")
                    else:
                        server_lines.append(f"⚪ **{name}** — UNKNOWN")

                embed.add_field(
                    name="🖥 UID SERVERS",
                    value="\n".join(server_lines),
                    inline=False
                )

                embed.set_footer(text="ZEN • REAL-TIME MONITORING")

                msg = self.dashboard_message.get(guild.id)
                try:
                    if msg is None:
                        self.dashboard_message[guild.id] = await target_channel.send(embed=embed)
                    else:
                        await msg.edit(embed=embed)
                except:
                    pass

            await asyncio.sleep(10)

    async def monitor_loop(self):
        global uid_caches, server_states

        while not self.is_closed():
            now = int(time.time())

            for name, url in UID_SERVERS.items():
                try:
                    uids = fetch_uids(name, url)
                except Exception as e:
                    print(f"[MONITOR] {name} crash: {e}")
                    continue

                if uids is None:
                    server_states[name] = "down"
                    continue

                server_states[name] = "up"
                uid_caches[name] = uids

                for uid in uids:
                    cur.execute("""
                        INSERT OR REPLACE INTO uid_cache (server_name, uid, last_seen)
                        VALUES (?, ?, ?)
                    """, (name, uid, now))
                db.commit()

            cur.execute(
                "DELETE FROM uid_cache WHERE last_seen < ?",
                (now - UID_TTL_SECONDS,)
            )
            db.commit()

            await asyncio.sleep(CHECK_INTERVAL)

    async def broadcast(self, msg=None, embed=None):
        for ch in self.log_channels.copy():
            try:
                if embed:
                    await ch.send(embed=embed)
                else:
                    await ch.send(msg)
            except:
                self.log_channels.discard(ch)


bot = Bot()

async def safe_defer(interaction: discord.Interaction, *, ephemeral=True) -> bool:
    try:
        if not interaction.response.is_done():
            await interaction.response.defer(ephemeral=ephemeral)
        return True
    except discord.NotFound:
        return False

async def safe_reply(interaction: discord.Interaction, content: str, *, ephemeral=True):
    try:
        if interaction.response.is_done():
            await interaction.followup.send(content, ephemeral=ephemeral)
        else:
            await interaction.response.send_message(content, ephemeral=ephemeral)
    except discord.NotFound:
        pass

# ===================== SLASH COMMANDS =====================

@bot.tree.command(name="uid", description="Check if UID exists")
async def uid_cmd(interaction: discord.Interaction, uid: str):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    exists = checkUIDExists(uid)

    await safe_reply(
        interaction,
        "✅ UID FOUND" if exists else "❌ UID NOT FOUND"
    )

@bot.tree.command(name="stats", description="Show bypass stats")
async def stats_cmd(interaction: discord.Interaction):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    s = get_stats()
    msg = (
        "📊 **Bypass Dashboard**\n"
        "━━━━━━━━━━━━━━\n"
        f"📥 Total : `{s.get('total', 0)}`\n"
        f"✅ Allowed : `{s.get('allowed', 0)}`\n"
        f"❌ Blocked : `{s.get('blocked', 0)}`\n"
    )
    await safe_reply(interaction, msg)

@bot.tree.command(name="block", description="Enable or disable blocking")
async def block_cmd(interaction: discord.Interaction, mode: str):
    global BLOCK_ENABLED

    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    BLOCK_ENABLED = (mode.lower() == "on")
    await safe_reply(
        interaction,
        f"Blocking {'✅ ON' if BLOCK_ENABLED else '❌ OFF'}"
    )

@bot.tree.command(name="addadmin", description="Add admin (owner only)")
async def addadmin_cmd(interaction: discord.Interaction, user_id: int):
    if interaction.user.id != OWNER_USER_ID:
        await safe_reply(interaction, "❌ Owner only")
        return

    if not await safe_defer(interaction):
        return

    cur.execute("INSERT OR IGNORE INTO admins VALUES (?)", (user_id,))
    db.commit()
    await safe_reply(interaction, "✅ Admin added")

@bot.tree.command(name="removeadmin", description="Remove admin (owner only)")
async def removeadmin_cmd(interaction: discord.Interaction, user_id: int):
    if interaction.user.id != OWNER_USER_ID:
        await safe_reply(interaction, "❌ Owner only")
        return

    if not await safe_defer(interaction):
        return

    cur.execute("DELETE FROM admins WHERE user_id=?", (user_id,))
    db.commit()
    await safe_reply(interaction, "✅ Admin removed")

@bot.tree.command(name="whitelist", description="Manage whitelist (add [uid] [region] [name] [expiry] or remove [uid])")
async def whitelist_cmd(interaction: discord.Interaction, action: str, uid: str, region: str = "IND", name: str = None, expiry: str = None):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if action not in ("add", "remove"):
        await safe_reply(interaction, "❌ Use add/remove")
        return
    
    # Validate region
    if action == "add" and region not in regions.REGION_LANG and region != "GLOBAL" and region != "ALL":
        valid_regions = ", ".join(list(regions.REGION_LANG.keys()))
        if region != "GLOBAL":
             await safe_reply(interaction, f"⚠️ Warning: '{region}' is not a standard region. Valid: {valid_regions}")
    
    if not await safe_defer(interaction):
        return

    if action == "add":
        # Validate expiry date format if provided
        if expiry:
            try:
                expiry_date = datetime.strptime(expiry.strip(), "%d.%m.%Y")
                # Check if date is not in the past
                if expiry_date < datetime.now():
                    await safe_reply(interaction, f"❌ Expiry date cannot be in the past: {expiry}")
                    return
            except ValueError:
                await safe_reply(interaction, f"❌ Invalid date format. Use DD.MM.YYYY (e.g., 01.02.2027)")
                return
        
        # Insert or replace to update region, name, and expiry
        cur.execute("INSERT OR REPLACE INTO whitelist (uid, region, name, expiry) VALUES (?, ?, ?, ?)", (uid, region, name, expiry))
        details = f"Region: {region}"
        if name:
            details += f" | Name: {name}"
        if expiry:
            details += f" | Expiry: {expiry}"
        await safe_reply(interaction, f"✅ Whitelist updated for `{uid}` ({details})")
    else:
        cur.execute("DELETE FROM whitelist WHERE uid=?", (uid,))
        await safe_reply(interaction, f"✅ `{uid}` removed from whitelist")
    
    db.commit()

@bot.tree.command(name="clearall", description="Remove all UIDs from the whitelist database")
async def clearall_cmd(interaction: discord.Interaction):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    cur.execute("DELETE FROM whitelist")
    removed = cur.rowcount
    db.commit()

    await safe_reply(interaction, f"✅ Cleared {removed} whitelist entr{'y' if removed == 1 else 'ies'}")

@bot.tree.command(name="listuid", description="List all whitelisted UIDs")
async def listuid_cmd(interaction: discord.Interaction):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    cur.execute("SELECT uid, region, name, expiry FROM whitelist ORDER BY uid")
    rows = cur.fetchall()
    if not rows:
        await safe_reply(interaction, "✅ Whitelist is empty")
        return

    lines = []
    for uid, region, name, expiry in rows:
        entry = f"{uid} (Region: {region}"
        if name:
            entry += f" | Name: {name}"
        if expiry:
            entry += f" | Expiry: {expiry}"
        entry += ")"
        lines.append(entry)
    text = "\n".join(lines)

    if len(text) <= 1900:
        await safe_reply(interaction, f"📄 Whitelisted UIDs ({len(rows)} total):\n{text}")
        return

    # Fall back to a file when the list is too large for a single message.
    file_obj = io.StringIO(text)
    file_obj.seek(0)
    file = discord.File(file_obj, filename="whitelist_uids.txt")

    try:
        if interaction.response.is_done():
            await interaction.followup.send("📄 Whitelisted UIDs are attached.", file=file, ephemeral=True)
        else:
            await interaction.response.send_message("📄 Whitelisted UIDs are attached.", file=file, ephemeral=True)
    except discord.NotFound:
        pass

@bot.tree.command(name="clearchat", description="Delete all messages in this channel")
async def clearchat_cmd(interaction: discord.Interaction):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    channel = interaction.channel
    if channel is None:
        await safe_reply(interaction, "❌ Channel not found")
        return

    deleted = 0
    try:
        while True:
            batch = await channel.purge(limit=100)
            if not batch:
                break
            deleted += len(batch)
            await asyncio.sleep(1)
    except Exception as e:
        await safe_reply(interaction, f"❌ Failed to clear chat: {e}")
        return

    await safe_reply(interaction, f"✅ Cleared {deleted} messages from this channel")

@bot.tree.command(name="blacklist", description="Manage blacklist")
async def blacklist_cmd(interaction: discord.Interaction, action: str, uid: str):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if action not in ("add", "remove"):
        await safe_reply(interaction, "❌ Use add/remove")
        return

    if not await safe_defer(interaction):
        return

    if action == "add":
        cur.execute("INSERT OR IGNORE INTO blacklist VALUES (?)", (uid,))
    else:
        cur.execute("DELETE FROM blacklist WHERE uid=?", (uid,))
    db.commit()

    await safe_reply(interaction, "✅ Blacklist updated")

@bot.tree.command(name="setservermode", description="Enable/disable UID server")
async def setservermode_cmd(interaction: discord.Interaction, server_name: str, mode: str):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if server_name not in UID_SERVERS:
        await safe_reply(interaction, "❌ Unknown server name")
        return

    mode = mode.lower()
    if mode not in ("on", "off"):
        await safe_reply(interaction, "❌ Mode must be on/off")
        return

    if not await safe_defer(interaction):
        return

    cur.execute(
        "UPDATE server_rules SET mode=? WHERE server_name=?",
        (mode, server_name)
    )
    db.commit()

    await safe_reply(interaction, f"✅ {server_name} set to {mode}")

@bot.tree.command(name="syncuids", description="Force UID server sync")
async def syncuids_cmd(interaction: discord.Interaction):
    if not is_admin(interaction.user.id):
        await safe_reply(interaction, "❌ No permission")
        return

    if not await safe_defer(interaction):
        return

    sync_all_servers()

    await safe_reply(interaction, "✅ UID servers synced")

# ===================== LOGIN LOGGING (DISCORD) =====================

async def log_login(
    uid: str,
    status: str,
    ip: str = None,
    country: str = None,
    city: str = None
):
    await bot.wait_until_ready()

    channel = bot.get_channel(LOGIN_LOG_CHANNEL_ID)
    if channel is None:
        print("[LOGIN LOG] Channel not found")
        return

    embed = discord.Embed(
        title="📥 LOGIN ATTEMPT",
        color=0xE10600 if "BLOCK" in status else 0x2ecc71,
        timestamp=discord.utils.utcnow()
    )

    embed.add_field(name="UID", value=f"`{uid}`", inline=False)
    embed.add_field(name="Status", value=status, inline=False)

    if ip:
        embed.add_field(name="IP", value=ip, inline=False)

    if country or city:
        embed.add_field(
            name="Location",
            value=f"{city or '?'} , {country or '?'}",
            inline=False
        )

    await channel.send(embed=embed)

def send_log(uid, status, ip=None, country=None, city=None):
    if bot.is_ready():
        asyncio.run_coroutine_threadsafe(
            log_login(uid, status, ip, country, city),
            bot.loop
        )

# ===================== MITMPROXY INTERCEPTOR =====================

class MajorLoginInterceptor:

    def request(self, flow: http.HTTPFlow) -> None:
        # Handle GetLoginData (PC logo fix - forces platform to 0)
        self._handle_get_login_data(flow)
        # Handle MajorLogin
        if flow.request.method.upper() == "POST" and "/MajorLogin" in flow.request.path:
            try:
                request_bytes = flow.request.content
                request_hex = request_bytes.hex()
                
                # Decrypt
                decrypted_bytes = aes_decrypt(request_hex)
                decrypted_hex = decrypted_bytes.hex()
                
                # Parse
                proto_json = get_available_room(decrypted_hex)
                proto_fields = json.loads(proto_json)
                
                uid = None
                access_token = None
                open_id = None
                main_active_platform = None
                version_field = None
                event_time = None

                # Extract fields
                for field_num in ["1", "2", "3"]:
                    if field_num in proto_fields and isinstance(proto_fields[field_num], dict) and "data" in proto_fields[field_num]:
                        potential_uid = str(proto_fields[field_num]["data"])
                        if potential_uid.isdigit() and len(potential_uid) > 5:
                            uid = potential_uid
                            break
                # Field 3 = event_time timestamp (carry from real request)
                if "3" in proto_fields and isinstance(proto_fields["3"], dict) and "data" in proto_fields["3"]:
                    event_time = str(proto_fields["3"]["data"])
                if "7" in proto_fields and isinstance(proto_fields["7"], dict) and "data" in proto_fields["7"]:
                    version_field = str(proto_fields["7"]["data"])
                if "29" in proto_fields and isinstance(proto_fields["29"], dict) and "data" in proto_fields["29"]:
                    access_token = str(proto_fields["29"]["data"])

                if "22" in proto_fields and isinstance(proto_fields["22"], dict) and "data" in proto_fields["22"]:
                    open_id = str(proto_fields["22"]["data"])

                if "99" in proto_fields and isinstance(proto_fields["99"], dict) and "data" in proto_fields["99"]:
                    main_active_platform = str(proto_fields["99"]["data"])
                elif "100" in proto_fields and isinstance(proto_fields["100"], dict) and "data" in proto_fields["100"]:
                    main_active_platform = str(proto_fields["100"]["data"])
                
                # Modify using template
                modified_proto = copy.deepcopy(proto_template)

                # Carry event_time from real request (field 3) — prevents stale timestamp detection
                if event_time:
                    if "3" in modified_proto and isinstance(modified_proto["3"], dict):
                        modified_proto["3"]["data"] = event_time
                    else:
                        modified_proto["3"] = {"wire_type": "string", "data": event_time}

                # Preserve client_version from original request
                if version_field:
                    if "7" in modified_proto and isinstance(modified_proto["7"], dict):
                        modified_proto["7"]["data"] = version_field
                    else:
                        modified_proto["7"] = {"wire_type": "string", "data": version_field}
                else:
                    if "7" in modified_proto and isinstance(modified_proto["7"], dict):
                        modified_proto["7"]["data"] = "1.120.3"
                    else:
                        modified_proto["7"] = {"wire_type": "string", "data": "1.120.3"}

                if "29" in modified_proto and isinstance(modified_proto["29"], dict):
                    modified_proto["29"]["data"] = access_token if access_token else modified_proto["29"].get("data", "")

                if "22" in modified_proto and isinstance(modified_proto["22"], dict):
                    modified_proto["22"]["data"] = open_id if open_id else modified_proto["22"].get("data", "")

                platform_value = main_active_platform or modified_proto.get("99", {}).get("data", "4")
                def set_platform_field(key: str, value: str):
                    wire_type = "string"
                    if key in proto_fields and isinstance(proto_fields[key], dict) and "wire_type" in proto_fields[key]:
                        wire_type = proto_fields[key]["wire_type"]
                    elif key in modified_proto and isinstance(modified_proto[key], dict) and "wire_type" in modified_proto[key]:
                        wire_type = modified_proto[key]["wire_type"]
                    modified_proto[key] = {"wire_type": wire_type, "data": value}

                set_platform_field("99", platform_value)
                set_platform_field("100", platform_value)
                print(f"[+] Fields 99/100 preserved as '{platform_value}'")

                # Re-encrypt
                proto_bytes = CrEaTe_ProTo(modified_proto)
                hex_data = encrypt_api(proto_bytes)
                flow.request.content = bytes.fromhex(hex_data)
                print("[+] Successfully modified and encrypted MajorLogin request")

            except Exception as e:
                print(f"Error processing MajorLogin request: {e}")

    def _handle_get_login_data(self, flow: http.HTTPFlow):
        """Handle /GetLoginData requests — uses proto_template1 with platform=0."""
        if flow.request.method.upper() != "POST" or "/GetLoginData" not in flow.request.path:
            return
        try:
            request_bytes = flow.request.content
            request_hex = request_bytes.hex()
            decrypted_bytes = aes_decrypt(request_hex)
            decrypted_hex = decrypted_bytes.hex()
            proto_json = get_available_room(decrypted_hex)
            proto_fields = json.loads(proto_json)

            uid = None
            access_token = None
            open_id = None
            client_version = None
            main_active_platform = None

            for field_num in ["1", "2", "3"]:
                if field_num in proto_fields and isinstance(proto_fields[field_num], dict) and "data" in proto_fields[field_num]:
                    potential_uid = str(proto_fields[field_num]["data"])
                    if potential_uid.isdigit() and len(potential_uid) > 5:
                        uid = potential_uid
                        break

            if "29" in proto_fields and isinstance(proto_fields["29"], dict) and "data" in proto_fields["29"]:
                access_token = str(proto_fields["29"]["data"])
            if "22" in proto_fields and isinstance(proto_fields["22"], dict) and "data" in proto_fields["22"]:
                open_id = str(proto_fields["22"]["data"])
            if "99" in proto_fields and isinstance(proto_fields["99"], dict) and "data" in proto_fields["99"]:
                main_active_platform = str(proto_fields["99"]["data"])
            elif "100" in proto_fields and isinstance(proto_fields["100"], dict) and "data" in proto_fields["100"]:
                main_active_platform = str(proto_fields["100"]["data"])
            if "7" in proto_fields and isinstance(proto_fields["7"], dict) and "data" in proto_fields["7"]:
                client_version = str(proto_fields["7"]["data"])

            modified_proto = copy.deepcopy(proto_template1)

            if client_version:
                if "7" in modified_proto and isinstance(modified_proto["7"], dict):
                    modified_proto["7"]["data"] = client_version
                else:
                    modified_proto["7"] = {"wire_type": "string", "data": client_version}
            else:
                if "7" in modified_proto and isinstance(modified_proto["7"], dict):
                    modified_proto["7"]["data"] = "1.120.3"
                else:
                    modified_proto["7"] = {"wire_type": "string", "data": "1.120.3"}

            if "29" in modified_proto and isinstance(modified_proto["29"], dict):
                modified_proto["29"]["data"] = access_token if access_token else modified_proto["29"].get("data", "")
            if "22" in modified_proto and isinstance(modified_proto["22"], dict):
                modified_proto["22"]["data"] = open_id if open_id else modified_proto["22"].get("data", "")

            def set_platform_field(key: str, value: str):
                wire_type = "string"
                if key in proto_fields and isinstance(proto_fields[key], dict) and "wire_type" in proto_fields[key]:
                    wire_type = proto_fields[key]["wire_type"]
                elif key in modified_proto and isinstance(modified_proto[key], dict) and "wire_type" in modified_proto[key]:
                    wire_type = modified_proto[key]["wire_type"]
                modified_proto[key] = {"wire_type": wire_type, "data": value}

            platform_value = main_active_platform or modified_proto.get("99", {}).get("data", "0")
            set_platform_field("99", platform_value)
            set_platform_field("100", platform_value)
            print(f"[+] GetLoginData fields 99/100 preserved as '{platform_value}' (preserving original platform if available)")

            proto_bytes = CrEaTe_ProTo(modified_proto)
            hex_data = encrypt_api(proto_bytes)
            flow.request.content = bytes.fromhex(hex_data)
            print("[+] Successfully modified and encrypted GetLoginData request")

        except Exception as e:
            print(f"Error processing GetLoginData request: {e}")

    def response(self, flow: http.HTTPFlow) -> None:
        global LAST_ABUSE_ALERT

        if flow.request.method.upper() != "POST":
            return
        if "majorlogin" not in flow.request.path.lower():
            return

        # ✅ total counter (SQLite)
        inc_stat("total")

        try:
            respBody = flow.response.content.hex()
            # Decode using new utils
            proto_json = get_available_room(respBody)
            proto_fields = json.loads(proto_json)
            
            uid = None
            for field_num in ["1", "2", "3"]:
                if field_num in proto_fields and isinstance(proto_fields[field_num], dict) and "data" in proto_fields[field_num]:
                    potential_uid = str(proto_fields[field_num]["data"])
                    if potential_uid.isdigit() and len(potential_uid) > 5:
                        uid = potential_uid
                        break
            
            if not uid:
                return # No UID found

            # ✅ client IP
            client_ip = None
            try:
                if flow.client_conn and flow.client_conn.peername:
                    client_ip = flow.client_conn.peername[0]
            except:
                pass

            # ✅ geo lookup (your existing helper)
            country, region, city = lookup_geo(client_ip)

            # ================= WHITELIST =================
            cur.execute("SELECT region FROM whitelist WHERE uid=?", (uid,))
            row = cur.fetchone()
            if row:
                whitelist_region = row[0]
                inc_stat("allowed")
                log_login_db(uid, client_ip, country, region, city, f"WHITELIST ({whitelist_region}) ✅")
                send_log(uid, f"WHITELIST ({whitelist_region}) ✅", client_ip, country, city)
                return

            # ================= BLACKLIST / UID CHECK =================
            cur.execute("SELECT 1 FROM blacklist WHERE uid=?", (uid,))
            blacklisted = cur.fetchone() is not None

            if blacklisted or not checkUIDExists(uid):
                inc_stat("blocked")
                blocked_times.append(time.time())

                log_login_db(uid, client_ip, country, region, city, "BLOCKED ❌")
                send_log(uid, "BLOCKED ❌", client_ip, country, city)

                # ================= ABUSE DETECTION =================
                now = time.time()
                if (
                    len(blocked_times) >= ABUSE_THRESHOLD and
                    now - blocked_times[0] < ABUSE_WINDOW and
                    now - LAST_ABUSE_ALERT > ABUSE_COOLDOWN
                ):
                    LAST_ABUSE_ALERT = now
                    send_log("SYSTEM", "🚨 HEAVY UID ABUSE DETECTED")

                # Block the response with UID verification message
                verification_message = (
                    f"[44A2FF]⧉───────────────────────────────────────────────⧉\n"
                    f"[44A2FF]⟡  INFO :   [FFFFFF] UID NOT AUTHORISED\n"
                    f"[44A2FF]⟡  TIME  :   [FFFFFF]{time.strftime('%Y-%m-%d %H:%M:%S', time.gmtime())}\n"
                    f"[44A2FF]⟡  UID     :   [FFFFFF]{uid}\n"
                    f"[44A2FF]⟡  DEV  :   [FFFFFF] Script Kittens\n"
                    f"[44A2FF]⧉───────────────────────────────────────────────⧉\n"
                ).encode()

                flow.response.content = verification_message
                flow.response.status_code = 500
                return

            # ================= ALLOWED =================
            inc_stat("allowed")
            log_login_db(uid, client_ip, country, region, city, "ALLOWED ✅")
            send_log(uid, "ALLOWED ✅", client_ip, country, city)
            # Auto-add to whitelist.json so it persists
            _add_uid_to_main_whitelist(uid)

        except Exception as e:
            print(f"Error processing MajorLogin response: {e}")

        # ===== GetAccountBriefInfoBeforeLogin nickname modifier =====
        if flow.request.method.upper() == "POST" and "/GetAccountBriefInfoBeforeLogin" in flow.request.path:
            try:
                current_response = CSGetAccountBriefInfoBeforeLoginRes_pb2.CSGetAccountBriefInfoBeforeLoginRes()
                current_response.ParseFromString(flow.response.content)
                old_nickname = current_response.nickname
                current_response.nickname = (
                    f"[c][ff0000]{old_nickname}"
                )
                new_content = current_response.SerializeToString()
                flow.response.content = new_content
                flow.response.headers["Content-Length"] = str(len(new_content))
            except Exception as e:
                print(f"[GetAccountBriefInfo] Error modifying nickname: {e}")


def _add_uid_to_main_whitelist(uid: str):
    """Add UID to whitelist.json with auto duration (365 days) if not already present."""
    try:
        from pathlib import Path
        whitelist_path = Path("whitelist.json")
        if not whitelist_path.exists():
            data = {
                "auto_whitelist_duration_days": 365,
                "description": "Auto whitelist duration in days",
                "metadata": {
                    "created": time.strftime("%Y-%m-%d"),
                    "last_updated": time.strftime("%Y-%m-%d"),
                    "unit": "days"
                },
                "whitelisted_uids": {}
            }
        else:
            with open(whitelist_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if "whitelisted_uids" not in data:
                data["whitelisted_uids"] = {}
        duration_days = float(data.get("auto_whitelist_duration_days", 365))
        expiry = int(time.time() + duration_days * 24 * 3600)
        if uid not in data["whitelisted_uids"]:
            data["whitelisted_uids"][uid] = expiry
            data.setdefault("metadata", {})["last_updated"] = time.strftime("%Y-%m-%d")
            with open(whitelist_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print(f"[Main Whitelist] Added UID {uid} with expiry {expiry}")
        else:
            print(f"[Main Whitelist] UID {uid} already present")
    except Exception as e:
        print(f"[Main Whitelist] Error adding UID {uid}: {e}")


addons = [MajorLoginInterceptor()]

# ===================== STARTUP =====================

def start_discord():
    bot.run(DISCORD_TOKEN)

if __name__ == "__main__":
    threading.Thread(target=start_discord, daemon=True).start()
    # Launch mitmdump as a subprocess - works on all platforms
    import os
    script_path = os.path.abspath("main.py").replace('\\', '\\\\')
    proc = subprocess.Popen(
        [
            sys.executable, "-c",
            f"import sys; from mitmproxy.tools.main import mitmdump; sys.argv = ['mitmdump', '-s', '{script_path}', '-p', '8082', '--listen-host', '0.0.0.0', '--set', 'block_global=false']; mitmdump()",
        ],
        env=os.environ.copy()
    )
    try:
        proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        print("[!] Stopped.")