"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ
Arabic-first daily Majlis evidence digest from existing user-authorized receipts.

Honest zero-input behavior: no AI model was called, no review was completed.
A structurally valid SHA is not provider authentication or scholarly approval.
"""
from __future__ import annotations
import argparse
import datetime
import hashlib
import json
from pathlib import Path

MAX_FILES=500
MAX_ENTRY_BYTES=24000

def assess(paths: list[Path]) -> dict:
    entries=[]
    errors=[]
    for path in paths[:MAX_FILES]:
        try:
            if path.stat().st_size>MAX_ENTRY_BYTES:
                raise ValueError("oversized_receipt")
            entry=json.loads(path.read_text(encoding="utf-8"))
            if type(entry) is not dict:
                raise ValueError("not_object")
            model=entry.get("model_ref") or entry.get("model_id")
            answer=entry.get("response")
            digest=entry.get("response_sha256")
            if not isinstance(model,str) or not model.strip():
                raise ValueError("unknown_model")
            if entry.get("status")!="responded":
                raise ValueError("not_completed_inference")
            if not isinstance(answer,str) or len(answer.strip())<15:
                raise ValueError("missing_response")
            if hashlib.sha256(answer.strip().encode("utf-8")).hexdigest()!=digest:
                raise ValueError("digest_mismatch")
            entries.append({"model_id":model,"response_sha256":digest,"slot":entry.get("slot"),
                "task":"peer_critique" if entry.get("task_type")=="peer_critique" else "primary",
                "source_file":path.name,"reviewed_scholarly":False,
                "externally_authenticated":False})
        except (OSError,ValueError,TypeError) as exc:
            errors.append({"file":path.name,"error":str(exc)})
    models=sorted(set(e["model_id"] for e in entries))
    primary=sum(1 for e in entries if e["task"]=="primary")
    critiques=len(entries)-primary
    return {
       "schema_version":"ATOM-MAJLIS-1",
       "generated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
       "language_original":"ar",
       "responses_with_valid_local_digest":len(entries),
       "distinct_claimed_model_ids":len(models),
       "independently_authenticated_model_calls":0,
       "primary_responses":primary,"peer_critique_responses":critiques,
       "ten_by_ten_complete":False,
       "scholarly_accepted_claims":0,
       "auto_rejected_claims":0,
       "model_ids":models,"entries":entries,"errors":errors,
       "assessment":"digest_only_not_model_identity_or_truth",
    }

def write_digest(report:dict,output:Path) -> None:
    output.mkdir(parents=True,exist_ok=True)
    (output/"majlis.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    text=f"""بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# تقرير مجلس MX ATOM اليومي

- اللغة الأصلية: العربية.
- إجمالي الأجوبة المسجلة ذات بصمة صحيحة: {report["responses_with_valid_local_digest"]}.
- عدد مُعرِّفات النماذج المختلفة المدَّعاة: {report["distinct_claimed_model_ids"]}.
- الاستدعاءات المستقلة المصادق عليها خارجياً: {report["independently_authenticated_model_calls"]}.
- الأجوبة الابتدائية: {report["primary_responses"]}.
- المراجعات المتبادلة المسجلة: {report["peer_critique_responses"]}.
- اكتمال مناظرة ١٠×١٠: لا؛ تحتاج إلى إثبات منفصل للهوية والسجلات.
- الادعاءات الشرعية/العلمية المقبولة: {report["scholarly_accepted_claims"]}.
- المرفوض تلقائياً دون مراجعة مستقلة: {report["auto_rejected_claims"]}.
- الاستثناءات في السجلات: {len(report["errors"])}.

**تنبيه:** هذه إحصاءات الملفات المرفوعة بإذن، وليست دليلاً بذاتها على صدق النموذج أو صحة كل جواب. لا يغيّر التقرير أوزان أي نموذج ولا ينشر روايات الحديث دون تحقيق.
"""
    (output/"REPORT_AR.md").write_text(text,encoding="utf-8")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",default="research_intake")
    parser.add_argument("--output",default="output/majlis")
    args=parser.parse_args()
    files=sorted(Path(args.input).glob("*.json")) if Path(args.input).exists() else []
    report=assess(files)
    write_digest(report,Path(args.output))
    print(json.dumps({"responses":report["responses_with_valid_local_digest"],
        "claimed_distinct_models":report["distinct_claimed_model_ids"],
        "externally_verified":0,"real_ten_by_ten":False},ensure_ascii=False))
if __name__=="__main__":main()
