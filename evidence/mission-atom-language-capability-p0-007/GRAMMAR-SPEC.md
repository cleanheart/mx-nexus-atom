# Grammar Addition

Primary ::= INT | STRING | true | false | IDENT | call | '(' Expression ')'
STRING ::= '"' { UTF8Scalar | Escape } '"'
Escape ::= '\"' | '\\' | '\n' | '\r' | '\t'

Existing Pratt precedence applies: equality at precedence 1; '+' at precedence 2. Semantics permit String + String -> String and String == String / String != String -> Bool. Mixed operands and non-String arithmetic are rejected. String may not be declared as a runtime local, parameter, or function return type.
