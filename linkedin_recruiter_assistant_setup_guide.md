# LinkedIn Recruiter Outreach Assistant --- Setup & Rebuild Guide

## 1. Project overview

**Project name:** AI-Powered LinkedIn Recruiter Outreach Assistant\
**Repository:**
https://github.com/vivek-goyal12/AI-Powered-LinkedIn-Recruiter-Outreach-Assistant

This is a local Python + Streamlit application for organizing recruiter
prospects and managing a manual LinkedIn outreach workflow.

### What the project is intended to do

-   Maintain recruiter records in a local SQLite database.
-   Add, view, and manage recruiter prospects.
-   Detect duplicate LinkedIn profile URLs.
-   Import and export recruiter records using CSV.
-   Generate personalized outreach message drafts using the OpenAI API
    when configured.
-   Use a built-in message template if an OpenAI API key is not
    configured.
-   Track outreach status, follow-ups, dashboard metrics, and a daily
    outreach target.
-   Help the user review prospects and prepare messages before sending
    them manually.

### Important limitation

The application does **not** log in to LinkedIn, scrape LinkedIn
profiles, send connection invitations, or automate LinkedIn messaging.
The user must review recruiter information and send messages manually.
Use the app as an organizer and drafting assistant.

------------------------------------------------------------------------

## 2. Technology stack

  Technology       Purpose
  ---------------- -------------------------------------
  Python           Application logic
  Streamlit        Web-based local dashboard
  SQLite           Local recruiter database
  OpenAI API       Optional AI message generation
  CSV              Import and export
  Git and GitHub   Version control and project hosting

------------------------------------------------------------------------

## 3. Current project structure

The project directory on the Ubuntu computer is:

``` text
~/Documents/vivek/linkdein/linkedin_recruiter_assistant_v2
```

The main files and folders are:

``` text
linkedin_recruiter_assistant_v2/
├── app.py
├── data/
│   └── .gitkeep
├── README.md
├── requirements.txt
├── .env.example
├── .gitignore
├── .env                 # Local secret file; do not upload
├── venv/                # Local virtual environment; do not upload
└── screenshots/         # Optional screenshots, if added later
```

The SQLite database is created/used locally under `data/` (for example,
`data/recruiters.db`). The database is excluded from Git.

------------------------------------------------------------------------

## 4. Ubuntu setup from scratch

### Step 1 --- Install/check Python and Git

Open Terminal and check:

``` bash
python3 --version
git --version
```

If Python or Git is missing, install them:

``` bash
sudo apt update
sudo apt install python3 python3-venv python3-pip git -y
```

### Step 2 --- Go to the project directory

If the project ZIP has already been downloaded and extracted, navigate
to the extracted folder. For the current installation:

``` bash
cd ~/Documents/vivek/linkdein/linkedin_recruiter_assistant_v2
```

### Step 3 --- Create and activate a virtual environment

For a new setup:

``` bash
python3 -m venv venv
source venv/bin/activate
```

When activated, the terminal prompt should show `(venv)`.

If the virtual environment already exists, only activate it:

``` bash
source venv/bin/activate
```

### Step 4 --- Install dependencies

``` bash
pip install -r requirements.txt
```

### Step 5 --- Configure environment variables

Create the local environment file from the example:

``` bash
cp .env.example .env
```

Open `.env` in a text editor and add the OpenAI API key if AI message
generation is required. Use the exact variable name already present in
`.env.example` / the application's code.

**Security:** Never paste an API key into GitHub, README files,
screenshots, or public messages. A ChatGPT subscription does not
automatically include API usage; API access and billing are managed
separately. The app can use its built-in message template when no API
key is configured.

### Step 6 --- Run the application

``` bash
streamlit run app.py
```

Open the local address shown in the terminal, normally:

``` text
http://localhost:8501
```

To stop the Streamlit server, return to the terminal and press
`Ctrl + C`.

------------------------------------------------------------------------

## 5. GitHub repository setup completed

The project was uploaded to this public GitHub repository:

https://github.com/vivek-goyal12/AI-Powered-LinkedIn-Recruiter-Outreach-Assistant

The following work has been completed:

1.  Initialized Git in the project folder.
2.  Renamed the main branch to `main`.
3.  Added a `.gitignore` file.
4.  Staged the source and documentation files.
5.  Created the initial commit.
6.  Added the GitHub repository as the `origin` remote.
7.  Pushed the `main` branch to GitHub.
8.  Confirmed that `README.md`, `app.py`, and `requirements.txt` are
    visible in the repository.
9.  Added repository topics:
    -   `python`
    -   `streamlit`
    -   `linkedin`
    -   `recruiter-outreach`
    -   `sqlite`
    -   `openai-api`
    -   `automation`
    -   `job-search`
10. Updated `README.md` with a project architecture diagram and
    privacy/security notes.

### Recommended `.gitignore`

Check that the following sensitive/local items remain excluded:

``` gitignore
.env
venv/
__pycache__/
data/*.db
```

