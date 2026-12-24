# Install the Night Shift Bot

## 1. Windows laptop (PowerShell)

Extract the ZIP, open PowerShell in the buildsbydude-bot-starter directory and install Python 3.10+ from python.org if needed. Use Python 3.12 if convenient.

    py -3 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    Copy-Item .env.example .env
    .\.venv\Scripts\python.exe bot.py run --mode demo
    .\.venv\Scripts\python.exe bot.py report --mode demo

If ZoneInfo cannot locate the IANA timezone database on Windows, install tzdata:

    .\.venv\Scripts\python.exe -m pip install tzdata

Open the dated report in output/demo/. Python can run directly without n8n.

## 2. Raspberry Pi / Debian / Ubuntu

Use Raspberry Pi OS or Debian with Python 3.10+. On your Pi:

    sudo apt update
    sudo apt install -y python3 python3-venv
    cd ~/buildsbydude-bot-starter
    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    cp .env.example .env
    chmod 600 .env
    .venv/bin/python bot.py run --mode demo
    .venv/bin/python bot.py report --mode demo

The above assumes you extracted the ZIP into your home directory. Use your actual local username, directory and Pi IP. The original author's private addresses and shortcuts are not part of this kit.

macOS: install Python 3.10+, use the same virtual environment and commands from the Linux instructions (skip apt commands). Set timezone data with pip install tzdata if your OS lacks IANA timezone data.

## 3. Optional: live audit and AI

Edit .env in a text editor. Set CONTACT_EMAIL to a contact address you control. Set a small OSM_BBOX, e.g. the included example covers part of Hyderabad. The category may be office, shop or craft. Keep MAX_LEADS at 1–5 while testing. The bot pulls a maximum of 40 matching named entries per discovery request; each run adds up to MAX_LEADS new records. The same box is reused throughout the day, so results may be exhausted. It is not a nationwide directory or guaranteed fresh lead source.

Use the same Python executable as above and run:

    python bot.py run --mode live
    python bot.py report --mode live

Replace python with your venv executable if the environment isn't activated. Set OPENROUTER_API_KEY only if you want optional AI drafts; otherwise the bot uses a template. The model is hard-coded to openrouter/free (no paid-model fallback). API account limits may apply. Do not share or paste real secrets into screenshots or public repositories.

## 4. Optional: self-hosted n8n scheduler

If you already have n8n 1.123.111 on your Pi, use that private instance. Otherwise install a supported self-hosted n8n release following https://docs.n8n.io/hosting/installation/. Execute Command is not available on n8n Cloud and is disabled by default in n8n 2.x. Review https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.executecommand/ and the node exclusion settings. Only enable it on a private trusted instance; do not enable it for untrusted users. If using Docker, Python, dependencies and kit must exist inside the n8n runtime container at the configured path; this starter assumes native n8n.

1. Get the local n8n UI (typically http://localhost:5678).
2. Import n8n/night-shift-workflow.json via Import from File.
3. Edit **all three** Execute Command nodes. On Linux, replace /home/YOUR_USER/buildsbydude-bot-starter with the actual absolute install path. Example:
   
       cd "/home/alex/buildsbydude-bot-starter" && .venv/bin/python bot.py run --mode demo

   For Windows native n8n, use cmd-compatible commands, e.g.:

       cd /d "C:\Users\alex\buildsbydude-bot-starter" && .venv\Scripts\python.exe bot.py run --mode demo

   Keep each node's original arguments: manual demo uses run --mode demo, audit uses run, report uses report --send.
4. Ensure n8n's service account can read the kit and .env, execute the venv Python and write output/. Do not run n8n as root.
5. Check workflow Settings > Timezone = Asia/Kolkata (or change both workflow and .env TIMEZONE together). The custom cron expressions use seconds, minutes, hours, day, month, weekday. Audit: 0 0 0,1,2,3 * * *; report: 0 0 6 * * *. These mean midnight/1/2/3 AM and 6 AM in that timezone.
6. Run the Manual demo trigger and verify a successful execution. Test the configured audit command and morning report directly in a terminal (demo first).
7. For scheduled live operation only, set MODE=live in .env after reviewing outputs. Activate/publish the workflow in your n8n version. Keep MODE=demo for offline practice.
8. Keep n8n running overnight. If the machine is off at a scheduled time, the missed execution is not automatically recovered by this template. Check logs and run manually if needed.

Do not run multiple instances against one output folder. If the process crashes and leaves a .run.lock, verify no process is running before deleting that lock. Schedule nodes are designed for n8n 1.x; live import/execution was not verified because a running n8n instance was unavailable in the validation workspace.

## 5. Optional: owner report SMTP

Use provider-specific documented settings. Fill SMTP_HOST, SMTP_PORT (usually 465 for SSL or 587 for STARTTLS), SMTP_SECURITY (ssl/starttls), SMTP_USER, SMTP_PASSWORD, REPORT_FROM and REPORT_TO. Use a provider-issued app password where required. Set REPORT_TO to one personal email address you control and SEND_REPORT=true only once ready. Run the report with --send after live data exists. Demo never sends email.

Use an isolated, least-privilege mail account. The morning report is sent once per successful scheduler invocation; manual retries may send duplicates. No prospect email or WhatsApp delivery is supported.

## 6. Troubleshooting

- ModuleNotFoundError reportlab: install requirements with the same Python used to run the bot.
- ZoneInfoNotFoundError: install tzdata or configure a valid timezone.
- Empty discovery: OSM does not list every business. Try a different small bounding box or category; do not hammer the endpoint.
- 429/503/timeout: respect the provider, wait, and use the offline demo instead.
- Missing report: run the audit first for the same mode/date; verify output/ path and permissions.
- AI fallback: confirm API key, quotas, and provider status. Template output is expected when unavailable.
- n8n command missing: check self-hosted version, node availability and path; avoid public dashboards.
- Live audits: verify flags manually. Do not expose CSV/JSON drafts or your .env publicly.

## 7. Tests

Run from the extracted directory using the venv Python:

    python -m unittest discover -s tests -v

Tests use fixtures and mocks; live credentials and network calls are not required.
