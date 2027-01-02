# Security: Diabetes Prediction
IntelliDec LLC | Last updated: 2027-01-01

Kept out of the published documents list on purpose: the project's site folder is public (see E43).

---

## Threat model

The project holds no accounts, payments, personal data, keys or server. It is a PC-only analysis of two public research datasets, plus a static page that runs a small model in the browser and is published under the owner's portfolio at schirko.com/scott/. What matters most: (1) a secret or the owner's personal details ending up in git or on the public page; (2) a poisoned or swapped dataset or package changing the published numbers; (3) the page being altered on the way to the host, or the host being compromised, which is the host's own threat model; (4) the page being mistaken for medical advice (it says plainly it is not; see MODEL_CARD.md).

## Controls

| Control | What it does | Where it's set | How it was tested |
|---|---|---|---|
| Secrets kept out of git | `.env` and local run history are ignored | `.gitignore` | Read 2026-12-24; history scan 2026-12-24 (see S35) |
| Pinned packages | The exact 185 package versions are saved and a test checks the file | `requirements-lock.txt`, `tools/freeze_lock.py`, `tests/test_project.py` | Tests pass, 2026-11-29 |
| Dependency audit | Known-vulnerability check on the lock file | `pip-audit` run by hand | 2026-12-24: one advisory, no fix released, feature not used (S21) |
| Page reads nothing from outside | The model's numbers are in the page; no network calls, no storage, no cookies | `site_template/index.html` | Searched 2026-12-24 |
| Noindex and back bar | The published pages carry noindex and the portfolio's back bar | `src/build_site.py` | Page checked live 2026-12-19 |
| Numbers guarded by tests | Every number on the page and deck comes from `reports/` | `tests/` | Full suite passed before the last push |
| Automatic checks | Tests and a full page build on every push | `.github/workflows/ci.yml` | Runs on GitHub |

## Secrets

The project uses no secrets. Its one setting, `SITE_DIR` (a folder path), lives in a git-ignored `.env`; `.env.example` shows the name only. The Schirko site's own secrets are recorded in the Schirko project's Security.md. Account recovery codes and logins live in the owner's password manager.

| Secret | What it's for | Where it lives | Last rotated |
|---|---|---|---|
| (none) | | | n/a |

## Privacy and legal

The page collects nothing and sets no cookies. The Pima data (NIDDK) and the NHANES data (CDC) are public, de-identified research files; no one can be identified from the page. The page and model card say it is a learning and portfolio project, not medical advice. The portfolio's privacy policy, if any, is the host's (S40). Accessibility: the page uses real headings, labels and text alternatives; a full WCAG 2.1 AA review has not been done (not on this list; add it if the page is ever sold or promoted).

## Incident plan

See Disaster-Recovery.md section 12 (*Emergency plan*): how to take the page down, what to do if a secret is ever committed (rotate it at the service first; deleting history is not enough), and how to restore. No users or personal data, so no one else would need to be told.

## Checklist before each push

- [ ] No `.env` or secret file staged (`git diff --cached --name-only | Select-String -Pattern "\.env|secret|key|credentials"` prints nothing)
- [ ] No key-like text in what is staged (`git diff --cached | Select-String -Pattern "AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|BEGIN [A-Z ]*PRIVATE KEY"` prints nothing)
- [ ] Tests pass (`python -m pytest -q`)
- [ ] Ignored folders (data/nhanes, archive, notes, mlflow files, `.venv`, `site/`) not staged

---

## Security checklist (checklist version 3)

