import requests
import time
import random
import sys
import io
import threading
import json
import websocket
import base64
import os
from dotenv import load_dotenv

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

# ==========================================
# virtual fisher automator by exploriot
# ==========================================
# run this in a private server tbh
# set up guild and channel in config.json
# so discord doesnt nuke your acc instantly lol
# ==========================================

load_dotenv()

with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

WEBHOOK_URL = config.get("webhook_url", "")

# load basic shit from config
GUILD_ID = config["farming"]["guild_id"]
MASTER_PING_ID = config["farming"]["master_ping_id"]
FARMING_ACCOUNT_USERNAME = config["farming"]["account_username"]
CHANNELS = config["farming"]["channels"]

# bot commands ids and stuff
APPLICATION_ID = config["bot"]["application_id"]
COMMAND_ID = config["bot"]["command_id"]
COMMAND_VERSION = config["bot"]["command_version"]

# spoofing info so discord thinks we legit
super_properties = config["spoofing"]["super_properties"]
user_agent = config["spoofing"]["user_agent"]

def run_farm_bot(username, token, initial_session_id, cooldown_limit):
    """
    makes a new thread for each acc
    connects to gateway to sniff packets
    adds random delays so it looks like a real person clicking tbh
    """
    headers = {
        "Authorization": token,
        "Content-Type": "application/json",
        "User-Agent": user_agent,
        "X-Super-Properties": base64.b64encode(json.dumps(super_properties).encode()).decode(),
        "X-Discord-Locale": "en-US",
        "X-Debug-Options": "bugReporterEnabled",
        "Origin": "https://discord.com"
    }

    channel_names_cache = {}
    
    # keep track of where we at for this specific acc
    state = {
        "latest_fish_button_id": None,
        "latest_message_id": None,
        "session_id": initial_session_id
    }

    def get_channel_name(channel_id):
        """gets channel name and caches it so we dont spam api"""
        if channel_id in channel_names_cache:
            return channel_names_cache[channel_id]
            
        url = f"https://discord.com/api/v9/channels/{channel_id}"
        try:
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                name = response.json().get("name", "unknown-channel")
                channel_names_cache[channel_id] = name
                return name
        except Exception:
            pass
        return "unknown-channel"

    def generate_nonce():
        """makes a nonce like the real discord client does"""
        return str((int(time.time()) * 1000 - 1420070400000) << 22)

    def send_slash_command(channel_id, cmd_id=COMMAND_ID, cmd_name="fish"):
        """sends slash command to the api"""
        url = "https://discord.com/api/v9/interactions"
        payload = {
            "type": 2,
            "application_id": APPLICATION_ID,
            "guild_id": GUILD_ID,
            "channel_id": channel_id,
            "session_id": state["session_id"],
            "data": {
                "version": COMMAND_VERSION,
                "id": cmd_id,
                "name": cmd_name,
                "type": 1,
                "options": [],
                "application_command": {
                    "id": cmd_id,
                    "application_id": APPLICATION_ID,
                    "version": COMMAND_VERSION,
                    "default_member_permissions": None,
                    "type": 1,
                    "nsfw": False,
                    "name": cmd_name,
                    "description": "Virtual Fisher command",
                    "dm_permission": True,
                    "contexts": None
                },
                "attachments": []
            },
            "nonce": generate_nonce()
        }
        
        try:
            response = requests.post(url, headers=headers, json=payload)
            return response.status_code == 204
        except Exception:
            return False

    def send_button_click(channel_id, message_id, custom_id):
        """clicks the fish again button lol"""
        url = "https://discord.com/api/v9/interactions"
        payload = {
            "type": 3,
            "nonce": generate_nonce(),
            "guild_id": GUILD_ID,
            "channel_id": channel_id,
            "message_flags": 32768,
            "message_id": message_id,
            "application_id": APPLICATION_ID,
            "session_id": state["session_id"],
            "data": {
                "component_type": 2,
                "custom_id": custom_id
            }
        }
        try:
            response = requests.post(url, headers=headers, json=payload)
            return response.status_code == 204
        except Exception:
            return False

    # --- ws gateway sniffer ---
    def on_message(ws, message):
        """reads ws msgs as they come in"""
        data = json.loads(message)
        
        # ignore heartbeat acks
        if data.get("op") == 11:
            return
            
        # got hello msg, gotta start sending heartbeats and identify
        if data.get("op") == 10:
            heartbeat_interval = data["d"]["heartbeat_interval"] / 1000
            
            def send_heartbeat():
                while True:
                    time.sleep(heartbeat_interval)
                    try:
                        ws.send(json.dumps({"op": 1, "d": None}))
                    except:
                        break
                    
            threading.Thread(target=send_heartbeat, daemon=True).start()
            
            payload = {
                "op": 2,
                "d": {
                    "token": token,
                    "properties": super_properties
                }
            }
            ws.send(json.dumps(payload))
            
        # grab session id when ready
        if data.get("t") == "READY":
            state["session_id"] = data["d"]["session_id"]
            print(f"[NETWORK] WebSocket session established for {username}. Synchronized Session ID.")
            
        # check msgs for captchas or buttons
        if data.get("t") == "MESSAGE_CREATE" or data.get("t") == "MESSAGE_UPDATE":
            msg = data["d"]
            author_id = msg.get("author", {}).get("id")
            
            # check if master admin typed !res
            if msg.get("content", "").lower() == "!res" and str(msg.get("channel_id")) in CHANNELS:
                if msg.get("author", {}).get("id") == "819477529135153155":
                    if global_captcha_event.is_set():
                        print(f"\n[SYSTEM] Received authorization override. Disengaging global thread lock...")
                        global_captcha_event.clear()
                    return
                
            if author_id == APPLICATION_ID:
                msg_dump = json.dumps(msg).lower()
                
                # oh shit captcha check
                if "anti-bot" in msg_dump or "/verify" in msg_dump:
                    is_dm = "guild_id" not in msg
                    msg_channel = str(msg.get("channel_id"))
                    is_our_channel = msg_channel in CHANNELS
                    
                    if is_dm or is_our_channel:
                        location = "DM" if is_dm else f"Channel {msg_channel}"
                        print(f"\n\n[FATAL] Behavioral anomaly flagged in {location} [Account: {username}].")
                        global_captcha_event.set()
                        
                        if WEBHOOK_URL:
                            ping = f"<@{MASTER_PING_ID}> " if MASTER_PING_ID else ""
                            try:
                                requests.post(WEBHOOK_URL, json={
                                    "content": f"{ping}[SECURITY ALERT] Anti-bot trigger detected in {location} for `{username}`. System halted. Await administrator override via `!res`."
                                })
                            except Exception:
                                pass
                    else:
                        print(f"\n[TRACE] Ignored out-of-scope validation challenge...")
                
                # look for fish again button
                if str(msg.get("channel_id")) in CHANNELS:
                    components = msg.get("components", [])
                    
                    def extract_interaction_hashes(comps):
                        for comp in comps:
                            if "components" in comp:
                                extract_interaction_hashes(comp["components"])
                            elif comp.get("type") == 2:
                                custom_id = comp.get("custom_id", "")
                                label = comp.get("label", "").lower()
                                
                                if "fish" in label or "fish" in custom_id.lower() or "catch" in custom_id.lower():
                                    state["latest_fish_button_id"] = custom_id
                                    state["latest_message_id"] = msg.get("id")
                                    
                    extract_interaction_hashes(components)

    def on_error(ws, error):
        print(f"[ERROR] WebSocket connection exception: {error}")

    def on_close(ws, close_status_code, close_msg):
        print(f"[NETWORK] WebSocket stream terminated for {username}.")

    def on_open(ws):
        print(f"[NETWORK] Socket established with gateway.discord.gg [Account: {username}]")

    def start_sniffer():
        while True:
            ws = websocket.WebSocketApp("wss://gateway.discord.gg/?v=9&encoding=json",
                                        on_open=on_open,
                                        on_message=on_message,
                                        on_error=on_error,
                                        on_close=on_close)
            ws.run_forever()
            time.sleep(5)

    threading.Thread(target=start_sniffer, daemon=True).start()
    time.sleep(2)

    # stats
    commands_sent = 0
    total_casts_since_break = 0

    # random break timers
    break_threshold = random.randint(50, 90)
    current_channel = random.choice(CHANNELS)
    channel_name = get_channel_name(current_channel)
    print(f"[WORKER] Process allocated for {username} in routing channel {channel_name} ({current_channel})")

    while True:
        # if another acc got a captcha freeze thid one too
        if global_captcha_event.is_set():
            reaction_delay = random.uniform(1.5, 3.5)
            print(f"[TRACE] Thread {username} entering latency buffer ({reaction_delay:.2f}s) prior to suspension.")
            time.sleep(reaction_delay)
            
            print("\n" + "="*60)
            print(f"[CRITICAL] EXECUTION HALTED DUE TO SECURITY INTERRUPT [Thread: {username}]")
            print("="*60)
            print("Awaiting explicit administrator command ('!res') via authorized console...")
            
            while global_captcha_event.is_set():
                time.sleep(1.0)
                
            print(f"[SYSTEM] Authorization verified. Restoring thread {username} to nominal state.")
            print("="*60 + "\n")
            
            state["latest_fish_button_id"] = None
            time.sleep(2.0)
            
        # sometimes act like checking profile
        if random.random() < 0.05:
            reading_time = random.uniform(2.5, 6.0)
            print(f"[BEHAVIORAL] Simulating user statistics polling for {reading_time:.2f}s...")
            time.sleep(reading_time)
            
        # click button if we have it otherwise slash cmd
        if state["latest_fish_button_id"] and state["latest_message_id"]:
            print(f"[ACTION] Dispatching Component Interaction (ID: {state['latest_fish_button_id'][-8:]}) [Thread: {username}]")
            success = send_button_click(current_channel, state["latest_message_id"], state["latest_fish_button_id"])
            state["latest_fish_button_id"] = None
        else:
            print(f"[ACTION] Dispatching Application Command Interaction [Thread: {username}]")
            success = send_slash_command(current_channel)
            
        if success:
            print(f"[SUCCESS] Payload accepted by REST API. [{username}]")
        else:
            print(f"[WARNING] Payload rejected. Verifying authentication parameters. [{username}]")
        
        commands_sent += 1
        total_casts_since_break += 1
        
        # take a random long break to look human
        if total_casts_since_break >= break_threshold:
            break_duration = random.uniform(15.0, 45.0)
            print("\n" + "-"*50)
            print(f"[BEHAVIORAL] Inducing pattern break for {break_duration:.2f}s on thread {username}.")
            print("-" * 50 + "\n")
            time.sleep(break_duration)
            
            total_casts_since_break = 0
            break_threshold = random.randint(50, 90)
        
        # figure out sleep time with some jitter
        actual_sleep = (cooldown_limit + 0.05) + random.uniform(0.0, 0.2)
        print(f"[WORKER] Thread {username} suspending execution for {actual_sleep:.2f}s...\n")
        
        # sleep in small chunks so we can pause instantly if captcha hits
        sleep_chunks = int(actual_sleep / 0.1)
        for _ in range(sleep_chunks):
            if global_captcha_event.is_set():
                break
            time.sleep(0.1)

# --- boot ---
print("\n" + "="*50)
print("Virtual Fisher Automator by ExploRiot")
print("System Version: 2.1.0-STABLE")
print("Architecture: Multi-Threaded / Asynchronous Gateway")
print("="*50 + "\n")

# event to pause all threads at once
global_captcha_event = threading.Event()

accounts = config.get("accounts", [])

if not accounts:
    print("[FATAL] Configuration node 'accounts' missing or empty in config.json.")
    sys.exit(1)

threads = []

for idx, account_data in enumerate(accounts):
    username = account_data.get("username", f"Node-{idx+1}")
    token = account_data.get("token", "")
    session_id = account_data.get("session_id", "")
    cooldown = account_data.get("cooldown", 3.0)
    
    if not token:
        print(f"[ERROR] Corrupted configuration block for {username}. Skipping allocation.")
        continue
            
    print(f"[INIT] Allocating Thread for {username} | Base Latency: {cooldown}s")
    
    t = threading.Thread(target=run_farm_bot, args=(username, token, session_id, cooldown), daemon=True)
    t.start()
    threads.append(t)

try:
    print("\n[SYSTEM] All threads operational. Entering main event loop.\n")
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n[SYSTEM] Received SIGINT. Terminating all background processes gracefully...")
