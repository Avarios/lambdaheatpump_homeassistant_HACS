"""Enforce Home Assistant's per-module Silver and config-flow Bronze coverage."""
from pathlib import Path
from coverage import Coverage

coverage = Coverage()
coverage.load()
root = Path(__file__).resolve().parents[1] / "custom_components" / "lambda_heat_pump"
failures = []
for path in sorted(root.glob("*.py")):
    _, statements, _, missing, _ = coverage.analysis2(str(path))
    if not statements:
        continue
    covered = len(statements) - len(missing)
    percent = 100 * covered / len(statements)
    minimum = 100 if path.name == "config_flow.py" else 95
    if (path.name == "config_flow.py" and missing) or (path.name != "config_flow.py" and percent <= minimum):
        failures.append(f"{path.name}: {percent:.2f}% (required {'100%' if minimum == 100 else '>95%'})")
if failures:
    raise SystemExit("Coverage below threshold:\n" + "\n".join(failures))
print("Coverage meets the >95% per-module Silver and 100% config-flow thresholds")
