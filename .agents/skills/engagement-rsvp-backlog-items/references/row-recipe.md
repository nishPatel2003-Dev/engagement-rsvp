# Backlog row recipe

> **Owns:** the row format for new or extended backlog items.
> **Read when:** drafting the row (step 5 onward).

`| ID | Item | Type | Status | Pulled into | Related | Priority | Size | Timing | Source / owner / tracking |`

- **Item:** `US-xx: ` prefix for stories under E-02 onward; then the outcome
  sentence, concrete anchors, and the done criterion or decision to make.
- **Related:** IDs only, comma-separated.
- **Source:** `User request (backlog addition) YYYY-MM-DD`, plus owner if named.
  On merge, append that provenance to the existing Source with `; `, or add
  only the date if an undated equivalent is already there.
- Request provenance is the only date in a cell. Change markers ("scope
  added …", "updated …") and merge rationale go to step 8.
