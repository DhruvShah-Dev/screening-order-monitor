"""Screening performance monitoring agent."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA, TRUTH, REPORTS = ROOT / "data", ROOT / "truth", ROOT / "reports"
