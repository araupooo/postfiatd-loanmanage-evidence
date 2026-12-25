# Postfiatd LoanManage evidence pack

LoanManage transactor rules at a pinned commit: transaction
format (type 82, delegatable, LoanID required, mayModifyVault)
and lending-protocol dependency gate, three mutually
exclusive manage flags (default, impair, unimpair) plus a
valid no-flag noop, preflight zero-ID and flag checks,
preclaim transition legality (defaulted immutable, no double
impair/unimpair, fully paid frozen, default only after due
date plus grace) and broker-owner-only submission, the
amount owed to the vault excluding management fee, impair
and unimpair paper-loss and due-date effects, default
first-loss cover computation with vault/broker accounting,
loan zeroing, cover send, and result codes.
Evidence: `evidence/2026-12-26-loanmanage/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
