# System Utils Client

`systemutils-client` is a lightweight daemon that collects system health data (OS info, disk encryption, update status, antivirus, and sleep settings) and periodically reports it to a backend API.  
It is designed to run in the background and integrate with a **backend service** and a **dashboard frontend** for monitoring system health across multiple machines.

---

## 🚀 Features
- Collects:
  - OS type and update status
  - Disk encryption status
  - Antivirus activity
  - Inactivity sleep/timeout settings
- Runs as a **daemon** in the background
- Sends health data to backend every **15–60 minutes**
- Configurable via CLI or environment variables
- Logs stored locally in `systemutils-client.log`

---

## 📦 Requirements
- Python **3.8+**
- Backend & Frontend service (FastAPI/postgres and an html file) →
```bash
 https://github.com/arjun3649/SystemUtility-backend-frontend
 ```


---

## 🔧 Installation

### 1. Install from GitHub Release
Download the latest wheel (`.whl`) from the [Releases page](https://github.com/your-org/systemutils-client/releases) and install:

```bash
pip install https://github.com/your-org/systemutils-client/releases/download/v0.1.0/systemutils_client-0.1.0-py3-none-any.whl


2. Verify installation 
```bash
pip show systemutils-client
```

You should see package details.

▶️ Usage

Once installed, run the client from anywhere:
``` bash
systemutils-client --interval 1800 --backend http://localhost:8000/api/health-check

Options

--interval <seconds> → Interval between health checks (default: 1800 = 30 min)

Must be between 900 (15 min) and 3600 (60 min)

--backend <url> → Backend API endpoint

Example
systemutils-client --interval 3600 --backend http://your-server.com/api/machines
```
⚙️ Environment Variables (optional)

Instead of CLI flags, you can set:
```bash
export SYSTEMUTILS_INTERVAL=1800
export SYSTEMUTILS_BACKEND=http://localhost:8000/api/health-check
```

Then just run:
```bash
systemutils-client
```

🐛 Common Issues
❌ Error: systemutils-client not recognized

If you see:
``` bash
systemutils-client : The term 'systemutils-client' is not recognized as the name of a cmdlet, function, script file, or operable program.
```

This means Python’s Scripts directory is not in your PATH.

✅ Fix (Windows PowerShell):
```bash
setx PATH "$($env:PATH);C:\Users\<your-user>\AppData\Roaming\Python\Python311\Scripts"

```
✅ Fix (Linux/macOS – add to ~/.bashrc or ~/.zshrc):
```bash
export PATH="$HOME/.local/bin:$PATH"
```

Then restart your terminal.