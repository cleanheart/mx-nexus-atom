# M2 Repair Changelog

Tested HEAD: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

## Source and test changes

- Fixed malformed newline in Fake Test fixture.
- Changed optional skipped-step handling; required skipped steps remain blocking.
- Bound expected synthetic merge SHA to GitHub PR API `merge_commit_sha`.
- Added fail-closed response-schema validation.
- Added duplicate JSON-key rejection for artifact manifests.
- Closed HTTP error/redirect responses.
- Added adversarial coverage for malformed API payloads, missing/incorrect merge SHA, skipped-step policy, duplicate manifest keys and redirect credential stripping.
- Added an exact-SHA GitHub Actions test runner on the Controller mission branch.

## Repair commits

- Runner introduction: `24439f23bce42a51db0848aba50fe19cb41cde55`
- Fixture syntax repair: `03c1384f1a4f77bb532294ee7270dd4511f3fb2a`
- Skipped-step policy repair: `2d66b7cfcdf87179d82007a85867c368877ab667`
- Synthetic merge API binding: `c364611f416969ca242a174611592f2357a8a958`
- Malformed payload / duplicate-key hardening: `707ed9c9425257d71ae4004e49cd64e50f48e7d5`
- Redirect response cleanup: `ac5251db780e76159f454f2d6221c375a14f29c2`
- Redirect credential regression test: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

## Final exact-head execution

- Run: `48927906044`
- Job: `150482781695`
- Event: `push`
- Tested / checked-out SHA: `aae76c94da369229435b5b3a4bff670cbfbd46bc`
- Fake: 36/36 PASS
- Live API: 1/1 PASS
- Full suite: 359 executed; 358 PASS, 1 SKIP
- Artifact: `16596487316`
- GitHub digest and downloaded ZIP SHA-256: `77a0acd2220691bd51455417a7702c7b290ce85af7a261901b4673363d94df5a`
