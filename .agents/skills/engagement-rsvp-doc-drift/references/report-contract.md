# Doc-drift report contract

> **Owns:** what every doc-drift run reports and the self-update rule.
> **Read when:** writing the final report of a run.

Every run reports: the surface table; repairs made; checks run and their
result; **allowlist entry counts per allowlist file** (added and removed
entries with reasons); **owned values or status topics found that are not yet
registered** in the checker; unresolved conflicts; deletion candidates
awaiting approval; and anything left unverified. Skips are never passes. An
audit-only run answers in chat and writes no file.

A repair that adds, renames or removes a unit, doc type, skill or script also
updates this skill's wording, its references and `scripts/doc_tools` coverage.
