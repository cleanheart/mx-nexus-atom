#!/usr/bin/env python3
"""Execute tests, record machine-readable and cinematic HTML reports."""
import datetime
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys

root=Path(__file__).resolve().parents[1]
out=root/"output"
out.mkdir(exist_ok=True)
p=subprocess.run([sys.executable,"-m","unittest","discover","-s","tests","-v"],
                 cwd=root, capture_output=True, text=True, timeout=90)
log=(p.stdout+"\n"+p.stderr)[-24000:]
match=re.search(r"Ran (\d+) tests?", log)
count=int(match.group(1)) if match else 0
report={
 "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "tests": count, "passed": p.returncode == 0 and count == 16,
 "external_ai_calls": 0, "scholarly_validation": False,
 "environment": "github-actions" if os.getenv("GITHUB_ACTIONS") else "local",
 "log": log,
}
(out/"report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2),encoding="utf-8")
status="PASS" if report["passed"] else "FAIL"
page=f"""<!doctype html><html lang="bn"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MX Research Cinema — Evidence Run</title>
<style>
body{{background:#081428;color:#e5f2ff;font:18px system-ui;margin:5vw;line-height:1.7}}
article{{border:1px solid #32516d;background:#142943;border-radius:18px;padding:24px;max-width:850px}}
strong{{color:#89e7bb}} pre{{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}}
small{{color:#a8c5dd}}
</style>
<article><h1>MX NEXUS ATOM · Research Cinema</h1>
<h2>Test Engine → Evidence → Verification</h2>
<p>ফলাফল: <strong>{status}</strong> | পরীক্ষা: {count}</p>
<p>পরিবেশ: {html.escape(report["environment"])}</p>
<p>UTC: {html.escape(report["timestamp_utc"])}</p>
<small>এটি প্রকৃত সফটওয়্যার পরীক্ষার রিপোর্ট। Claude AI কল বা আলেমের অনুমোদন নয়।</small>
<details><summary>পরীক্ষার সম্পূর্ণ লগ</summary><pre>{html.escape(log)}</pre></details></article></html>"""
(out/"index.html").write_text(page,encoding="utf-8")
print(json.dumps({"tests":count,"passed":report["passed"],"environment":report["environment"]}))
sys.exit(0 if report["passed"] else 1)
