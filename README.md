# Screening performance monitoring agent

[![tests](https://github.com/DhruvShah-Dev/screening-order-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/DhruvShah-Dev/screening-order-monitor/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Claude agent that reviews weekly screening-test orders in a SQL database. It investigates unusual changes by territory and provider, labels each one a **business signal** or a **data problem**, and drafts a one-page summary for a person to approve. Known anomalies are planted in the data, so its catch rate is measured.

> **The weekly data is simulated.** No public source was found with weekly orders by provider. Results below are not real-world accuracy. This is a demonstration, not a product or advice. Do not load patient data. See the [disclaimer and terms](DISCLAIMER.md).

![Share of 40 planted anomalies caught and labeled correctly: Claude agent 80%, detector with fixed rules 60%, 30 percent rule 52%](docs/images/results.png)

## Results

One held-out dataset: 10 review weeks, 40 planted anomalies, one agent run per week (`claude-opus-5-6`).

| Method | Caught | Caught and labeled right | False alarms per week |
|---|---|---|---|
| **Claude agent** | 33/40 (82%) | **32/40 (80%, 95% CI 65-90%)** | **0.2** |
| Same detector + fixed labeling rules | 30/40 (75%) | 24/40 (60%, 95% CI 45-74%) | 1.7 |
| "Changed 30% vs. last 4 weeks" + same rules | 28/40 (70%) | 21/40 (52%, 95% CI 37-67%) | 140.5 |

- On the 30 anomalies that both Claude and the detector reported, Claude labeled 29 correctly and the fixed rules 24. The rules never recognise a provider whose ID was split.
- All 207 evidence numbers were reproduced by re-running their queries. This proves the number, not the interpretation.
- The detector alone was also tested on 20 held-out datasets (800 anomalies): 82% caught, 95% CI 79-85%, 1.9 false alarms a week.

**What it misses.** Seven anomalies were not reported, and six of those were small or medium in a business category: both campaign surges, two provider surges, a small territory drop and a small provider stop; the seventh was a small ID split. The detector flagged none of the seven. One real 34% territory decline was called a data problem (low confidence) in Thanksgiving week.

Details: [agent](reports/eval_agent.md), [detector](reports/eval_detector.md), [example draft](reports/s101/2026-06-08/report.md).

## What is real and what is simulated

| Real | Simulated |
|---|---|
| 400 providers' state, specialty, test types and annual volume, from the CMS Medicare *Physician & Other Practitioners by Provider and Service* file | Weekly orders and dates, territories, sites, load log, field notes, every anomaly |

- CMS lists who **billed** a service, not who ordered it. It stands in here for ordering volume.
- Volumes are multiplied by 3 as a rough allowance for non-Medicare patients. This is an assumption.
- Providers are 50 per territory, limited to individuals with 4 to 60 scaled orders a week.
- Provider numbers and names are replaced with made-up IDs, so no output attaches an invented anomaly to a named clinician. This is pseudonymization, not anonymization ([details](DISCLAIMER.md)).
- As a separate check, the detector also runs on [real CDC weekly counts](reports/real_data_check_cdc.md). There is no answer key for that, so no accuracy is claimed.

## How it works

```mermaid
flowchart LR
  A[Public CMS<br>provider profiles] --> B[Simulated weekly orders<br>+ planted anomalies]
  B --> C[(Weekly SQLite<br>database)]
  B -.-> K[Answer key]
  C --> D[Detector<br>flags changes]
  D --> E[Claude agent<br>read-only SQL]
  C --> E
  E --> F[Draft with<br>re-checked numbers]
  F --> G[Person approves,<br>edits or rejects]
  F -.-> S[Scoring]
  K -.-> S
```

1. `detect.py` removes season and holiday effects, then flags unusual providers and territories and two integrity problems.
2. Claude gets four tools: read the schema, read the flags, run read-only SQL, submit findings. It has no file, shell or web access, and each week's database holds only what was known by then. The answer key is in `truth/`, outside its reach.
3. Submissions are rejected until every new flag is handled and every evidence number matches a query that reads the data (after three rejections, a mismatch is saved but marked). Once accepted, a review cannot be resubmitted.
4. `report.py` writes the draft. `app.py` lets a reviewer approve, edit or reject. The draft is not sent to anyone, but the agent's query results do go to Claude.

![Review screen showing a file that was loaded twice, with chart, reasoning and approve, edit or reject controls](docs/images/review-screen.png)

## Run it (Windows PowerShell)

You need Python 3.11 or later and [Claude Code](https://claude.com/claude-code) signed in. Everything except the agent step works without Claude.

```powershell
git clone https://github.com/DhruvShah-Dev/screening-order-monitor.git
cd screening-order-monitor
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH = "src"

python -m screening_monitor.fetch_real           # download CMS and CDC data
python -m screening_monitor.db                   # build 10 weekly databases (about 850 MB)
python -m screening_monitor.agent 2026-06-08     # review one week; no date = all ten
python -m screening_monitor.evaluate agent       # also: detector, cdc
streamlit run app.py                             # review screen
python -m pytest -q
```

**Cost:** no API bill. The agent uses the Claude Code sign-in from your existing plan, removes any API key from its environment, and stops if one is used. Runs count toward your plan's usage limits; turn off "extra usage" in your Claude settings to rule out charges.

## Use the MCP server on its own

Any MCP client that can start a local server can use the four tools. Build a database first (`fetch_real`, then `db`, above).

| Tool | What it does |
|---|---|
| `get_schema` | Lists the tables, columns and what they mean |
| `scan_week` | Returns the detector's flags for the review week |
| `run_sql` | Runs one read-only `SELECT`, at most 200 rows |
| `submit_findings` | Checks the review and saves it once |

`SM_DB` is the weekly database to read. `SM_OUT` is the JSON file to write; its folder must exist. If the file already exists, submissions are refused, so choose a new name for each review.

```json
{
  "mcpServers": {
    "screening": {
      "command": "C:\\path\\to\\screening-order-monitor\\.venv\\Scripts\\python.exe",
      "args": ["-m", "screening_monitor.mcp_server"],
      "env": {
        "PYTHONPATH": "C:\\path\\to\\screening-order-monitor\\src",
        "SM_DB": "C:\\path\\to\\screening-order-monitor\\data\\screening_s101_2026-06-08.db",
        "SM_OUT": "C:\\path\\to\\screening-order-monitor\\data\\my-review.json"
      }
    }
  }
}
```

The restrictions on files, shell and web come from `agent.py`, not from this server. Your own client keeps whatever other tools it has.

## Limits

- The same author designed the anomalies, the detector and the prompt. Real problems will be messier, so expect lower scores on real data.
- 40 anomalies and one run per week give wide ranges. A second run could differ by a few.
- Thresholds and prompt were tuned on separate datasets (seeds 1-8) and frozen before scoring; `truth/frozen.sha256` records the versions.
- A change that hits every territory at once is treated as a season effect and missed.
- Findings about something planted in an earlier week count neither for nor against. There were 9, all consistent with the answer key.
- Before using real orders, check that your privacy rules allow the data to be sent to Claude.
- The query size limits were tightened after scoring. The scored runs stayed well inside the new output limit.
- The evidence check and submission rules were also tightened after scoring. The agent was not re-run, so the results above come from the earlier version.

## More

[Security](SECURITY.md) · [Disclaimer and terms](DISCLAIMER.md) · [MIT License](LICENSE)

Data: CMS and CDC. Independent project, not affiliated with or endorsed by Anthropic, CMS or CDC.
