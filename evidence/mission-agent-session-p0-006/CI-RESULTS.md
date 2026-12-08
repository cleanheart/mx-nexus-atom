# P0-006 CI Results

Final exact-SHA CI is pending. Earlier failed runs are retained for transparency:
- Run 47976423561, SHA 72a7a601375351549684c8dffc42cbf4dd92b725: 417 tests, one error in overflow test due to asserting the lower-level runtime exception instead of `MXBCV2RuntimeError`.
- Run 47976505673, SHA fdf75245c7cb8d519349da7fbe2eebf79c3ed824: 417 tests, same exception expectation error.
- Run 47976512771, SHA 9190d33e6ce4a44608e28553f4440536e5fe37a1: 417 tests, same exception expectation error.

Run 47976578985 is testing SHA 3c668e1a45793145509aef0287fffeb3150eb18a1; its final result must be checked. Further commits require a new exact-SHA run.
