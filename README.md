# 🤖 ApplyBot — Auto Job Application Engine

Automatically apply to jobs on **LinkedIn**, **Naukri**, and **Indeed** using your profile, resume, and AI-generated cover letters.

---

## 📁 Project Structure

```
applybot/
├── frontend/          # React web portal (UI)
├── backend/           # Python automation engine
│   ├── automations/   # Platform-specific bots
│   ├── utils/         # AI, resume parser, cover letter
│   └── data/          # Your profile & job logs
├── docs/              # Setup screenshots & guides
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/applybot.git
cd applybot
```

### 2. Setup Backend (Python)

```bash
cd backend
python -m venv venv

# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

### 3. Setup Frontend (React)

```bash
cd frontend
npm install
npm run dev
```

### 4. Configure Your Profile

Edit `backend/data/profile.json` with your details.

### 5. Add Your Credentials

Copy `.env.example` to `.env` and fill in your details:

```bash
cp backend/.env.example backend/.env
```

### 6. Run the Bot

```bash
cd backend
python main.py
```

---

## ⚙️ Configuration

All settings are in `backend/data/profile.json`:
- Personal info, skills, experience
- Platform credentials
- Job filters (keywords, location, salary, match threshold)
- Cover letter template

---

## 🔒 Security

- **Never commit your `.env` file** (it's in `.gitignore`)
- Credentials are stored locally only
- The bot uses your own browser session

---

## 📋 Features

| Feature | Status |
|---|---|
| LinkedIn Easy Apply | ✅ |
| Naukri Quick Apply | ✅ |
| Indeed Apply | ✅ |
| AI Cover Letters | ✅ |
| Resume Auto-attach | ✅ |
| Duplicate Detection | ✅ |
| Match Score Filtering | ✅ |
| Application Tracking | ✅ |
| Web UI Dashboard | ✅ |

---

## ⚠️ Disclaimer

This tool automates job applications using your own credentials. Use responsibly and in accordance with each platform's Terms of Service. The authors are not responsible for account restrictions.
