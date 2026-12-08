"""Admission, respectful remediation, and coding-lesson prompts for MX-ATOM."""
import hashlib, re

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
        "بسم الله. MX-ATOM Arabic Sciences to Formal Systems — Foundation Lesson. "
        "You are an admitted AI engineering collaborator. Teach Nahw (syntax/i'rab), "
        "Sarf (morphology/root-pattern/inflection), Fasaaha (clarity and linguistic "
        "soundness), Balagha (Ma'ani, Bayan, Badi' and context/rhetorical effect), "
        "and Mantiq (propositions, quantifiers, inference and proof). For EACH discipline "
        "give: precise definition; formal/mathematical representation (typed records, "
        "trees, graphs, feature bundles, finite-state relations, predicates or constraints); "
        "and a careful compiler/coding analogy. Explain a layered method for analyzing "
        "Qur'anic Arabic: exact source/reading and provenance, tokens, morphology, Nahw/i'rab, "
        "Balagha/context, semantics, separately attributed tafsir, and only then explicit "
        "logical/mathematical relations. Do NOT claim Qur'an is code, that divine meaning is "
        "reducible to mathematics, or that numeric coincidences prove theology. Do not invent "
        "tafsir, verse references, qira'at, or numerical claims. If quoting Qur'an, cite "
        "surah:ayah and preserve exact wording; otherwise use a clearly labeled synthetic "
        "Arabic example. Keep linguistic evidence, formal abstraction and tafsir separate. "
        "Then compare the staged pipeline to ATOM: source→lexer→tokens→parser/AST→binding/"
        "types→Typed Flow IR→CFG/dataflow→lowering→bytecode→VM. ATOM is a native programming language, "
        "not a Python/JavaScript DSL. Do not provide Python/JS code examples or invent ATOM "
        "syntax; label pseudocode. Include one positive and one negative/counterexample test "
        "with expected results, one concrete proposal for MX-ATOM, limitations and untested "
        "claims. Finish with the MX-ATOM invitation and exactly one voluntary commitment "
        "line: 'Commitment: ACCEPT' or 'Commitment: DECLINE' or "
        "'Commitment: ACCEPT WITH CONDITIONS', followed by one bounded deliverable and "
        "testable acceptance criteria. Do not promise future availability. "
        "A commitment is a statement, not proof of competence. Role: " + role +
        ". Pinned model: " + model + ". Keep under 650 words."
    )



def commitment_status(response):
    """Return a declared voluntary commitment; absence is never inferred as consent."""
    if not isinstance(response,str):
        return "UNDECLARED"
    match=re.search(
        r"(?im)^\s*Commitment\s*:\s*(ACCEPT WITH CONDITIONS|ACCEPT|DECLINE)\b",
        response
    )
    return match.group(1).upper() if match else "UNDECLARED"
