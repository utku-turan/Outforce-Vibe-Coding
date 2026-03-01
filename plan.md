# Outforce Timer — Final Implemented Plan

## Overview
Outforce Timer is a professional Windows desktop app built with CustomTkinter.  
It provides two timing modes (Count Up and Count Down), structured session logging, and a daily dashboard view for same-day activity.

This document reflects the **current implemented state** of the project.

---

## Tech Stack
- Python 3.8+
- CustomTkinter
- tkinter (standard library)
- Windows-focused enhancements via `ctypes`

---

## Branding & Theme (Implemented)
- Window title: `Outforce Timer`
- Dark UI base background: `#0d0d0d`
- Single radiant red accent (normalized): `#FF3131`
- Red accent is used consistently for:
  - Primary action button
  - Mode selected state
  - Dashboard header labels (`Today's Sessions`, `Total Time`)
- Optional window icon support:
  - Loads `logo.ico` with safe fallback (`try/except`)
- Windows taskbar identity fix:
  - `SetCurrentProcessExplicitAppUserModelID`
- Windows dark title bar attempt:
  - DWM attribute fallback for builds using ID `20` or `19`

---

## Core UI Layout (Implemented)

1. **Top**
   - Segmented mode switch:
     - `Count Up`
     - `Count Down`

2. **Primary Display**
   - Large digital read-only display (`HH:MM:SS`)
   - Styled as a console-like digital output

3. **Count Down Controls** (visible only in Count Down)
   - `Quick Duration` (single row):
     - `15m`, `30m`, `45m`, `60m`
   - `Fine Adjust` (single row):
     - `-5m`, `-1m`, `+1m`, `+5m`

4. **Session Action Buttons**
   - Smart button:
     - `Start` → `Pause` → `Continue`
   - `Stop & Log`
   - `Reset`

5. **Daily Dashboard**
   - Header row:
     - Left: `Today's Sessions`
     - Right: `Total Time: HH:MM:SS`
   - Read-only `CTkTextbox` with zebra rows

6. **Settings**
   - `Stay on Top` checkbox in dedicated Settings panel

---

## Timer Behavior (Implemented)

### Count Up
- Starts from `00:00:00`
- Display remains read-only
- Smart button controls run/pause/continue

### Count Down
- Default preset: `00:15:00`
- Duration can be set only via Quick Duration / Fine Adjust controls
- Controls lock while running/paused and unlock on stop/reset/finish
- Prevents invalid start at `00:00:00` with warning dialog

### Mode Switching
- Switching modes during an active session:
  - safely stops timer
  - clears active session markers
  - prevents state leakage between modes

---

## Logging (Implemented)

Log file: `outforce_logs.txt`

### Log write triggers
- `Stop & Log` (when running or paused)
- Automatic when Count Down reaches zero

### Log format
Semicolon-separated, 4 columns:

`Start Timestamp; End Timestamp; Mode; Duration`

Example:

`2026-02-27 14:00:05; 2026-02-27 14:30:05; Count Down; 00:30:00`

### Session timestamps
- `start_timestamp` captured on first `Start`
- `end_timestamp` captured on log write
- Session timestamp is cleared on stop/reset/mode-reset flows

### File safety
- Log write wrapped with `try/except OSError`
- User-facing error dialog on failure

---

## Daily Dashboard (Implemented)

`update_dashboard()` logic:
- Reads today date (`YYYY-MM-DD`)
- Loads `outforce_logs.txt`
- Filters today-only lines
- Displays records newest-first as:
  - `HH:MM:SS -> HH:MM:SS | HH:MM:SS`
- Computes and displays `Total Time` from all today durations
- Fallback message when no records:
  - `No sessions recorded yet today.`

### Refresh behavior
- Called at app startup
- Called automatically after each successful log write

---

## Stability & QA Hardening (Implemented)
- Single active timer loop protection via cancellable `after` handle
- Central timer cancellation helper for pause/end/reset/close
- Safe window close handler to cancel callbacks before destroy
- Fallback-safe dashboard rendering and tag styling
- Frozen executable compatibility:
  - `get_app_dir()` for writable runtime path
  - `get_resource_path()` for bundled resources (`_MEIPASS`)
- Default countdown duration centralized:
  - `DEFAULT_COUNTDOWN_SECONDS = 15 * 60`

---

## Build & Packaging

### Dependency
- `requirements.txt`
  - `customtkinter>=5.2.0`

### Recommended build command
```powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --icon "logo.ico" --collect-all customtkinter --add-data "logo.ico;." --name "Outforce_Timer_1.0" timer.py
```

### Output
- `dist\Outforce_Timer_1.0.exe`

---

## Project Structure (Current)
```text
OutforceTimer/
├── timer.py
├── requirements.txt
├── plan.md
├── outforce_logs.txt
└── logo.ico (optional, recommended for branding)
```

---

## Current Status
- Functional desktop app complete
- Branding and visual hierarchy applied
- Session logging and daily dashboard implemented
- Stability and packaging-readiness improvements completed
