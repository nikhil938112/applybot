# 🚀 ApplyBot — Complete Setup Guide

## Prerequisites
- Python 3.10+
- Node.js 18+
- Git
- VS Code

---

## Step 1: Open in VS Code

```bash
# Clone your repo (after pushing to GitHub)
git clone https://github.com/YOUR_USERNAME/applybot.git
cd applybot
code .
```

---

## Step 2: Backend Setup

Open VS Code terminal (`Ctrl+`` `) and run:

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium
```

### Configure your credentials

```bash
cp .env.example .env
```

Now open `.env` in VS Code and fill in:
```
ANTHROPIC_API_KEY=sk-ant-...      # from console.anthropic.com
LINKEDIN_EMAIL=you@email.com
LINKEDIN_PASSWORD=yourpassword
NAUKRI_EMAIL=you@email.com
NAUKRI_PASSWORD=yourpassword
INDEED_EMAIL=you@email.com
INDEED_PASSWORD=yourpassword
```

### Update your profile

Edit `backend/data/profile.json` with your real details:
- Your name, email, phone, location
- Skills list
- Expected CTC, experience
- Job title keywords, preferred locations

### Upload your resume

Place your resume PDF at: `backend/data/resume.pdf`

---

## Step 3: Frontend Setup

Open a **new terminal** in VS Code (`+` button):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

---

## Step 4: Start the Backend API

In the first terminal (with venv active):

```bash
cd backend
python main.py --api
```

This starts the API at http://localhost:8000.
The frontend will now show "Connected" status.

---

## Step 5: Run the Bot

**Option A — From the Web UI:**
Click **▶ Start Auto-Apply** in the sidebar.

**Option B — From terminal:**
```bash
# All platforms
python main.py

# Specific platforms only
python main.py --platforms linkedin naukri

# Test without applying (dry run)
python main.py --dry-run

# Check your stats
python main.py --stats
```

---

## Running Both Servers in VS Code

Use VS Code's **Split Terminal** to run both at once:

| Terminal 1 (Backend API) | Terminal 2 (Frontend) |
|---|---|
| `cd backend && python main.py --api` | `cd frontend && npm run dev` |

Or use the VS Code Tasks below.

---

## VS Code Tasks (Optional)

Create `.vscode/tasks.json`:

```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Start Backend API",
      "type": "shell",
      "command": "cd backend && venv/Scripts/activate && python main.py --api",
      "group": "build",
      "presentation": { "panel": "new" }
    },
    {
      "label": "Start Frontend",
      "type": "shell",
      "command": "cd frontend && npm run dev",
      "group": "build",
      "presentation": { "panel": "new" }
    }
  ]
}
```

---

## Push to GitHub

```bash
# From project root
git init
git add .
git commit -m "feat: ApplyBot initial setup"

# Create repo on github.com, then:
git remote add origin https://github.com/YOUR_USERNAME/applybot.git
git branch -M main
git push -u origin main
```

⚠️ **Make sure `.env` is in `.gitignore`** before pushing! Your credentials must never be committed.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError` | Make sure venv is activated |
| `playwright install` fails | Run as administrator / sudo |
| LinkedIn blocks login | Set `HEADLESS=false` in `.env`, solve CAPTCHA manually once |
| Bot applies too fast | Increase `MIN_DELAY` and `MAX_DELAY` in `.env` |
| Frontend shows "Backend offline" | Start `python main.py --api` in backend terminal |
| Resume not found | Place PDF at `backend/data/resume.pdf` |

---

## File Structure Reference

```
applybot/
├── backend/
│   ├── automations/
│   │   ├── linkedin_bot.py     ← LinkedIn Easy Apply bot
│   │   ├── naukri_bot.py       ← Naukri Quick Apply bot
│   │   └── indeed_bot.py       ← Indeed Apply bot
│   ├── utils/
│   │   ├── helpers.py          ← Profile, tracker, match scoring
│   │   ├── cover_letter.py     ← AI cover letter generator (Claude)
│   │   └── resume_parser.py    ← PDF/DOCX parser
│   ├── data/
│   │   ├── profile.json        ← YOUR profile & settings
│   │   ├── applications.json   ← Application history log
│   │   └── resumes/            ← Uploaded resume files
│   ├── api.py                  ← FastAPI web server
│   ├── main.py                 ← CLI entry point
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/         ← Toggle, AIBar, Sidebar
│   │   ├── pages/              ← Profile, Resume, Filters, Queue, Tracker
│   │   ├── utils/api.js        ← Backend API calls
│   │   ├── App.jsx             ← Main layout & routing
│   │   └── index.css           ← Tailwind + custom styles
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```