From the IntelliDec security checklist, `B:\Development\Python\IntelliDec-Desk\docs\Security-Checklist.md`,
which says how to check each item. **Status:** Done, Partly, Not yet, Doesn't apply (with a short reason) or Shared
(the company server, the PC, or in a suite the suite core's Security.md). **Evidence:** where it's set and how it
was checked, with the date, or "see
Controls: <row>"; never a secret, a password, the admin path or the detail of an open weakness. **Task:** the
Enhancements-and-Bugs item for every Partly or Not yet. Not every item applies to every project.
Recorded as `- **Security checklist:** 3` in the Current Status block of Site-Milestones.md.
A PC-only project can give its reason once here and mark those rows Doesn't apply (PC-only):
*Hosted by schirko.com (the Schirko project): the domain, server, TLS, headers, firewall, DNS and uptime monitoring are set there and recorded in its Security.md. The analysis itself runs only on the owner's PC; the published page is static, with no sign-in, payments, email or uploads.*

*Adds for schirko.com's S40: Google Fonts (until E44).*

### A. Transport and encryption

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S1 | HTTPS everywhere | Site, Server | Shared (project: schirko.com) | see the Hosted by line; recorded in the Schirko project's Security.md |  |
| S2 | TLS hardened | Site, Server | Shared (project: schirko.com) | see the Hosted by line; TLS is set there |  |
| S3 | Certificates and HSTS | Site, Server | Shared (project: schirko.com) | see the Hosted by line; certificates and HSTS are set there |  |

### B. Accounts, sign-in and access

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S4 | MFA on every account that controls the project | All | Shared | The project has no accounts of its own. GitHub and the host accounts are recorded in `Shared-Infrastructure-Recovery.md` section 3 |  |
| S5 | Passwords for the project's own users | Accounts | Doesn't apply | No user accounts or sign-in; a static page and a PC-only analysis |  |
| S6 | Sessions and cookies | Accounts | Doesn't apply | No sessions or cookies (the page sets none, searched 2026-12-24) |  |
| S7 | Authorization on every request | Accounts | Doesn't apply | No accounts or per-user records |  |
| S8 | Sign-in and recovery flows | Accounts | Doesn't apply | No sign-in or recovery flows |  |
| S9 | Admin pages | Site, Accounts | Doesn't apply | No admin pages; the page is generated, not edited online |  |

### C. Input handling and application defenses

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S10 | No injection | All with code that takes input | Done | No database or SQL in the project code. The only `subprocess` calls (`src/tracking.py`, `tools/freeze_lock.py`) pass a list, never `shell=True`, and take no user input. Searched 2026-12-24 |  |
| S11 | No cross-site scripting | Site | Partly | The page has no free-text inputs; the text it writes with `innerHTML` is built from fixed names and numbers the page computes from its sliders (read 2026-12-24). It has one inline script and one inline style, so a strict Content-Security-Policy set by the host needs them moved into files | E45 |
| S12 | CSRF protection | Accounts | Doesn't apply | No forms or requests that change anything; the page makes no network calls (searched 2026-12-24) |  |
| S13 | Safe file uploads | Uploads | Doesn't apply | No uploads |  |
| S14 | Outbound requests are fenced (SSRF) | All that fetch URLs | Doesn't apply | No code fetches an address from input. The NHANES files are downloaded by hand (Disaster-Recovery.md section 4, step 7) |  |
| S15 | No open redirects | Site | Doesn't apply | No redirects or "next" addresses |  |
| S16 | CORS is narrow | Site, Server | Shared (project: schirko.com) | see the Hosted by line; the page sends no CORS headers itself |  |
| S17 | Errors fail safe | All with code | Doesn't apply | Static page: no server code, writes or payments. The build script stops with an error rather than writing a half-finished site |  |
| S18 | Webhooks are verified | Payments | Doesn't apply | No payments |  |
| S19 | Card data never touches our server | Payments | Doesn't apply | No payments |  |

### D. Configuration, software and supply chain

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S20 | Kept up to date and minimal | All | Partly | Packages are pinned in `requirements-lock.txt` (185 packages, Python 3.14.7). No dated update run has been recorded yet, and CI uses Python 3.12 while the PC uses 3.14.7. Host and Docker are Shared (server) | E47 |
| S21 | Dependency scanning | All | Done | Versions pinned by `tools/freeze_lock.py`. `pip-audit` run on the lock file 2026-12-24: one advisory, in an image library used only on the PC to build the presentation images; no fixed release exists yet. The project never calls the affected feature (searched the code 2026-12-24) and opens only its own PNG files. Raising the library when a fix is out is E46. Dependabot alerts are checked under S46 | E46 |
| S22 | Secure configuration, no defaults | All, Server | Shared (project: schirko.com) | see the Hosted by line; debug, listings and ports are the host's; this project ships static files only |  |
| S23 | Security headers | Site | Shared (project: schirko.com) | see the Hosted by line; the host sets the headers; this project's side is S11 |  |
| S24 | Outside scripts kept few and pinned | Site | Partly | No outside scripts. Two fonts are loaded from Google's font servers (a stylesheet can't carry `integrity=`). The page also loads nothing else from outside (checked in `site_template/index.html` 2026-12-24) | E44 |

### E. Network, infrastructure and perimeter

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S25 | Web Application Firewall | Site, Server | Shared (project: schirko.com) | see the Hosted by line; one server-wide decision |  |
| S26 | Rate limiting, bots and DDoS | Site, Server | Shared (project: schirko.com) | see the Hosted by line; OVHcloud's anti-DDoS; this page is read-only, public and cheap to serve, no forms or sign-in, so no rate limit of its own is needed (revisit if it adds a form or a live model call) |  |
| S27 | Server hardened | Server (usually Shared) | Shared (server) | Recorded in `Shared-Infrastructure-Recovery.md` section 5 |  |
| S28 | Containers | Server | Shared (project: schirko.com) | see the Hosted by line; this project runs no container; its files are baked into the host's image |  |
| S29 | Database protected | Server | Doesn't apply | No database on any server. The local run history `mlflow.db` is on the PC only and is git-ignored (`.gitignore`, checked 2026-12-24) |  |
| S30 | DNS and domain | Site | Shared (project: schirko.com) | see the Hosted by line; DNS, CAA and registrar are set there |  |
| S31 | Email authentication | Email, Site | Doesn't apply | The project sends no email; the domain's mail records are the host's (S31 there) |  |

