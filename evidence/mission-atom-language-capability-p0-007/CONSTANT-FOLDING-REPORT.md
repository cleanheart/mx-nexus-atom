# Constant Folding Report

The source is type-checked with String as an expression-only semantic type. Constant String + folds to StringLiteral; String ==/!= String folds to BoolLiteral. Both linear and CFG compilers invoke folding after semantic validation and before lowering. The resulting CFG contains only existing Int/Bool operations. `"MX" + "ATOM" == "MXATOM"` folds to Bool true and lowers to existing CONST_BOOL. No String constant section, Type ID, or opcode is emitted.
