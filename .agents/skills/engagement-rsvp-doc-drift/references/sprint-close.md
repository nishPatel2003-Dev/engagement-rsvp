# Sprint-close documentation pass

> **Owns:** the doc-drift sprint-close mode procedure: promoting live rules, moving the closed sprint and delivered specs and plans into the archive, and validating the result.
> **Read when:** closing a sprint, updating the closure delegation, or auditing that the archive reflects the closed sprint.

## Sprint-close mode

Sprint-close mode is the one run allowed to apply the archive move without a
separate approval per file. It moves only the closing sprint's directory and
the specs and plans whose work is delivered; everything else follows the ad hoc
rules. The sprint-specific close steps (brief Closed, log frozen, unfinished
pulls back to Open, renamed evidence log moved into `archive/sprints/sprintNN/`,
and the supporting-file sweep: ledger dirs, lanes/worktrees, debug scratch)
stay in the workflow templates closure section; this mode owns only the
documentation move.

1. **Promote live rules first.** Read the closing sprint's docs and the
   delivered specs and plans; move any still-live rule into its current owner
   (architecture, operations, process) and point inbound links at the new
   owner. A link from current guidance is not a reason for a rule to stay in
   the in-flight specs folder. A delivered set — a plan with no open boxes —
   also leaves it in this pass: promote its rules, then tick its remaining
   boxes with the delivering commit range as evidence, or record a user ruling
   for the gap, before the archive step. The pass ends with the in-flight
   folder holding only in-flight sets: plans with open boxes under a Pulled
   B-ID.
2. **Regenerate generated sections.** Run each generator the project owns; a
   second run must report unchanged. Commit or revert generated changes so the
   tree is clean.
3. **Preview the move.** Add or refresh the map rows, then dry-run
   `python3 scripts/move_paths.py --map archive/path_map.tsv` and confirm
   every source resolves.
4. **Apply the move.** Re-run the tool with `--apply --write-index`: it `git
   mv`s the closed sprint directory and the delivered specs and plans into
   `archive/` and regenerates `archive/README.md`. Only link targets change in
   the moved files.
5. **Check the archive.** Every archived file appears in the index; every link
   inside `archive/` resolves (a `removed` map row documents a deleted
   target); a word diff against the pre-move blob shows link targets only.
6. **Validate current state.** `python3 scripts/doc_check.py`
   reports 0 FAIL and no new WARN introduced by this run; `sprint_refs` and
   `history_markers` report nothing new outside their allowlists.
7. **Report.** List the checks run, the allowlist entry counts per file with
   added and removed entries and their reasons, any owned value or status topic
   found unregistered, and anything still unverified. Skips are not passes.

Outside sprint-close mode, moves and deletions need explicit user approval.
Day close runs `python3 scripts/doc_check.py` only.