Never commit `.env`, API keys, the local virtual environment, or real
recruiter database records.

### Check ignored files

From the project directory:

``` bash
git check-ignore -v .env data/recruiters.db venv/
```

The command should show that these paths are ignored (assuming the
database and virtual environment exist).

------------------------------------------------------------------------

## 6. How to update GitHub after making changes

Whenever you change code or documentation, run these commands from the
project directory:

``` bash
git status
git add app.py README.md requirements.txt .gitignore
git commit -m "Describe your change"
git push
```

If you changed other tracked files, stage them too. Before committing,
inspect `git status` and make sure no secrets or private recruiter data
are staged.

To stage all non-ignored changes instead, you may use:

``` bash
git add .
```

Only do this after checking `.gitignore` and reviewing `git status`.

------------------------------------------------------------------------

## 7. Tests performed so far

The following checks have been completed during the setup session:

  -----------------------------------------------------------------------
  Check                               Result
  ----------------------------------- -----------------------------------
  Python project and dependencies set Completed
  up                                  

  Streamlit application starts        Successful

  Dashboard opens at `localhost:8501` Successful

  GitHub repository created and code  Successful
  pushed                              

  README visible on GitHub            Successful

  GitHub repository topics added      Successful

  Architecture and security section   Successful
  added to README                     

  A test recruiter record can be      Successful
  added                               

  Duplicate LinkedIn URL detection    Not yet tested

  CSV import/export                   Not yet tested

  OpenAI message generation           Requires a valid API key and should
                                      be tested

  Follow-up/status and dashboard      Further testing recommended
  metrics                             
  -----------------------------------------------------------------------

A test recruiter was added with sample details:

-   Name: `Test Recruiter`
-   Company: `Google`
-   LinkedIn URL: `https://www.linkedin.com/in/test-recruiter/`

Use only dummy data for testing.

------------------------------------------------------------------------

## 8. Next testing checklist

Continue with these tests one at a time:

-   [ ] Try adding the same test recruiter URL again. Expected: the app
    detects the duplicate and does not create a second record.
-   [ ] Add another dummy recruiter with a different LinkedIn URL.
-   [ ] Export recruiter records to CSV and verify the file.
-   [ ] Import a small test CSV and verify the imported records.
-   [ ] Test status updates and follow-up tracking.
-   [ ] Test the AI message draft with a valid API key, if configured.
-   [ ] Test the built-in fallback message when no API key is
    configured.
-   [ ] Check dashboard counts and overdue follow-up metrics.
-   [ ] Add screenshots of the working dashboard to the repository
    later, if desired.

Do not use real recruiter contact details in public test data or
screenshots.

------------------------------------------------------------------------

## 9. Daily workflow

1.  Start the Ubuntu terminal.
2.  Navigate to the project directory.
3.  Activate the virtual environment.
4.  Run the Streamlit app.
5.  Add recruiter prospects that you have reviewed.
6.  Generate or prepare a personalized message draft.
7.  Review and edit the message yourself.
8.  Send any LinkedIn invitation/message manually on LinkedIn.
9.  Update the recruiter's status and follow-up date in the app.
10. Stop the app with `Ctrl + C` when finished.

For the current outreach plan, the target is to review/contact up to 15
recruiter profiles per day. Treat this as a manual planning target, not
an automatic sending quota.

------------------------------------------------------------------------

## 10. Troubleshooting

### `streamlit: command not found`

Make sure the virtual environment is active, then run:

``` bash
source venv/bin/activate
pip install -r requirements.txt
```

### Port 8501 is already in use

Stop the earlier Streamlit process with `Ctrl + C`, or start on another
port:

``` bash
streamlit run app.py --server.port 8502
```

### OpenAI API error

-   Confirm that `.env` contains a valid API key under the variable name
    expected by the app.
-   Confirm API access and billing are configured on the OpenAI
    Platform.
-   Restart Streamlit after changing `.env`.
-   Never share the API key.
-   If AI generation is not configured, use the application's built-in
    fallback template.

### Changes are not visible on GitHub

Check the current branch and working tree:

``` bash
git branch
git status
```

Then commit and push the intended changes:

``` bash
git add .
git commit -m "Update project"
git push
```

Review staged files first to ensure no private files are included.

------------------------------------------------------------------------

## 11. Rebuild summary

For a fresh Ubuntu setup, the essential sequence is:

``` bash
# 1. Enter the project folder
cd ~/Documents/vivek/linkdein/linkedin_recruiter_assistant_v2

# 2. Create a virtual environment (only for a fresh setup)
python3 -m venv venv

# 3. Activate it
source venv/bin/activate

# 4. Install packages
pip install -r requirements.txt

# 5. Create local environment configuration (if not already present)
cp .env.example .env

# 6. Start the app
streamlit run app.py
```

Then open `http://localhost:8501`.

**Remember:** Keep `.env`, `venv/`, the SQLite database, and private
recruiter information out of the public GitHub repository.
