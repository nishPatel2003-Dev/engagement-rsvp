# Data corpus

> **Owns:** the data-corpus audit rules: registry ownership, the registry-and-child repair pair, and the row and query-rule boundaries.
> **Read when:** `docs/data/` is in scope or a registry row and its child doc may drift.

## Data corpus checks

`docs/data/` is one audit unit: `data_sources.md` is the root entry point
(corpus membership is enforced by `doc_check`). Repair a registry row together
with the owning child doc in the same repair group. Registry rows stay within
the row guide owned by `scripts/doc_tools/data_corpus.py`: per-source facts live
in the child, and confirmed query rules stay in `DATA_SAFETY.md`. Mutable state
(population status, access) stays in state plus a link in the registry, with the
detail in its operations owner.
