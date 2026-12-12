# AutoMail — Smart AI Customer Onboarding

Turn a simple web form into a complete onboarding workflow: **one form → four AI agents → a saved lead in Google Sheets → a personalised welcome email in Gmail.**

Built with Python, the OpenAI Agents SDK, Streamlit, and the Google Sheets and Gmail APIs. The whole thing runs from a single file, `automail.py`.

<!-- Add a screenshot or GIF of the form and result page here. Use a fake customer and hide any secrets. -->
<!-- ![AutoMail demo](docs/demo.gif) -->

---

## Why AutoMail?

Onboarding a new customer by hand means reading their details, working out what they care about, writing a friendly reply, logging the lead and sending the email. AutoMail automates that chain and keeps a human-readable record of every step.

## How it works

1. The customer submits the form (name, email, company, location, interests) and gives consent.
2. Four AI agents run one after another. Each receives the original details plus the earlier agents' output.
3. The final email is parsed into a subject and body, and a fixed signature is added.
4. The lead and all agent outputs are appended as one row in Google Sheets.
5. Only if the save succeeds, the welcome email is sent through Gmail.

## The four agents

| Agent | Job | Output |
|---|---|---|
| **Customer Information Agent** | Reviews the details and flags missing or unclear information | Short customer profile |
| **Interest Analysis Agent** | Works out interests and business needs, using only what was provided | Suggested topics and services |
| **Customer Engagement Agent** | Writes a personalised welcome message and next steps | Welcome message |
| **Onboarding Coordinator Agent** | Combines everything into the final email | Subject and body |

## Tech stack

- **Python** with the **OpenAI Agents SDK** for the four agents
- **Streamlit** for the web form and results page
- **Google Sheets API** to store leads
- **Gmail API** to send the welcome email
- **Google OAuth 2.0 (Desktop app)** for sign-in, so no Google password is ever typed into the app
- **python-dotenv** to keep secrets in a `.env` file

## Requirements

- Windows, Python 3.11 or newer
- An OpenAI API key
- A Google account and a Google Cloud project

## Setup

### 1. Install the packages

```bash
py -m pip install openai-agents streamlit python-dotenv google-api-python-client google-auth-oauthlib
```

### 2. Create a `.env` file

Place it next to `automail.py`. No quotes and no spaces around the equals sign.

```env
OPENAI_API_KEY=your_openai_api_key
GOOGLE_SHEET_ID=your_google_sheet_id
# Optional
# GOOGLE_SHEET_RANGE=Leads!A:I
# ENABLE_TRACING=1
```

### 3. Configure Google Cloud

1. Create a project in Google Cloud.
2. Enable the **Google Sheets API** and the **Gmail API**.
3. Configure the OAuth consent screen (**External**) and add your own address as a **test user**.
4. Create an OAuth client of type **Desktop app**.
5. Download the client file and save it as `credentials.json` in the project folder.

### 4. Prepare your Google Sheet

Name the tab **Leads**, or set `GOOGLE_SHEET_RANGE` in `.env` to match your tab name (for example `Leads!A:I`).

### 5. Run the app

```bash
py -m streamlit run automail.py
```

Sign in to Google the first time you submit the form.

> **Never commit `.env`, `credentials.json` or `token.json`.** Add them to your `.gitignore`:
>
> ```gitignore
> .env
> credentials.json
> token.json
> ```

---

## Design decisions

- **Secrets stay out of the code.** The API key and sheet ID are read from `.env`.
- **Customer text is treated as data, not instructions.** Each agent is told to ignore any attempt inside the customer's input to change its role or rules (prompt-injection defence).
- **Save first, email second.** If the Google Sheets save fails, no email is sent. If the email fails after the save, the app warns you not to resubmit, to avoid duplicate rows.
- **Strict email validation.** The recipient address is checked before sending, which also blocks header-injection tricks.
- **Consistent signature.** The app removes any sign-off the AI wrote and adds one fixed signature, so every email ends the same way.
- **Safe storage.** Values are saved with `RAW` mode, so text such as `=HYPERLINK(...)` is never executed as a spreadsheet formula.
- **Privacy by default.** OpenAI tracing is switched off unless you opt in with `ENABLE_TRACING=1`.
- **Resilience.** Google calls are retried a few times when the network connection drops.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `No module named 'agents'` | The package is called `openai-agents` | Install `openai-agents` with `py -m pip` |
| "missing ScriptRunContext" flood | Streamlit was run as a plain script | Start it with `py -m streamlit run automail.py` |
| "OPENAI_API_KEY is missing" | The key was typed where the variable name belongs | Keep the name in code, the value in `.env` |
| `Error 403: access_denied` | App is in testing mode and the account is not a tester | Add the account under **Audience → Test users** |
| No Google sign-in window | Browser launch blocked inside Streamlit | Open the printed link, or sign in once with a small login script |
| `Unable to parse range` | Sheet tab name does not match the configured range | Match the tab name, for example `Leads!A:I` |
| "Best regards" printed twice | The AI's sign-off plus the app's own signature | Strip the AI sign-off, then add one signature |
| `WinError 10054` | Network connection dropped mid-request | Retry the Google call a few times |
| `SyntaxError: U+FEFF` | Invisible byte-order mark at the start of the file | Save the file as plain UTF-8 |

## Limitations

- The form emails whatever address is typed in. For public use, add email verification or a human-approval step, plus rate limiting.
- There is no duplicate-lead check yet.
- Google sign-in is built for running on your own computer. A hosted version needs a different OAuth flow.
- While the Google app is in testing mode, sign-in must be repeated about every seven days.

## Roadmap

- [ ] Lead scoring
- [ ] CRM integration
- [ ] Multi-language emails
- [ ] Dashboard over the Leads sheet
- [ ] Duplicate-lead detection
- [ ] Email verification / human approval step

## Project facts

| | |
|---|---|
| **Project name** | AutoMail |
| **Main file** | `automail.py` |
| **Runs on** | Windows, Python 3.11+ |
| **Author** | SAM, AI Engineer |

## License

Add a license of your choice (for example MIT) and link it here.
