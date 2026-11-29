# MX v0.1 grammar (implemented subset)

NFC source, 1–4096 Unicode code points. LF or CRLF line endings. ASCII spaces and tabs may surround lines; blank lines and whole-line # comments are ignored. Unicode categories C and Z are rejected except ASCII space, tab and LF after CRLF conversion. Identifiers use ASCII letters followed by ASCII letters, digits or underscore. Keywords are exact Arabic spellings, not natural-language interpretation.

After ignoring blank/comment lines and trimming ASCII space/tab, the seven declarations are ordered:

```ebnf
program = root, input, pattern, condition, result, reference, status ;
root = "جذر", gap, "SUM_EVEN" ;
input = "مدخل", gap, identifier, ": List<Int>" ;
pattern = "صيغة", gap, "FILTER_EVEN_THEN_SUM" ;
condition = "شرط", gap, "item % 2 == 0" ;
result = "نتيجة", gap, "Int" ;
reference = "تحقيق", gap, "reference: ", identifier ;
status = "حكم", gap, ("موقوف" | "مقبول" | "مردود") ;
gap = " ", { " " | TAB } ;
identifier = letter, { letter | digit | "_" } ;
```

Each declaration occupies one line. Runtime status remains pending regardless of source claim. Only SUM_EVEN is implemented. This is a line-based lexical boundary, not yet a general token-stream lexer. Next: token kinds and source spans, followed by typed IR. No external AI integration is present in the inspected repository tree as of 2026-11-29.
