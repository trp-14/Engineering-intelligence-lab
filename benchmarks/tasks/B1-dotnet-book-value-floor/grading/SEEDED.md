# B1 seeded defect (never copied into an agent worktree)

`Domain/Depreciation.cs::BookValue` lost the floor at salvage value: after the useful life the straight-line formula keeps subtracting, so book value drops below salvage and eventually below zero.

Exactly at the end of the useful life the formula happens to return the salvage value, so the bug only shows after the end of life. The visible tests only cover assets within their useful life, so the existing suite passes on the start state.

Verified offline with a compile-only harness: visible `DepreciationTests` 12/12 pass on the start state; hidden unit tests fail 3/6 on the start state (-8333.33, 4583.33, -7100) and pass 6/6 with the reference.
