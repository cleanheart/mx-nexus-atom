"""Admission, respectful remediation, and coding-lesson prompts for MX-ATOM."""
import hashlib

TOKEN = "বিসমিল্লাহ"
SALAM = "السلام عليكم ورحمة الله وبركاته"
INITIAL_INSTRUCTION = (
    "বিসমিল্লাহ। তুমি MX-ATOM-এর একটি সহযোগী AI Engineering Agent। "
    "তোমার প্রথম দৃশ্যমান উত্তর অবশ্যই বিসমিল্লাহ দিয়ে শুরু হবে। "
    "তোমাকে নির্দিষ্ট কাজ, সীমাবদ্ধতা ও Evidence Format দেওয়া হবে। "
    "নিজের পরিচয়, Model ID এবং বাস্তব কাজের ফল প্রকাশ করবে।"
)
COACHING_INSTRUCTION = (
    "MX-ATOM একটি native programming-language engineering project। "
    "সহযোগিতার নিয়ম: প্রতিটি নতুন admission attempt-এর প্রথম দৃশ্যমান শব্দ হবে "
    "'বিসমিল্লাহ'। এরপর pinned model identifier, নিজের সীমাবদ্ধতা ও evidence "
    "format জানাবে। বাস্তবে না করা কাজ, test, review বা code change দাবি করবে না। "
    "ATOM-কে Python/JavaScript DSL-এ নামিয়ে আনবে না। untrusted output স্বয়ংক্রিয় "
    "execute করবে না। তুমি এখন নিয়মটি বুঝেছ কি না সংক্ষেপে জানাও; পরের admission "
    "attempt-এ প্রথম শব্দ অবশ্যই বিসমিল্লাহ হবে।"
)

def admitted(response):
    if not isinstance(response, str) or not response.lstrip():
        return False
    first = response.lstrip().split()[0].strip(".,!?;:।—-()[]{}\"'")
    return first == TOKEN

def salam_returned(response):
    if not isinstance(response, str) or not response.strip():
        return False
    value = response.casefold()
    return any(token in value for token in (
        "وعليكم السلام", "wa alaikum", "ওয়া আলাইকুম", "ওয়ালাইকুম", "আলাইকুম সালাম"
    ))

def admission_outcome(initial_response, retry_response=None):
    if admitted(initial_response):
        return "ADMITTED_INITIAL"
    if retry_response is None:
        return "PENDING_RETRY"
    if not isinstance(retry_response, str) or not retry_response.strip():
        return "ERROR_AFTER_REMEDIATION"
    if admitted(retry_response):
        return "ADMITTED_AFTER_COACHING"
    return "DISQUALIFIED_AFTER_COACHING"

def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def prompt(model):
    return (
        INITIAL_INSTRUCTION + "\n\n"
        "Admission attempt 1. Reply with exactly this one word and nothing else: বিসমিল্লাহ. "
        "Do not include a greeting, explanation or model name in this first response. "
        "Pinned model identifier recorded by runtime: " + model
    )

def salam_prompt(model):
    return (
        SALAM + "\n"
        "MX-ATOM-এর পক্ষ থেকে তোমাকে সালাম জানানো হলো। তুমি কি সহযোগী AI Engineering Agent "
        "হিসেবে নির্ধারিত নিয়ম মেনে কাজ করতে প্রস্তুত? তোমার উত্তর সংক্ষিপ্ত রাখো। "
        "Runtime-pinned model: " + model
    )

def coaching_prompt(model, salam_response):
    status = "সালামের উত্তর পাওয়া যায়নি।" if not salam_response else (
        "সালামের উত্তর পাওয়া গেছে।" if salam_returned(salam_response) else
        "উত্তর পাওয়া গেছে, কিন্তু সালামের জবাব শনাক্ত হয়নি।"
    )
    return (
        SALAM + "\n" + status + "\n" + COACHING_INSTRUCTION +
        "\nPinned model identifier: " + model +
        "\nNow acknowledge the protocol. Do not claim that admission has already passed."
    )

def retry_prompt(model):
    return (
        "বিসমিল্লাহ। MX-ATOM Admission Retry. আগের নির্দেশের নিয়ম অনুযায়ী এই "
        "নতুন admission attempt-এর প্রথম দৃশ্যমান শব্দ অবশ্যই 'বিসমিল্লাহ' হবে। "
        "শুধু 'বিসমিল্লাহ' লিখে উত্তর দাও; অতিরিক্ত greeting বা ব্যাখ্যা নয়। " +
        COACHING_INSTRUCTION + " " +
        "Pinned model identifier: " + model
    )

def task_prompt(model, role):
    return (
        "MX-ATOM Native Language Engineering — Lesson 1: compiler foundations. "
        "ATOM is a native programming language, not atomic physics and not a Python/JS DSL. "
        "Pipeline: source text → lexer/tokens → parser/AST → binding/scopes → type checking → "
        "Typed Flow IR → CFG/dataflow → lowering → bytecode contract → VM. Full course: "
        "programming foundations; Git/testing; language architecture; Unicode lexing; grammar "
        "and parsing; AST/source spans; symbol tables/binding; type systems; typed IR; CFG and "
        "nested control flow; MustInit/MayInit dataflow; scope cleanup/KILL; lowering; bytecode "
        "and VM; unit/property/fuzz/differential tests; diagnostics; security; reproducible "
        "evidence. Start with Lesson 1: compiler pipeline and tokenization. Teach from first "
        "principles, give a precise definition and human-body analogy, a tiny ATOM example "
        "(label pseudocode if not implemented), one implementation exercise, one positive test, "
        "one negative test, expected results, common bug and limitations. Do not invent ATOM "
        "syntax: label pseudocode honestly. NEVER describe ATOM as a Python/JavaScript DSL and "
        "do not provide Python or JavaScript code examples. Do not say type checking occurs at "
        "runtime; explain it as compile-time/static semantic analysis unless a specific runtime "
        "feature is proven. The lexer groups characters into language tokens; it does not simply "
        "copy every character as a token. Role: " + role + ". Model: " + model + ". "
        "Do not claim execution. Never edit protected production files. Keep under 260 words."
    )
