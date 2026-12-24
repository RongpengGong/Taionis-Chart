"""Exercise real file I/O, output verification and mutation protection."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]


def call(*args, ok=True):
    cp = subprocess.run(
        [sys.executable, str(root / "run.py"), *map(str, args)],
        cwd=root,
        capture_output=True,
    )
    data = json.loads(cp.stdout)
    assert data["ok"] == ok, data
    return data


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp) / "中文 Example"
    source = "examples/points.png"
    base = ["--input", source]
    scan = Path(tmp) / "scan"
    call("inspect", *base, *["--calibration", "examples/axes.json"], "--out", scan)
    args = ["build", *base, *[], "--plan", scan / "plan.json", "--out", out]
    data = call(*args)
    result = Path(data["output"])
    m = data["metrics"]
    assert result.exists() and (out / "review.html").is_file()
    from openpyxl import load_workbook

    ws = load_workbook(result).active
    assert (
        m["points"] == 10
        and abs(ws["C2"].value - 14) < 0.21
        and len(ws._charts[0].series) == 2
    )
    check = ["check", *base, "--out", out]
    assert call(*check)["verified"]
    call(*args, ok=False)
    with result.open("ab") as f:
        f.write(b"changed")
    call(*check, ok=False)
print("Chart workflow passed")
