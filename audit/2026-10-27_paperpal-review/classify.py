"""Rule-based triage of Paperpal word-level ops. Categories: safe, context, risky, incorrect (see 15_paperpal_language_review.md)."""
import json, re, collections
ops = json.load(open("audit/2026-10-27_paperpal-review/word_ops.json"))
TENSE = re.compile(r"^(is|are|was|were|does|did|do|has|have|had|shows?|showed|finds?|found|measures?|measured|chooses?|chose|models?|modeled|documents?|documented|results?|suggests?|suggested|obtains?|gives?|gave)$", re.I)
PROTECT = re.compile(r"jackknife|bootstrap|coefficient|interval|root|lineage|pre-?specified|post hoc|post-hoc|phi|WLS|CAPA|SE|CI|S1|S2|MMLU|LLM|equivalen|bound|estimat|associat|effect|evidence|stable|significan|cause|causal|may|might|could|can|suggest|likely|probably|hypothes|RQ|H1|H2|Eq|Fig|TABLE|Section|Supplementary|\d|\[|\]|\$|\\|%", re.I)
def cat(o):
    a, b = o["orig"], o["new"]
    if re.search(r"\S[-–]\S|[a-z][A-Z]", a) and " " not in a.strip() and len(a) > 12: return "incorrect", "extraction artefact (words merged by the report PDF)"
    if re.search(r"\d|twelve|eleven|ten|nine|eight|seven|six|five|four|three|two|one", a + " " + b, re.I): return "risky", "touches a number or numeral style"
    if PROTECT.search(a + " " + b): return "risky", "touches a technical term, claim wording, citation or symbol"
    aw, bw = a.split(), b.split()
    if len(aw) == 1 and len(bw) == 1 and (TENSE.match(a) or TENSE.match(b)) and a.lower() != b.lower(): return "risky", "tense or number-agreement change (meaning of present vs past)"
    if re.fullmatch(r"[,;:.]?", a) and re.fullmatch(r"[,;:.]?", b): return "context", "punctuation choice (comma/semicolon/colon)"
    if o["tag"] in ("insert", "delete") and (a or b) in (",",): return "context", "comma added or removed"
    if a.lower() == b.lower(): return "safe", "capitalisation only"
    if len(aw) == 1 and len(bw) == 1 and a.lower() in ("a", "an", "the") or b.lower() in ("a", "an", "the"): return "context", "article added or removed"
    return "context", "wording change (not clearly meaning-preserving)"
out = collections.Counter()
for o in ops:
    o["category"], o["reason"] = cat(o); out[o["category"]] += 1
json.dump(ops, open("audit/2026-10-27_paperpal-review/word_ops_classified.json", "w"), indent=1, ensure_ascii=False)
print(dict(out), len(ops))
