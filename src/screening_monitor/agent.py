"""Run the Claude agent on one review week, using the signed-in Claude plan (no API key, no API bill).

Claude gets four tools and nothing else: no file access, no shell, no web, no other MCP servers.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import DATA, REPORTS, ROOT
from .db import snapshot_path
from .simulate import CFG

TOOLS = ["get_schema", "scan_week", "run_sql", "submit_findings"]


def find_claude():
    if os.environ.get("CLAUDE_EXE"):
        return os.environ["CLAUDE_EXE"]
    if shutil.which("claude"):
        return shutil.which("claude")
    hits = sorted((Path.home() / ".vscode" / "extensions").glob("anthropic.claude-code-*/resources/native-binary/claude*"),
                  key=lambda p: p.stat().st_mtime)
    if not hits:
        sys.exit("Claude Code not found. Install it, or set CLAUDE_EXE.")
    return str(hits[-1])


def run_week(week, seed=None, model=None):
    seed, a = seed or CFG["demo_seed"], CFG["agent"]
    db = snapshot_path(seed, week)          # also validates both values before they become paths
    if not db.exists():
        raise FileNotFoundError(f"No database for {week}. Run: python -m screening_monitor.db {seed}")
    out = REPORTS / f"s{seed}" / week
    out.mkdir(parents=True, exist_ok=True)
    result = out / "findings.json"
    result.unlink(missing_ok=True)
    # Drop API keys, custom endpoints and cloud-provider switches: any of them could cause a separate bill.
    env = {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE_CODE_USE_")) and k != "CLAUDECODE"}
    with tempfile.TemporaryDirectory() as empty:
        mcp = Path(empty) / "mcp.json"
        mcp.write_text(json.dumps({"mcpServers": {"screening": {
            "command": sys.executable, "args": ["-m", "screening_monitor.mcp_server"],
            "env": {"PYTHONPATH": str(ROOT / "src"), "SM_DB": str(db), "SM_OUT": str(result)}}}}))
        cmd = [find_claude(), "-p", "--model", model or a["model"], "--effort", a["effort"], "--tools", "",
               "--strict-mcp-config", "--mcp-config", str(mcp), "--setting-sources", "", "--no-session-persistence",
               "--allowedTools", ",".join(f"mcp__screening__{t}" for t in TOOLS),
               "--system-prompt", (ROOT / "prompts" / "investigator.md").read_text(encoding="utf-8"),
               "--output-format", "stream-json", "--verbose"]
        p = subprocess.run(cmd, input=f"Review the week starting {week}.", capture_output=True, text=True,
                           encoding="utf-8", cwd=empty, env=env, timeout=a["timeout_s"])
    (out / "transcript.jsonl").write_text(p.stdout, encoding="utf-8")
    ev = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]
    init = next((e for e in ev if e.get("subtype") == "init"), {})
    if init.get("apiKeySource", "none") != "none":
        raise RuntimeError("An API key was used; stopping so nothing is billed.")
    end = next((e for e in ev if e.get("type") == "result"), {})
    if not result.exists():
        raise RuntimeError(f"No findings submitted for {week}: {end.get('result') or p.stderr[-500:]}")
    d = json.loads(result.read_text())
    d["run"] = {"model": model or a["model"], "effort": a["effort"], "turns": end.get("num_turns"),
                "seconds": round(end.get("duration_ms", 0) / 1000), "tools": init.get("tools"), "seed": seed}
    result.write_text(json.dumps(d, indent=1))
    from .report import write_report
    write_report(seed, week)
    return d


def main(weeks):
    """Run the given weeks (default: every review week of the demo dataset), three at a time."""
    seed = CFG["demo_seed"]
    key_weeks = sorted(p.stem.split("_")[-1] for p in DATA.glob(f"screening_s{seed}_*.db"))
    with ThreadPoolExecutor(3) as ex:
        jobs = {ex.submit(run_week, wk): wk for wk in weeks or key_weeks}
        for j in as_completed(jobs):
            try:
                d = j.result()
                print(jobs[j], len(d["findings"]), "findings,", len(d["dismissed"]), "dismissed,",
                      d["run"]["seconds"], "s", d["open_problems"], flush=True)
            except Exception as e:
                print(jobs[j], "FAILED:", e, flush=True)
                for k in jobs:
                    k.cancel()          # e.g. usage limit reached: do not keep trying


if __name__ == "__main__":
    main(sys.argv[1:])
