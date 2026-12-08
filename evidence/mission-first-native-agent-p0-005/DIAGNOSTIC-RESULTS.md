# P0-005 Diagnostic Results

Required cases: invalid token, malformed syntax, missing delimiter/EOF, semantic scope error. P0-004 already provides structured semantic scope diagnostics with source span and caret.

Lexer/parser errors are being unified under structured diagnostics in this mission. The final status will be based on exact-SHA CI; no unexecuted diagnostic test is counted as passed.
