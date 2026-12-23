# Agentic Job Ecosystem

This Streamlit demo extracts text from a PDF resume, infers a role and skills with Gemini, and drafts cover letters for three fictional jobs. It also generates interview questions. The job list comes from [agents.py](agents.py), so there is no live vacancy search.

**The jobs are simulated, but email delivery is real.** Starting the workflow with valid Gmail credentials can send three messages to the same target address, each with the original PDF attached. Resume text is sent to Gemini. Use a fictional resume and an inbox you control. There is no preview or confirmation between drafting and sending.

## Run locally

From the repository root, create a virtual environment with Python 3.11. The app reads `style.css` from the working directory.

```sh
python -m venv venv
```

Activate it with `venv\Scripts\Activate.ps1` in Windows PowerShell or `source venv/bin/activate` in Bash. Then install the pinned dependencies.

```sh
python -m pip install -r requirements.txt
```

Create `.streamlit/secrets.toml` in the repository root. This path is ignored by Git. Keep credentials local and avoid sharing screenshots of the file.

### Check the interface without sending mail

Start with this file. The placeholder is enough to display the form.

```toml
[gemini]
api_key = "ui-check-only"
```

```sh
python -m streamlit run app.py
```

Leave the PDF field empty and click **Start Agentic Workflow**. You should see “Please upload a resume first.” This check stops before model calls or email delivery.

### Run with a test inbox

Replace the placeholder with your Gemini key and add the following section to the same file. Restart Streamlit after editing the file.

```toml
[gmail]
email = "your-test-inbox@example.com"
app_password = "replace-with-your-gmail-app-password"
```

1. Check **Target Email (For Simulation)**. It defaults to the configured sender address.
2. Upload a fictional PDF with selectable text. Set **Manual Role Override** if you want a specific job title. This still runs resume parsing.
3. Start the workflow once. Expect a 20-second pause between delivery attempts. Check the execution log and inbox before retrying, since a retry can resend earlier messages.

## Troubleshooting

- **Generic results** — [agents.py](agents.py) requests `gemini-1.5-flash`. Check model availability and quota. Fallback text can appear when generation fails.
- **Missing credentials or authentication errors** — Check the Gmail entries and app password. The workflow can finish even when individual deliveries fail. Check each dispatch in the log.
- **Empty resume text** — [utils.py](utils.py) uses pypdf without OCR. Export a text-based PDF instead of a scanned image.
