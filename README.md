# Outforce Timer

A professional desktop timer for Windows, built with CustomTkinter.

## Features
- Count Up and Count Down modes
- Quick Duration presets: `15m`, `30m`, `45m`, `60m`
- Fine Adjust controls: `-5m`, `-1m`, `+1m`, `+5m`
- Smart action flow: `Start -> Pause -> Continue`
- `Stop & Log` and `Reset` session controls
- Daily dashboard with:
  - today-only sessions
  - newest-first ordering
  - zebra row styling
  - total time aggregation
- Stay-on-top setting
- Windows branding support:
  - window icon
  - taskbar AppUserModelID
  - dark title bar attempt (when supported)

## Tech Stack
- Python 3.8+
- CustomTkinter
- Tkinter messagebox
- `ctypes` (Windows shell/DWM integration)
- PyInstaller (for `.exe` packaging)

## Run Locally
```powershell
git clone https://github.com/utku-turan/Outforce-Vibe-Coding.git
cd Outforce-Vibe-Coding
pip install -r requirements.txt
python timer.py
```

## Build EXE
```powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --icon "logo.ico" --collect-all customtkinter --add-data "logo.ico;." --name "Outforce_Timer_1.1" timer.py
```

Build output:
- `dist\Outforce_Timer_1.1.exe`

## Logging
Session logs are written to:
- `outforce_logs.txt`

Log format:
- `Start Timestamp; End Timestamp; Mode; Duration`

Example:
- `2026-02-27 14:00:05; 2026-02-27 14:30:05; Count Down; 00:30:00`

## Project Files
- `timer.py` - main app
- `requirements.txt` - Python dependencies
- `plan.md` - project implementation plan
- `.gitignore` - release-safe ignores

## Vibe Coding Note
This app was developed with **vibe coding** for fun, using **Cursor** as the AI coding partner.

- AI assistant model used: **OpenAI GPT-5.3 Codex** (in Cursor)
- Human-led direction and iterative UI/UX refinement by Outforce team

## Copyright
Copyright (c) 2026 Outforce Tech
