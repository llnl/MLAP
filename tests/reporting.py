"""A pytest plugin that writes a report of every run to output/reports/."""
import platform
import subprocess
import time
from datetime import datetime
from importlib.metadata import version

import pytest
from pipeline import HERE, OUTPUT


def pytest_sessionstart(session):
    session.started, session.rows = time.time(), []


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    if report.when == "call" or report.outcome != "passed":
        expected = hasattr(report, "wasxfail")
        outcome = {"passed": "passed", "failed": "FAILED",
                   "skipped": "expected failure" if expected else "skipped"}[report.outcome]
        item.session.rows.append((item.nodeid, outcome, report.wasxfail if expected else ""))
    return report


def pytest_sessionfinish(session):
    if not session.rows:
        return
    (OUTPUT / "reports").mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "describe", "--always", "--dirty", "--tags"], cwd=HERE, text=True,
                            capture_output=True).stdout.strip()
    count = {o: sum(r[1] == o for r in session.rows) for o in dict.fromkeys(r[1] for r in session.rows)}
    lines = [f"# Test run of {datetime.now():%Y-%m-%d %H:%M}", "",
             f"- Result: {', '.join(f'{n} {o}' for o, n in count.items())}",
             f"- Command: `pytest {' '.join(session.config.invocation_params.args)}`",
             f"- Time: {time.time() - session.started:.0f} s",
             f"- Code: {commit}",
             f"- Python {platform.python_version()}, " + ", ".join(
                 f"{n} {version(n)}" for n in ("numpy", "pandas", "scikit-learn", "xarray", "plotly")),
             "", "| Test | Outcome | Note |", "|---|---|---|"]
    lines += [f"| `{name}` | {outcome} | {note} |" for name, outcome, note in session.rows]
    (OUTPUT / "reports" / f"{datetime.now():%Y-%m-%d_%H%M%S}.md").write_text("\n".join(lines) + "\n")
