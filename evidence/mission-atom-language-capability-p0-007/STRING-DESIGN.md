# String Design

String is a compile-time semantic value represented by an immutable AST StringLiteral containing a Unicode scalar sequence. Source text is NFC, valid UTF-8, and each literal/folded concatenation is bounded to 65,536 UTF-8 bytes. Supported operations: literal, literal+literal, literal==literal, literal!=literal. String concatenation returns a compile-time String value; equality returns Bool. No String parameter, local, function return, runtime allocation, or runtime representation exists. Every executable expression must fold to an existing Int or Bool value before lowering.
