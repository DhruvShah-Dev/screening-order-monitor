# Security

## Report a problem

Please use **Security > Report a vulnerability** on the GitHub repository rather than a public issue. Do not include patient or confidential data. This is a personal project, so there is no guaranteed response time.

## What protects the data

| Risk | Protection |
|---|---|
| The agent changes data | Database opened read-only; only `SELECT` is authorized; no `ATTACH`, `PRAGMA`, extensions or multiple statements |
| The agent reaches other files or the web | Built-in tools, shell, web and other tool servers are off; it runs in an empty folder |
| Made-up evidence numbers | Each evidence query is re-run; it must return the number and read a column, or count the rows, of a real table or view |
| A saved review is overwritten | The tool server saves once, refuses later submissions, and never writes over an existing results file. `agent.py` deletes the old file before each new run |
| Runaway queries | 20-second limit, 200 rows, 50,000 characters, 1 MB per value |
| Path or SQL tricks through inputs | Dataset and week are accepted only as a number and a date |
| Surprise API charges | API keys and cloud-provider switches are removed; the run is rejected if a key was used |
| The review screen is exposed | It listens on this computer only |
| Secrets in the repository | None are needed. Transcripts, databases, raw downloads and `.env` files are ignored by git |

## Known gaps

- **Prompt injection.** Free text in the database, such as field notes, is read by Claude and could try to steer its conclusions. It cannot give Claude more access, but it could produce a misleading draft. Review drafts before use.
- **Evidence can still be a constant.** The check shows that a query touched real data, not that the number came from it. `SELECT 987654 FROM orders WHERE week_start = '2026-06-08'` passes, and so does a constant next to an unfiltered `COUNT(*)`. After three rejections, evidence that fails is saved but marked unverified. Read the queries before relying on a number.
- **The review screen has no login.** Do not put it on a network without adding one.
- **Files are not encrypted.** Databases and transcripts sit in plain form on disk.
- **Pillow 13.0.0** (installed by Streamlit) had an open advisory, CVE-2026-137940, with no fixed version listed on 2026-12-24. This app does not open user-supplied images. Upgrade when a fix is released.
