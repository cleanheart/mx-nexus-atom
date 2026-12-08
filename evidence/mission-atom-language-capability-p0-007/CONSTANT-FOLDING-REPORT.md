# Constant Folding Report

Source SHA: 645151d51b015e24665997cdcdf026b814e3f973.

Semantic analysis recognizes String as an expression-only type. Constant String + folds to StringLiteral; String ==/!= String folds to BoolLiteral. Both linear and CFG compilers run folding after semantic validation and before lowering. The CFG contains only existing Int/Bool operations. `"MX" + "ATOM" == "MXATOM"` folds to Bool true and lowers to existing CONST_BOOL. No String constant section, Type ID, or opcode is emitted.

Verified by Actions run #177 (47981177761), exact tested SHA 645151d51b015e24665997cdcdf026b814e3f973. The dedicated test confirms the folded AST is BoolLiteral(true) and the MXBC runtime returns true.
