# LinkedIn Recruiter Networking Assistant v2.0

A local Streamlit app for managing recruiter prospects, generating personalized connection notes, detecting duplicate LinkedIn profile URLs, and tracking outreach.

## Features
- SQLite-backed recruiter database
- Duplicate detection using normalized LinkedIn profile URLs
- CSV import/export
- AI connection-note generation with OpenAI Responses API
- Built-in message template if no API key is configured
- Dashboard with pipeline metrics and overdue follow-ups
- Manual status updates and daily outreach counter

## Run on Ubuntu / Linux

```bash
unzip linkedin_recruiter_assistant_v2.zip
cd linkedin_recruiter_assistant_v2
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Optional: add your OpenAI API key to .env
streamlit run app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501.

## Recruiter CSV format

Required columns: `name`, `company`, `profile_url`
Optional columns: `role`, `notes`

Example:

```csv
name,company,profile_url,role,notes
Anita,ExampleTech,https://www.linkedin.com/in/example,Talent Acquisition,Java backend hiring
```

## Important
This app does not log in to LinkedIn, scrape profiles, send invitations, or automate LinkedIn's interface. It prepares messages and opens profile links so you can review and send invitations manually. Follow LinkedIn's User Agreement and applicable limits.

Keep `.env` private. Never commit API keys or recruiter personal data to a public repository.


## 🏗️ Project Architecture

```text
User
  |
  v
Streamlit Dashboard
  |
  v
Python Application (app.py)
  |
  +---- SQLite Database
  |
  +---- OpenAI API
  |
  +---- CSV Import / Export
```

## 🔒 Privacy & Security

- API keys are stored in `.env`.
- Sensitive files are excluded using `.gitignore`.
- Recruiter data is stored locally in SQLite.
- No automatic LinkedIn login, scraping, or messaging.

