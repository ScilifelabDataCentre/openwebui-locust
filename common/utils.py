from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from locust import events
from locust.html import get_html_report


def _safe_filename(s: str) -> str:
    return "".join(c if c.isalnum() or c in ("-", "_", ".") else "_" for c in s)


def is_single_locustfile_run(environment) -> bool:
    locustfile = getattr(environment.parsed_options, "locustfile", None)
    if not locustfile:
        return False
    parts = [p.strip() for p in str(locustfile).split(",") if p.strip()]
    if len(parts) != 1:
        return False
    p = Path(parts[0])
    if p.exists() and p.is_dir():
        return False
    return True


@events.test_start.add_listener
def mark_started(environment, **kwargs):
    environment._test_was_started = True


def write_locust_html_report(
    *,
    environment,
    report_prefix: str,
    model: Optional[str] = None,
    reports_dir: str = "reports",
    timestamp: Optional[str] = None,
    enabled: bool = True,
) -> Optional[str]:
    """
    Create a Locust HTML report and write it to disk.

    Returns the report path if written, otherwise None.

    Filename format:
      <reports_dir>/<report_prefix>-<model>-<yymmdd-hhmm>.html
    (model part omitted if model is None/empty)
    """
    if not enabled:
        return None
    if not getattr(environment, "_test_was_started", False):
        return
    if getattr(environment.stats.total, "num_requests", 0) == 0:
        return

    # Only do custom auto-report for single locustfile runs
    if not is_single_locustfile_run(environment):
        # In multi-file runs, rely on builtin --html (written on process exit)
        return

    prefix_safe = _safe_filename(report_prefix)
    model_safe = _safe_filename(model) if model else None
    ts = timestamp or datetime.now().strftime("%y%m%d-%H%M")

    os.makedirs(reports_dir, exist_ok=True)

    if model_safe:
        filename = f"{prefix_safe}-{model_safe}-{ts}.html"
    else:
        filename = f"{prefix_safe}-{ts}.html"

    report_path = os.path.join(reports_dir, filename)

    html = get_html_report(environment)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)

    return report_path
