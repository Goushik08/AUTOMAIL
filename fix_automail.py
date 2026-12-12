# fix_automail.py - patches automail.py in place (keeps your .env, keys and settings).
import re, sys, shutil

PATH = "automail.py"
text = open(PATH, encoding="utf-8-sig").read()   # utf-8-sig drops the invisible BOM character
text = text.replace("\r\n", "\n")
FUNCS = {'with_retries': 'def with_retries(action, tries=4):\n    """Run a Google call again if the network connection drops (e.g. WinError 10054)."""\n    for attempt in range(1, tries + 1):\n        try:\n            return action()\n        except (ConnectionError, TimeoutError, OSError):\n            if attempt == tries:\n                raise\n            time.sleep(1.5 * attempt)', 'parse_email': 'def parse_email(final_email, customer_name):\n    """Return (subject, body). Tolerates markdown like **SUBJECT:** and missing parts."""\n    text = final_email.replace("\\r\\n", "\\n").replace("**", "").strip()\n\n    m = re.search(r"(?im)^\\s*subject\\s*:\\s*(.+)$", text)\n    subject = m.group(1).strip() if m else "Welcome to our company"\n    subject = " ".join(subject.split())[:150]          # one line, no header injection\n\n    m = re.search(r"(?im)^\\s*body\\s*:\\s*\\n?", text)\n    if m:\n        body = text[m.end():].strip()\n    else:                                              # no BODY: marker -> drop the SUBJECT line\n        body = re.sub(r"(?im)^\\s*subject\\s*:.*\\n?", "", text).strip()\n\n    # Safety net: never send placeholder names, always sign as the real sender.\n    body = re.sub(r"(?im)^.*\\[\\s*your\\s+name[^\\]]*\\].*\\n?", "", body).rstrip()\n    # Remove any sign-off the AI wrote at the end ("Best regards, ..."), then add ours ONCE.\n    cut = max(0, len(body) - 300)\n    m = re.search(\n        r"(?im)^\\s*(best regards|kind regards|warm regards|with regards|regards|sincerely|best wishes|cheers)\\s*,?\\s*$",\n        body[cut:],\n    )\n    if m:\n        body = body[: cut + m.start()].rstrip()\n    body = body + "\\n\\n" + SIGNATURE\n    return subject, body', 'save_to_google_sheet': 'def save_to_google_sheet(customer, agent_results):\n    spreadsheet_id = os.getenv("GOOGLE_SHEET_ID")\n    if not spreadsheet_id:\n        raise ValueError("Add GOOGLE_SHEET_ID to your .env file.")\n\n    sheets_service, _ = get_google_services()\n    row = [\n        customer["name"], customer["email"], customer["company"],\n        customer["location"], customer["interests"],\n        agent_results["profile"], agent_results["interests"],\n        agent_results["engagement"], agent_results["final_email"],\n    ]\n    # RAW keeps text as text, so a value like =HYPERLINK(...) is never run as a formula.\n    with_retries(lambda: sheets_service.spreadsheets().values().append(\n        spreadsheetId=spreadsheet_id,\n        range=SHEET_RANGE,\n        valueInputOption="RAW",\n        insertDataOption="INSERT_ROWS",\n        body={"values": [row]},\n    ).execute())', 'send_welcome_email': 'def send_welcome_email(customer_email, subject, body):\n    if not EMAIL_RE.match(customer_email):               # also blocks newlines / extra recipients\n        raise ValueError("Refusing to send: invalid recipient address.")\n    _, gmail_service = get_google_services()\n\n    message = MIMEText(body, "plain", "utf-8")\n    message["to"] = customer_email\n    message["subject"] = subject\n    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")\n    with_retries(lambda: gmail_service.users().messages().send(userId="me", body={"raw": raw}).execute())'}

# 1) imports
if "\nimport time\n" not in text:
    text = text.replace("import os\nimport re\n", "import os\nimport re\nimport time\n", 1)

# 2) signature lines (one signature, defined once)
text = re.sub(r"(?m)^SENDER_TITLE = .*\n", "", text)
SIG_BLOCK = 'SENDER_TITLE = "AI ENGINEER"\nSIGNATURE = f"Best regards,\\n{SENDER_NAME}\\n{SENDER_TITLE}"'
text = re.sub(r"(?m)^SIGNATURE = .*$", lambda m: SIG_BLOCK, text, count=1)

# 3) replace whole functions (each ends where the next '# ----' banner or a top-level statement begins)
def replace_func(text, name, new):
    pat = re.compile(r"(?ms)^(@[^\n]*\n)*def %s\(.*?(?=^(?:def |@|# -{10,}|st\.set_page_config))" % re.escape(name))
    m = pat.search(text)
    if not m:
        return None
    return text[:m.start()] + new.rstrip() + "\n\n\n" + text[m.end():]

for name in ("parse_email", "save_to_google_sheet", "send_welcome_email"):
    out = replace_func(text, name, FUNCS[name])
    if out is None:
        sys.exit("Could not find function " + name + " - send me the first 60 lines of your file.")
    text = out

# 4) retry helper (insert before parse_email's banner if missing)
if "def with_retries" not in text:
    anchor = re.search(r"(?m)^MAX_LEN = .*\n", text)
    if not anchor:
        sys.exit("Could not find MAX_LEN line.")
    text = text[:anchor.end()] + "\n\n" + FUNCS["with_retries"].rstrip() + "\n" + text[anchor.end():]

compile(text, PATH, "exec")          # refuse to save if the result is not valid Python
open(PATH, "w", encoding="utf-8").write(text)
print("Patched OK. Now restart the app (Ctrl+C, then: py -m streamlit run automail.py)")
