"""Shared locations, independent of the working directory."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
QUALITY = REPORTS / "data_quality"
ANALYSIS = REPORTS / "analysis"