### F. Monitoring, detection and recovery

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S32 | Malware and file integrity | Site, Server | Shared (project: schirko.com) | see the Hosted by line; every deploy rebuilds from git; nothing is edited on the server by hand |  |
| S33 | Security logging and alerts | Accounts, Server | Doesn't apply | No sign-in, admin, payments or accounts; the server's own logs are Shared (server) |  |
| S34 | Backups tested | All with data | Partly | All data is public and can be downloaded again, so the restore test is a dated rebuild. A full re-run reproduced the published results on 2026-11-29 (Disaster-Recovery.md section 11); a dated fresh-clone test is not recorded yet. The run history `mlflow.db` can't be rebuilt and is not backed up (stated in Disaster-Recovery.md section 1) | E48 |
| S35 | Secrets managed | All | Done | The project reads no secrets: its one setting, `SITE_DIR`, is a folder path. `.env` is git-ignored and `.env.example` holds only that name (checked 2026-12-24). Whole git history scanned 2026-12-24 with the no-install pattern search on a fresh clone (17 commits): no match for the lines like `API_KEY = ...`; the key-prefix search matched only inside embedded image data of two old notebook copies (a false alarm of the kind the checklist describes). Nothing to rotate |  |
| S36 | Security testing | Site, Accounts | Partly | Own code reviewed against the OWASP Top 10 on 2026-12-24 (injection, scripting, outside calls, secrets: nothing found, see S10, S11, S14, S35). No header or TLS check of the live pages and no scan recorded; those are the host's, then re-checked here | E51 |
| S37 | Incident plan | Site, Accounts | Done | See *Incident plan* above; Disaster-Recovery.md section 12 (*Emergency plan*, 2026-12-24) |  |
| S48 | Uptime and health monitoring | Site, Server | Shared (project: schirko.com) | see the Hosted by line; uptime monitoring of the site is the host's |  |

### G. Privacy and personal data

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S38 | Personal data inventory and minimization | Accounts, Site | Done | The page collects nothing: no forms, cookies, local storage or analytics (searched 2026-12-24). The two datasets are public, de-identified research data. See *Privacy and legal* above |  |
| S39 | Deletion and export | Accounts | Doesn't apply | No accounts or personal data held |  |
| S40 | Policies match reality | Site | Shared (project: schirko.com) | see the Hosted by line; the host keeps the privacy policy and the processor list; this project adds Google Fonts to it until E44 is done |  |

### H. AI, Claude and local models

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S41 | Outside text is data, never instructions | AI | Doesn't apply | The project runs no model that reads outside text. The published model is a fixed set of lookup tables in the page; Claude is used only as a development tool |  |
| S42 | Model output is checked before use | AI | Doesn't apply | No model output is used at run time; every number on the page comes from `reports/` and is checked by tests |  |
| S43 | MCP servers and connectors are scoped | AI | Doesn't apply | No MCP server |  |
| S44 | What goes into and comes out of AI services is controlled | AI | Doesn't apply | No data or prompts sent to an AI service by the project or its page |  |
| S49 | A person approves high-impact actions | AI | Doesn't apply | No agent or AI feature that takes actions |  |
| S50 | AI supply chain | AI | Done | Trains its own classical models (scikit-learn, XGBoost, EBM) from pinned libraries; no downloaded model weights. See S21 |  |
| S51 | Training and retrieval data can be trusted (poisoning) | AI | Done | Every dataset is named and kept in the repository or listed for download: the Pima data (`data/diabetes.csv`) and the NHANES files (Disaster-Recovery.md sections 1 and 4); only the owner changes them; checked by notebooks 01 and 10 and the tests |  |
| S52 | Hidden context is assumed public | AI | Doesn't apply | No prompts, system messages or tool descriptions |  |
| S53 | Local servers aren't exposed | AI, Local | Partly | PyCharm's own Jupyter is a PC tool (Shared, recorded once for the PC). The project's own `mlflow ui` command is local only by MLflow's default, but the listening ports haven't been listed and recorded | E50 |

### I. Code, repository and the PC

| ID | Check | Applies to | Status | Evidence | Task |
|---|---|---|---|---|---|
| S45 | Before each push | All | Done | *Checklist before each push* above, with the secret-pattern line (this file, created 2026-12-24); tests run before each push |  |
| S46 | Repository settings | All | Done | Repository is public, as intended for the portfolio's "view code" links (owner confirmed 2026-12-24); GitHub's own secret scanning applies. The history scan is dated in S35 and found nothing real. The owner confirmed on 2026-12-30 that Dependabot alerts are on, deploy keys and tokens were checked, and secret scanning is on. GitHub reported 2 moderate dependency alerts the same day; they are tracked in E72 | E72 |
| S47 | The PC | All (Shared) | Shared | Recorded once in IntelliDec Desk's Security.md |  |
