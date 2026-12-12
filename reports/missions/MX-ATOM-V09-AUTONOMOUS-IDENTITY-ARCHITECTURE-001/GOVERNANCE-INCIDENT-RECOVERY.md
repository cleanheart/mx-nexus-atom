# Governance Incident and Recovery — MX-ATOM v0.9 Identity Mission

An omission of the Working Branch argument in seven documentation create-file operations caused those files to be written to the repository default branch, main. No source-code or MXBC Contract file was changed by those writes.

Detected Main progression:
- Previous Main SHA: 7f2d7894e438123684e755031c279aa95191b69a
- Accidental Main head: 219bb805da2350d95aa2352fdd1f38f9a9f3f5d9

Recovery:
- Removed the seven unintended documentation paths using a new tree based on the exact previous Main tree.
- Created forward recovery commit 723344582cc4aaed06ed9169130bb17c4bf743bd.
- Updated main with a non-force fast-forward update guarded by expected previous head.
- Verified current Main tree SHA is 3529c6c082afc8907bdea3411a2c58838bb6c802, exactly equal to the previous Main tree.
- Git compare from previous Main to recovery Main reports eight commits ahead and zero changed files.

This restores Main content and tree exactly but does not restore the previous Main commit SHA/history. No force push was used. The seven documentation files were recreated on the designated mission Working Branch with an explicit branch argument.

The incident is disclosed in the mission final evidence. Main history changed; it is not represented as unchanged.
