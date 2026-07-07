# Virtual Fisher Automator 🎣

**Author**: exploriot  
**Version**: 2.1.0-STABLE

> 🛡️ **Developer Note:** I engineered this project to demonstrate advanced automation concepts, and I'm releasing it open-source for the community. This is strictly for personal use—do not monetize my code, and keep the credits intact. If you paid for this, you purchased stolen open-source code. Use responsibly.

An undetectable, multi-threaded WebSocket sniffer and automation suite for Virtual Fisher. Built specifically for ghost-mode farming and engineered to bypass complex anti-bot detection systems on Discord.

---

## ⚡ Core Features

- **Direct Gateway Sniffing**: Bypasses traditional, easily detected OCR or screen reading methods by intercepting Discord WebSocket packets in real-time.
- **True Multi-Threading Architecture**: Run 1 or 100 accounts concurrently from a single script. Each account maintains its own isolated session and WebSocket stream.
- **Global Kill-Switch Interlock**: If *any* account detects a CAPTCHA or anomaly, the entire fleet freezes instantaneously via a shared thread event to prevent chain bans.
- **Master-Admin Remote Resume**: Unpause your entire bot net remotely via a single `!res` authorized chat command from your master account.
- **Heuristic Human Jitter**: Injects randomized reaction buffers, custom `X-Super-Properties` fingerprint spoofing, and pattern-breaking micro-stagnations. Defeats fixed-pattern behavioral analysis.

---

## 🚀 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/exploriot/Virtual-Fisher-Automator.git
   cd Virtual-Fisher-Automator
   ```

2. **Install required dependencies**:
   ```bash
   pip install requests websocket-client python-dotenv
   ```

3. **Configure the Environment**:
   - Rename `demo_config.json` to `config.json`.
   - Edit `config.json` to include your account tokens, session IDs, and target Discord parameters.
   - **Crucial**: Ensure you operate within a private, sandboxed Discord server where you own the permissions. 
   - *Note on IDs*: To find your `master_ping_id` or `guild_id`, enable Developer Mode in your Discord settings, then right-click your profile or server name and click "Copy ID".

4. **Launch the Fleet**:
   ```bash
   python fih.py
   ```

---

## ⚙️ Configuration Structure (`config.json`)

```json
{
    "webhook_url": "YOUR_DISCORD_WEBHOOK_URL_FOR_ALERTS",
    "accounts": [
        {
            "username": "MyMainAccount",
            "token": "DISCORD_TOKEN",
            "session_id": "DISCORD_SESSION_ID",
            "cooldown": 2.4
        }
    ],
    "bot": {
        "application_id": "574652751745777665",
        "command_id": "912432960643416115",
        "command_version": "1207457860208824332",
        "profile_cmd_id": "",
        "inventory_cmd_id": "",
        "sell_cmd_id": ""
    },
    "farming": {
        "guild_id": "TARGET_SERVER_ID",
        "channels": ["TARGET_CHANNEL_ID"],
        "account_username": "ExploRiot",
        "master_ping_id": "YOUR_PERSONAL_USER_ID_FOR_ADMIN_COMMANDS"
    },
    "spoofing": {
        "super_properties": {
            "os": "Windows",
            "browser": "Discord Client",
            "release_channel": "stable",
            "client_version": "1.0.9015",
            "os_version": "10.0.19045",
            "os_arch": "x64",
            "system_locale": "en-US",
            "client_build_number": 213426,
            "native_build_number": 34857,
            "client_version_string": "1.0.9015"
        },
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) discord/1.0.9015 Chrome/108.0.5359.215 Electron/22.3.2 Safari/537.36"
    }
}
```

### 📋 Configuration Breakdown

**Global Settings**
- `webhook_url`: (Optional) Your Discord Webhook URL. If the bot detects a CAPTCHA or anomaly, it will instantly send a ping to this webhook so you can manually unpause it via your phone. You can create a webhook in your server settings under Integrations -> Webhooks.

**Account Array (`accounts`)**
You can add as many objects to this array as you want. Each one represents a unique farming thread.
- `username`: A recognizable name for your terminal logs (e.g., "MainAcc" or "StorageAlt").
- `token`: **CRITICAL.** Your raw Discord authentication token. *Never share this.* To get it: open Discord in a browser, hit `F12` (Network tab), send a message, and look for the `Authorization` header in the request details.
- `session_id`: Required for WebSocket communication. To get it, check the Network tab in Discord while loading the page and look for a `session_id` in the gateway or typing payloads (it looks like a 32-character hash).
- `cooldown`: The base delay (in seconds) between commands. The script will add random human jitter on top of this number. 

**Bot Routing (`bot`)**
*Leave these alone unless the Virtual Fisher bot updates its command IDs.*
- `application_id`, `command_id`, `command_version`: These are the hardcoded Discord Slash Command signatures for the `/fish` command. 

**Farming Architecture (`farming`)**
- `guild_id`: The ID of the private server where you are farming. Right-click your server icon -> Copy Server ID.
- `channels`: An array of channel IDs where the bot is allowed to send commands. Right-click the text channel -> Copy Channel ID.
- `account_username`: The main account username (for logging purposes).
- `master_ping_id`: **CRITICAL.** Your personal Discord User ID. If the bot freezes due to a CAPTCHA, it will only unpause if a user with *this exact ID* types `!res` in the chat. Right-click your profile -> Copy User ID.

**Anti-Detection (`spoofing`)**
- `super_properties` & `user_agent`: These are hardcoded browser headers that trick Discord into thinking the bot's raw API requests are coming from a legitimate Google Chrome browser running on Windows 10. *Do not modify these unless you know what you are doing.*

---

## ⚠️ Disclaimer

This tool is designed as an educational proof-of-concept demonstrating how to analyze and interact with Discord's undocumented Gateway API and bypass heuristic detection algorithms. Using automated scripts on Discord violates their Terms of Service. **The author (exploriot) assumes no responsibility for account terminations or bans resulting from the use of this software.** Use at your own risk.
