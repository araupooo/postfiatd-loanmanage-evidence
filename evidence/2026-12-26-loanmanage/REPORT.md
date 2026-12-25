# Postfiatd LoanManage evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] Worked accounting numbers use
synthetic inputs, labelled where they appear.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanManage.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttLOAN_MANAGE` is transaction type 82, delegatable,
gated on `featureLendingProtocol`, with privilege
`mayModifyVault` and one required field, `sfLoanID`
(`include/xrpl/protocol/detail/transactions.macro:1060-1068`).
The macro comment states every option modifies the vault
but the transaction can succeed without options, essentially
a noop (`transactions.macro:1063-1066`). The class derives
from `Transactor`, uses a `Normal` consequences factory,
and declares `checkExtraFeatures`, `getFlagsMask`,
`preflight`, `preclaim`, the static helpers `defaultLoan`,
`impairLoan`, and `unimpairLoan` (the last `[[nodiscard]]`),
and `doApply` (`LoanManage.h:8-62`). There is no
`calculateBaseFee` override, so no LoanManage-specific fee
scaling exists in this transactor.
[FAKTA] `checkExtraFeatures` delegates to
`checkLendingProtocolDependencies` (`LoanManage.cpp:10-14`),
so lending-protocol dependency amendments gate the
transaction in addition to the macro feature.
[FAKTA] The specific flags are `tfLoanDefault` 0x00010000,
`tfLoanImpair` 0x00020000, and `tfLoanUnimpair` 0x00040000;
`tfLoanManageMask` excludes exactly those plus the universal
flags (`include/xrpl/protocol/TxFlags.h:308-312`), and
`getFlagsMask` returns that mask (`LoanManage.cpp:16-20`).
Any other specific flag bit is therefore invalid. The loan
object is `ltLOAN` 0x0089
(`include/xrpl/protocol/detail/ledger_entries.macro:559`),
with ledger flags `lsfLoanDefault` 0x00010000 and
`lsfLoanImpaired` 0x00020000
(`include/xrpl/protocol/LedgerFormats.h:209-212`).

## A2. Preflight

[FAKTA] Preflight runs in source order: a zero `sfLoanID`
returns `temINVALID` (`LoanManage.cpp:25-26`); then the
three manage flags are mutually exclusive — with universal
flags masked out (`tfUniversalMask`, `TxFlags.h:60-63`), a
remaining flag word that is not a power of two returns
`temINVALID_FLAG` (`LoanManage.cpp:28-39`). Otherwise
preflight returns `tesSUCCESS` (`LoanManage.cpp:41`).
[ANALISIS] No flag is the noop; exactly one flag selects
default, impair, or unimpair in apply (A6). [FAKTA] Because
the check is a bare power-of-two test, a single unknown
specific bit passes preflight itself; it is the flags mask
(A1) that rejects it. Preflight does not check that the
loan exists or that the transition is legal; those are
preclaim concerns.

## A3. Preclaim: transition legality and broker ownership

[FAKTA] The source comment states the transition rules:
a defaulted loan cannot be changed; a loan can get worse
(unimpaired to impaired to default, or unimpaired straight
to default); it can get better (impaired to unimpaired);
and it cannot be put in a state it is already in
(`LoanManage.cpp:58-63`).
[FAKTA] Preclaim checks, in source order: a missing loan
returns `tecNO_ENTRY` (140) (`LoanManage.cpp:52-57`;
`include/xrpl/protocol/TER.h:306`); an already-defaulted
loan returns `tecNO_PERMISSION` (139) for any flag or none
(`LoanManage.cpp:64-69`; `TER.h:305`); impairing an
already-impaired loan returns `tecNO_PERMISSION`
(`LoanManage.cpp:70-75`); unimpairing a loan that is
neither impaired nor defaulted returns `tecNO_PERMISSION`
(`LoanManage.cpp:76-83`); a fully paid loan
(`sfPaymentRemaining` zero) returns `tecNO_PERMISSION`
(`LoanManage.cpp:84-89`); defaulting before the next
payment due date plus grace period has expired returns
`tecTOO_SOON` (152) (`LoanManage.cpp:90-98`; `TER.h:318`).
[FAKTA] Then the loan's broker is read: a missing broker —
commented impossible — returns `tecINTERNAL` (144)
(`LoanManage.cpp:100-106`; `TER.h:310`), and a sender who
is not the broker owner returns `tecNO_PERMISSION`, since
only the loan broker may submit LoanManage
(`LoanManage.cpp:107-113`). Success returns `tesSUCCESS`
(`LoanManage.cpp:115`).
[ANALISIS] Negative space: impair, unimpair, and the noop
have no timing gate — only default waits for due date plus
grace; the borrower has no say in any transition; and a
noop still requires the broker owner as sender and a loan
that is neither defaulted nor fully paid.

## A4. Amount owed to the vault

[FAKTA] All three helpers price the loan through
`owedToVault`: total value outstanding minus management
fee outstanding, i.e. principal plus interest outstanding
with the management fee excluded
(`LoanManage.cpp:118-134`). [ANALISIS] The broker's
management fee is therefore never part of the unrealized
loss, its reversal, or the default amount.

## A5. Apply helpers: impair and unimpair

[FAKTA] `impairLoan` adds the amount owed to the vault's
unrealized loss (the "paper loss"), adjusted imprecisely
at vault scale (`LoanManage.cpp:311-321`); if the new loss
exceeds vault assets total minus assets available it
returns `tecLIMIT_EXCEEDED` (195)
(`LoanManage.cpp:322-330`; `TER.h:361`). It then sets
`lsfLoanImpaired` and, if the next payment due date has
not yet expired, moves it to the parent close time — an
early impairment makes the payment due now; an already
late loan keeps its due date (`LoanManage.cpp:333-342`).
Success returns `tesSUCCESS` (`LoanManage.cpp:344`).
[FAKTA] `unimpairLoan` reverses the paper loss: an
unrealized loss below the amount owed returns
`tefBAD_LEDGER` as a coverage-excluded guard
(`LoanManage.cpp:361-370`); otherwise the loss is reduced
by the amount owed at vault scale
(`LoanManage.cpp:371-375`), `lsfLoanImpaired` is cleared,
and the next due date is restored to the later of previous
due date and start date plus one payment interval if that
date has not expired, else set to parent close time plus
one interval (`LoanManage.cpp:377-395`). Success returns
`tesSUCCESS` (`LoanManage.cpp:397`).
[ANALISIS] Impair/unimpair move no funds; they only
reclassify vault value and reschedule the next payment.
The due-date rules are asymmetric: impair pulls the due
date to now, unimpair pushes it a full interval out from
the original schedule or from now, whichever applies.

## A6. Apply: dispatch and default

[FAKTA] `doApply` re-peeks loan, broker, and vault; any
missing returns `tefBAD_LEDGER` as a coverage-excluded
impossibility (`LoanManage.cpp:406-419`). It dispatches
on the single flag to `defaultLoan`, `impairLoan`, or
`unimpairLoan` and returns that result
(`LoanManage.cpp:421-428`). With no flag it associates the
vault asset with loan, broker, and vault objects and
returns `tesSUCCESS` — the noop path is the only one that
reaches `associateAsset` (`LoanManage.cpp:429-435`).
[FAKTA] `defaultLoan` computes first-loss cover: minimum
cover is broker debt total times cover-rate minimum,
rounded up; the covered amount is that minimum times
cover-rate liquidation, rounded up to the loan scale,
capped by the default amount (A4) and by cover available
(`LoanManage.cpp:147-176`). The uncovered remainder is
the vault default amount (`LoanManage.cpp:178`).
[FAKTA] Vault accounting: vault total below the vault
default amount returns `tefBAD_LEDGER` coverage-excluded
(`LoanManage.cpp:187-199`); total is reduced by the vault
default amount rounded down to vault scale and available
increased by the covered amount
(`LoanManage.cpp:201-206`); a non-integral asset whose
available exceeds total by dust (exponent gap above 13)
has total raised to match (`LoanManage.cpp:207-227`), and
available still above total returns `tecINTERNAL`
coverage-excluded (`LoanManage.cpp:228-237`). If the loan
was impaired, the realized loss is removed from unrealized
loss, with a shortfall returning `tefBAD_LEDGER`
coverage-excluded (`LoanManage.cpp:239-256`).
[FAKTA] Broker accounting: debt total is reduced by the
full default amount and cover available by the covered
amount, the latter guarded by a coverage-excluded
`tefBAD_LEDGER` (`LoanManage.cpp:260-278`). [ANALISIS]
That guard cannot trigger as written, because covered was
already capped by cover available (A6 above).
[FAKTA] The loan is flagged `lsfLoanDefault` and its total
value, payments remaining, principal, management fee, and
next due date are zeroed (`LoanManage.cpp:280-290`).
Finally the covered amount is sent from the broker
pseudo-account to the vault pseudo-account with the
transfer fee waived, and that send's result is returned
unchanged (`LoanManage.cpp:292-300`).
[ESTIMASI] Synthetic example: total outstanding 1000,
management fee 100, so 900 owed; debt 2000 at 10% minimum
cover and 50% liquidation gives covered 100 and a vault
default amount of 800; vault total 5000 to 4200, available
1000 to 1100, broker debt 2000 to 1100, cover available
500 to 400.

## A7. Result codes and negative cases

[FAKTA] Malformed: `temINVALID` (zero LoanID) and
`temINVALID_FLAG` (multiple manage flags, or an unknown
specific flag via the mask) (A1, A2). Claimable:
`tecNO_ENTRY`, `tecNO_PERMISSION` (defaulted, double
impair, double unimpair, fully paid, non-owner sender),
`tecTOO_SOON`, `tecINTERNAL` (missing broker) (A3).
Apply: `tefBAD_LEDGER` impossibilities, `tecLIMIT_EXCEEDED`
(impair loss too large), `tecINTERNAL` (vault available
above total), and the cover send passthrough (A5, A6).
[ANALISIS] Negative space: LoanManage never moves borrower
funds, never collects the management fee, never deletes
the loan object (default zeroes it in place), and offers
no transition out of default.

## A8. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a ledger,
  or prove `hasExpired`, `adjustImpreciseNumber`,
  `roundToAsset`, `tenthBipsOfValue`, `associateAsset`, or
  `accountSend` internals. Expiry is modelled as a boolean
  and scale rounding as exact, except where a case states
  a dust or boundary condition.
- Accounting examples are synthetic inputs exercising the
  cited formulas, not observed values.
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
