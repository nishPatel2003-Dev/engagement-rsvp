# Supabase

Local Supabase stack for the guest data schema. It needs Docker Desktop.

Run the database tests with `scripts/gate --only db-test`; it starts the stack, resets, tests and stops. They are not in the fast/CI gate.

See [environments](../docs/operations/environments.md) and [README Verification](../README.md#verification).
