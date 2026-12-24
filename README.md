# Night Shift Bot
### buildsbydude · AI automation starter kit · v1.0

Build a small, inspectable business-discovery and website-audit pipeline. Inspired by the Raspberry Pi automation featured on @buildsbydude.

**This is a newly reconstructed teaching implementation, not the original production bot or a copy of CloudVanza's code.** The source was reconstructed from the architecture described in chat. All demo businesses are fictional; no private data, credentials, addresses, or original company configuration are included.

**[Download the complete starter kit ZIP](./buildsbydude-AI-Automation-Bot-Starter-Kit.zip)**

## Start here (offline demo)

Python 3.10+ is required; Python 3.12 was used for local testing. Install the PDF dependency once (requires internet unless already available). Set up a virtual environment first: see INSTALL.md for exact commands on Windows, Linux, macOS and Raspberry Pi.

After installing dependencies:

    python bot.py run --mode demo
    python bot.py report --mode demo

The demo doesn't call OSM, websites, DNS, AI or SMTP. It takes fictional fixtures and produces real, reproducible output files. The second run adds no duplicates. Open output/demo/YYYY-MM-DD/leads_report.html or leads_report.pdf. Prebuilt examples are in samples/.

## Architecture

    n8n Schedule / manual CLI
           |
    Overpass (OSM public business listings) OR offline fixture
           |
    Deduplicate -> passive HTTPS + HTML checks -> public DNS checks
           |
    Optional OpenRouter free router -> draft-only email & WhatsApp
           |
    JSON + CSV + HTML + PDF daily report
           |
    Optional SMTP (report to your own inbox only)

### Implementation differences from the original
- Configurable small OSM bounding box; no automatic Nominatim fallback. Public Nominatim is unsuitable for recurrent bulk discovery; manually configure coordinates instead or choose a compliant self-hosted/provider alternative.
- No personal contact harvesting, no free-email detection, no WhatsApp/email prospect sending, no sales automation. OSM website and business names only.
- Passive website heuristics and DNS checks, not a comprehensive cybersecurity audit.
- Local template fallback when AI isn't configured, is rate-limited or returns invalid data.
- Four nightly scheduled branches and a morning report; no dependency on the author's machine.
- Separate dated demo/live output directories; no real records in this release.

## Flags and what they mean

| Flag | Meaning (verify manually) |
|---|---|
| NO_WEBSITE | No website listed in OSM; not proof the business lacks one |
| NO_HTTPS | HTTP served after failed HTTPS attempt or HTTPS redirected to HTTP |
| SSL_ERROR | HTTPS certificate validation failed |
| MISSING_META_DESC | No nonempty HTML meta description found in downloaded portion |
| NOT_MOBILE_FRIENDLY | No viewport meta tag found; not an actual mobile usability test |
| NO_MX | No explicit MX seen; implicit SMTP routing may exist |
| NO_SPF | No SPF TXT record found at checked domain |
| NO_DMARC | No DMARC TXT record found at checked domain |

Unreachable pages, DNS failures and blocked destinations are inconclusive, not missing records. DNS checks use the site hostname (with www removed), which may differ from the organization's actual mail domain. A record's presence is not proof of correct policy. The bot checks one page, limits downloaded HTML, and does not render JavaScript. PDF uses core fonts; CSV/HTML preserve Unicode.

## Live mode (opt-in)

Copy .env.example to .env, fill CONTACT_EMAIL, choose a small OSM_BBOX (south,west,north,east) and keep MAX_LEADS small. Set MODE=live only after testing. Use your own API key if desired (OpenRouter free model only). Never put secrets in scripts or commit .env.

    python bot.py run --mode live
    python bot.py report --mode live

Optional owner-only report email: set SMTP settings and SEND_REPORT=true, then explicitly run:

    python bot.py report --mode live --send

This sends the report to REPORT_TO only. It does not send any outreach drafts. Confirm consent, accuracy, applicable law and recipient preferences before any independent contact. No automatic prospect sending is implemented.

## Free-tier and ethical use

- Demo is offline after Python dependencies are installed. Live services need internet; API availability, limits and eligibility can change. Hardware, electricity, internet, SMTP/mailbox and hosting are not necessarily free.
- Use a small region, low frequency, a descriptive User-Agent and the configured delay. Do not evade provider limits or run multiple instances to bypass restrictions. OSM data may be incomplete or outdated.
- OSM attribution: © OpenStreetMap contributors, ODbL. Retain attribution and follow database licensing requirements when sharing extracted data: https://www.openstreetmap.org/copyright
- Overpass public servers are community resources: https://wiki.openstreetmap.org/wiki/Overpass_API
- Nominatim policy (not used by this kit): https://operations.osmfoundation.org/policies/nominatim/
- OpenRouter free router: https://openrouter.ai/docs/cookbook/get-started/free-models-router-playground
- DNS checks use Google Public DNS over HTTPS: https://developers.google.com/speed/public-dns/docs/doh/
- Requests to public business websites can be logged by those sites. Avoid prohibited scraping; get permission when needed. Do not scan login pages, submit forms, test exploits or run against intranet sites. Website fetches block non-global IPs and validate TLS and redirect targets; run live audits on a low-privilege, isolated machine.
- Optional AI transmits business names and flags to OpenRouter. Do not add sensitive personal data. Treat model text as unverified drafts.
- n8n Execute Command runs shell commands: enable it only on your trusted self-hosted instance. Never expose an unauthenticated dashboard.
- This kit is free to download and try, not a guarantee of free unlimited AI, leads, email delivery, security findings or business results.

## What's included

- bot.py / report.py: implementation and report generator
- .env.example / requirements.txt / .gitignore: configuration
- n8n/night-shift-workflow.json: inactive importable workflow template
- INSTALL.md: installation and scheduled setup
- samples/: fictional input and generated JSON/CSV/HTML/PDF
- tests/: offline test suite
- VALIDATION.md: verified versus unverified scope

Share the starter kit, not your .env or live output. Keep buildsbydude credit when sharing this teaching package.
