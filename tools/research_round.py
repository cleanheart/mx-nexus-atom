"""Run one MX language research round. Cloud API calls are explicitly opt-in."""
import json
import os
from pathlib import Path
from mx.research_team import TeamTask, call_anthropic, call_openai, run_round

def main():
    sha = os.getenv("GITHUB_SHA") or "0" * 40
    task = TeamTask("mx-native-grammar-001",
        "Review MX Native Language Unicode lexer and typed IR boundaries. "
        "Propose a single small independently testable improvement.", sha)
    providers = {}
    if os.getenv("MX_ENABLE_PAID_PROVIDER_CALLS") == "true":
        if os.getenv("OPENAI_API_KEY") and os.getenv("MX_OPENAI_MODEL"):
            providers["openai"] = lambda prompt: call_openai(prompt, os.environ["OPENAI_API_KEY"], os.environ["MX_OPENAI_MODEL"])
        if os.getenv("ANTHROPIC_API_KEY") and os.getenv("MX_ANTHROPIC_MODEL"):
            providers["anthropic"] = lambda prompt: call_anthropic(prompt, os.environ["ANTHROPIC_API_KEY"], os.environ["MX_ANTHROPIC_MODEL"])
    report = run_round(task, providers)
    output = Path("output")
    output.mkdir(exist_ok=True)
    (output / "research_team.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"task_id": task.task_id, "responded": report["independent_provider_receipts"],
                      "statuses": [r["status"] for r in report["records"]],
                      "verifier": report["verifier"]["status"]}))
if __name__ == "__main__":
    main()
