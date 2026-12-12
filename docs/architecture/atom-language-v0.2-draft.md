# ATOM v0.2 Language Core — Draft

Status: Experimental language-front-end foundation; Mirror only.
This document defines the first expanded grammar slice, not the final four-language standard.

## Example

```atom
fn add(a: Int, b: Int) -> Int {
  let total: Int = a + b
  return total
}

fn twice(x: Int) -> Int {
  return add(x, x)
}
```

Meaning: add returns the sum of two integers. twice calls add with the same value twice.

## Pipeline

Unicode source -> lexer_v2 tokens with source positions -> recursive-descent declaration parser + Pratt expression parser -> immutable AST -> static type checker.

The existing v0.1 parser and SUM_EVEN semantics remain unchanged for compatibility.

## Initial grammar

```ebnf
program      = { function } ;
function     = "fn", identifier, "(", [ parameters ], ")", "->", type, "{",
               { let_decl }, "return", expression, "}" ;
parameters   = parameter, { ",", parameter } ;
parameter    = identifier, ":", type ;
let_decl     = "let", identifier, ":", type, "=", expression, separator ;
type         = "Int" | "Bool" ;
expression   = comparison ;
comparison   = additive, { ("==" | "!=" | "<" | "<=" | ">" | ">="), additive } ;
additive     = multiplicative, { ("+" | "-"), multiplicative } ;
multiplicative = unary, { ("*" | "/" | "%"), unary } ;
unary        = ("+" | "-"), unary | primary ;
primary      = integer | identifier | call | "(", expression, ")" ;
call         = identifier, "(", [ expression, { ",", expression } ], ")" ;
```

## Deliberate limitations

- Initial source form uses shared keywords and syntax as an experimental internal representation.
- Unicode identifiers are accepted after NFC normalization; language adapters for pure Bangla, English, Arabic and mixed forms are not yet implemented.
- Only Int and Bool types exist.
- Functions have parameters, local immutable declarations, and one final return.
- No assignment, loops, conditionals, closures, modules, structs, generics, floating point, strings, exceptions, or I/O.
- Parser/type checker are not yet connected to the production bytecode compiler or runtime.
- Type checking validates signatures and expressions but does not execute functions.

## Acceptance tests

Tests cover Unicode tokenization and source locations, CRLF/comments, invalid Unicode, parser structure, precedence, function calls, missing returns, duplicate declarations, unknown identifiers, type mismatches, and Bool comparisons.
