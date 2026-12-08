"""Admission protocol helpers."""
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
