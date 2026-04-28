"""Generate HTML data-quality reports for every raw dataset.

Run: `python -m pipeline.profile`
Output: data/profiling/<dataset>_profile.html
"""

from __future__ import annotations

import sys

from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import load_settings
from pipeline.utils.io import read_csv

log = get_logger(__name__)


def run() -> None:
    configure_logging()
    settings = load_settings()

    try:
        from ydata_profiling import ProfileReport
    except ImportError as exc:
        log.error(
            "ydata-profiling is not installed. `pip install ydata-profiling`. (%s)",
            exc,
        )
        sys.exit(1)

    for key, src in settings.sources.items():
        path = settings.raw_dir / src["file"]
        if not path.exists():
            log.warning("Skipping %s: %s not found", key, path)
            continue

        log.info("Profiling %s (%s)", key, path.name)
        df = read_csv(path, sep=src.get("sep", ","), encoding=src.get("encoding", "utf-8"))
        report = ProfileReport(
            df,
            title=f"AdPulse — {key} profile",
            minimal=True,
            explorative=False,
        )
        out = settings.profiling_dir / f"{key}_profile.html"
        report.to_file(out)
        log.info("Wrote %s", out.relative_to(settings.repo_root))


if __name__ == "__main__":
    run()
