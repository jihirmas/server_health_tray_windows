# Health Check Icons

A lightweight Windows system tray app that monitors multiple REST API health endpoints simultaneously. Each service gets its own icon — color tells you everything at a glance, no need to open a dashboard.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

---

## How it looks

![Three service icons in the system tray](assets/tray-overview.png)

Each service appears as a colored circle with a letter in your system tray:

| Color | Meaning |
|-------|---------|
| Green | Endpoint responded with HTTP 2xx |
| Red   | Non-2xx response or connection failed |
| Gray  | App is starting up |

Hover over an icon to see the last status and check time:

![Tooltip showing service name, HTTP status, and last check time](assets/tray-tooltip.png)

Right-click any icon for **Check now** or **Exit** (exits all icons at once):

![Right-click context menu](assets/tray-menu.png)

When a service goes down, the icon turns red immediately on the next check:

![Red icon showing a failed endpoint](assets/tray-error.png)

---

## Features

- One tray icon per service — monitor as many endpoints as you want
- Color-only status — no cluttered text, no popups
- Custom single-letter label per service (any character)
- Checks every 30 seconds automatically
- **Check now** option to force an immediate check
- Tooltip shows service name, last HTTP status, and last check time
- Runs silently — no console window, no dock icon
- Graceful shutdown via right-click Exit

---

## Requirements

- Windows 10 or 11
- Python 3.10 or newer ([python.org](https://www.python.org/downloads/))

---

## Installation

### 1. Clone the repository

```bat
git clone https://github.com/your-username/health-check-icons.git
cd health-check-icons
```

### 2. Create a virtual environment

```bat
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bat
pip install -r requirements.txt
```

### 4. Configure your services

```bat
copy services.example.json services.json
```

Open `services.json` and replace the example entries with your own endpoints:

```json
[
  {
    "name": "api",
    "letter": "A",
    "url": "https://your-api.example.com/health"
  },
  {
    "name": "worker",
    "letter": "W",
    "url": "https://your-worker.example.com/health"
  }
]
```

| Field    | Description                                                   |
|----------|---------------------------------------------------------------|
| `name`   | Display name shown in the tooltip                             |
| `letter` | Single character shown on the icon (A–Z, 1–9, emoji, etc.)  |
| `url`    | Full URL of the health endpoint (any 2xx response = healthy) |

> `services.json` is listed in `.gitignore` — your private endpoints will never be committed.

### 5. Run

```bat
venv\Scripts\pythonw.exe server_health_tray.py
```

Icons will appear in the system tray within a few seconds.

---

## Run at Windows Startup

### Option A — Startup folder (simplest)

1. Press **Win + R**, type `shell:startup`, press **Enter**.
2. Right-click inside the folder → **New → Shortcut**.
3. Set the target to:
   ```
   "C:\full\path\to\venv\Scripts\pythonw.exe" "C:\full\path\to\server_health_tray.py"
   ```
4. Set **Start in** to:
   ```
   C:\full\path\to\health-check-icons
   ```
5. Name the shortcut **Health Check Icons** and click **Finish**.

The app now launches automatically every time you log in.

### Option B — Launcher script (recommended)

The included `start.vbs` launches the app silently using relative paths, so it works even if you move the folder.

1. Double-click `start.vbs` to test that it works.
2. Press **Win + R**, type `shell:startup`, press **Enter**.
3. Create a shortcut to `start.vbs` in the startup folder (right-click → **Create shortcut**, then move the shortcut).

> To stop the app, right-click any tray icon and choose **Exit**.

### Option C — Task Scheduler (most reliable)

Best if you want the app to survive logouts or run in restricted environments.

1. Open **Task Scheduler** (search in Start).
2. Click **Create Basic Task**.
3. Name: `Health Check Icons`
4. Trigger: **When I log on**
5. Action: **Start a program**
   - Program: `C:\full\path\to\venv\Scripts\pythonw.exe`
   - Arguments: `"C:\full\path\to\server_health_tray.py"`
   - Start in: `C:\full\path\to\health-check-icons`
6. Finish. Check **Open the Properties dialog** and enable **Run only when user is logged on**.

---

## Configuration Reference

### services.json format

```json
[
  {
    "name": "string — display name in tooltip",
    "letter": "single character shown on the icon",
    "url": "https://full-url-to-health-endpoint"
  }
]
```

- Add as many entries as you need — one tray icon is created per entry.
- The app expects any **HTTP 2xx** response to mean healthy. Non-2xx or connection errors turn the icon red.
- To change the check interval, edit `CHECK_INTERVAL_SECONDS` at the top of `server_health_tray.py`.

---

## Project Structure

```
health-check-icons/
├── server_health_tray.py       # Main application
├── services.example.json       # Config template (committed)
├── services.json               # Your services (gitignored)
├── start.vbs                   # Silent launcher for Windows startup
├── requirements.txt
├── LICENSE
├── assets/                     # Screenshots for README
└── tests/
    └── test_server_health_tray.py
```

---

## Running Tests

```bat
venv\Scripts\activate
pytest tests/ -v
```

---

## Troubleshooting

**Icons don't appear at startup**
Check that the paths in your shortcut or `start.vbs` are correct. The `venv` folder must be inside the project directory.

**Icons stay gray permanently**
The app checks within a few seconds of appearing. If they stay gray, your endpoints may be unreachable. Try **Check now** from the right-click menu and hover over the icon to see the last status message.

**"services.json not found" dialog on startup**
Copy `services.example.json` to `services.json` in the same folder as `server_health_tray.py`.

**The app starts but I can't see the icons**
Windows may hide tray icons. Click the `^` arrow in the taskbar to expand the system tray and look for the icons there. You can drag them to the visible area.

---

## Contributing

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/my-feature`
3. Make your changes and add tests
4. Open a pull request

---

## License

MIT — see [LICENSE](LICENSE).
