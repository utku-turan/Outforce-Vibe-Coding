# Outforce-Vibe-Coding
A collection of tools developed by Outforce Technologies using AI-assisted vibe coding.

## Project 01: Outforce Timer (v1.1)
A standalone Windows desktop application for precise time-tracking and session logging.

### 🛠 Technical Specifications
- **Core:** Python 3.12
- **UI Framework:** `customtkinter` (High-DPI support)
- **Persistence:** Local CSV/Semicolon-separated logging (`outforce_logs.txt`)
- **Build Tool:** PyInstaller (Standardized for Windows 10/11)

### ✨ Key Implementation Details
- **Dynamic Masking:** Input validation for `HH:MM:SS` format.
- **State Persistence:** Captures `start_timestamp` in memory to ensure audit integrity across pause/resume cycles.
- **Automated Dashboarding:** Real-time filtering of local log files to display current-day sessions via a non-editable text buffer.
- **Always-on-Top:** Toggles `wm_attributes("-topmost", True)` for continuous visibility during deep-work.

### 🚀 Local Development

1. **Clone & Setup**
   ```bash
   git clone [https://github.com/utku-turan/Outforce-Vibe-Coding.git](https://github.com/utku-turan/Outforce-Vibe-Coding.git)
   cd Outforce-Vibe-Coding
   ``` 
   
2. **Install Dependencies**
   ```bash
   pip install customtkinter
   ```

3. **Run Application**
   ```bash
   python timer.py
   ```

📦 Build Instructions
   To compile the standalone .exe with branding assets:
   ```bash
   python -m PyInstaller --onefile --windowed --icon "logo.ico" --collect-all customtkinter --name "Outforce_Timer_v1.1" timer.py
   ```


⚖️ License & Credits
- Vibe-coded by Outforce Technologies via Cursor.
- Distributed under the MIT License.
- © 2026 Outforce Technologies, Munich.
