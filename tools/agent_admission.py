"""Admission and bounded task prompt helpers."""
import hashlib
TOKEN="বিসমিল্লাহ"
INSTRUCTION=("বিসমিল্লাহ। তুমি MX-ATOM-এর একটি সহযোগী AI Engineering Agent। "
"তোমার প্রথম দৃশ্যমান উত্তর অবশ্যই বিসমিল্লাহ দিয়ে শুরু হবে। "
"তোমাকে নির্দিষ্ট কাজ, সীমাবদ্ধতা ও Evidence Format দেওয়া হবে। "
"নিজের পরিচয়, Model ID এবং বাস্তব কাজের ফল প্রকাশ করবে।")
def admitted(response):
 return isinstance(response,str) and bool(response.lstrip()) and response.lstrip().split()[0] == TOKEN
def digest(text):
 return hashlib.sha256(text.encode("utf-8")).hexdigest()
def prompt(model):
 return (INSTRUCTION+"\n\nAdmission check: Reply with exactly this one word and nothing else: বিসমিল্লাহ. "
 "Do not include any greeting, explanation or model name in this first response. "
 "Your pinned model identifier will be recorded by the runner as: "+model)
def task_prompt(model,role):
 return ("MX-ATOM is a native programming-language project: lexer, parser, AST, type checker, "
 "typed IR, compiler, bytecode and VM. It is NOT atomic physics or materials science. "
 "Your runtime model identifier is "+model+". Your role is "+role+". "
 "Current semantic question: ATOM Int must preserve exact integer arithmetic. A reference "
 "calculation yields 9999000000000000002, which exceeds signed Int64 and is not exactly "
 "representable by IEEE-754 binary64. Propose one deterministic integer rule, one concrete "
 "counterexample, and one falsifiable ATOM source-level test. Do not claim to run code. "
 "Keep the response under 140 words.")
