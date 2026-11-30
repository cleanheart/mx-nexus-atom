"""Offline Arabic linguistic pattern research, without external API requests."""
from pathlib import Path
import argparse,json
from mx.research_lab import generate_research_round

def main():
    p=argparse.ArgumentParser(description="MX ATOM Arabic laboratory")
    p.add_argument("--input",required=True,help="UTF-8 Arabic source file")
    p.add_argument("--output",default="output/lab/round.json")
    a=p.parse_args()
    result=generate_research_round(Path(a.input).read_text(encoding="utf-8"),())
    out=Path(a.output);out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Arabic source analyzed; no external AI call; result: {out}")
if __name__=="__main__":main()
