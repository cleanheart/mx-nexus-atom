# M2 Live GitHub API Execution

Controller code tested: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

The Live test ran in GitHub Actions Run `48927906044`, Job `150482781695`, after Fake Tests passed. The runner used its ephemeral GitHub token with read-only permissions: Contents, Pull Requests and Actions. No token value was printed or read into logs.

Target evidence:

- Repository: `cleanheart/mx-nexus-atom`
- PR: #38
- PR head: `14852c805059af487552e21724447520a5897551`
- PR base: `7f2d7894e438123684e755031c279aa95191b69a`
- GitHub PR API synthetic/test-merge SHA: `ab3c973bbb9f2276a9e18dde1d2bb695c95153c9`
- Pull-request run: `48926469262`
- Run Job: `150478072588`
- Artifact: `16595553559`
- Artifact SHA-256: `2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`

The Controller fetched and checked PR metadata, head/base commits, run event and unique PR association, jobs/steps, artifact metadata, artifact bytes and event manifest. The Live test executed 1 test: PASS, 0 failures/errors/skips.

Important scope distinction: PR #38 is workflow-only. Its manifest correctly says `controller_test_status=NOT_PRESENT`; its Fake/Live workflow steps were skipped. The Live test in Run `48927906044` is the actual execution of the Controller Live Test module against that real GitHub evidence. It does not retroactively claim Controller tests ran inside PR #38.
