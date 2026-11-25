"""Entry point: `python -m genotrend` runs the full pipeline (T5.1).

Same as `python -m genotrend.cli --report`: CSV -> validate ->
calculate -> 4 charts -> HTML report in output/report.html.
"""
from genotrend.cli import run_pipeline

if __name__ == "__main__":
    raise SystemExit(run_pipeline())
