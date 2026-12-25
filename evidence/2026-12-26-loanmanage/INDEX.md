# Claim index — LoanManage

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanManage.cpp/.h are transactor-detail
files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttLOAN_MANAGE=82 delegatable, LoanID required (A1) | transactions.macro:1060-1068; tx_format_type82_delegatable_required_loan_id | format | verified |
| Lending dependencies off (A1) | LoanManage.cpp:10-14; feature_lending_deps_off_disabled | temDISABLED | verified |
| Flag mask: 3 manage flags, other bit invalid (A1) | LoanManage.cpp:16-20; TxFlags.h:308-312; flags_mask_three_manage_flags | temINVALID_FLAG | verified |
| Zero LoanID (A2) | LoanManage.cpp:25-26; preflight_zero_loan_id_invalid | temINVALID | verified |
| Zero ID before flag check (A2) | LoanManage.cpp:25-39; preflight_zero_id_before_flag_check | temINVALID | verified |
| Two flags, each pair (A2) | LoanManage.cpp:28-39; preflight_two_flags_each_pair_invalid | temINVALID_FLAG | verified |
| Three flags (A2) | LoanManage.cpp:31-39; preflight_three_flags_invalid | temINVALID_FLAG | verified |
| Single flag each (A2) | LoanManage.cpp:31-41; preflight_single_flag_each_ok | tesSUCCESS | verified |
| No flag noop (A2) | LoanManage.cpp:29-41; preflight_no_flag_noop_ok | tesSUCCESS | verified |
| Universal flag ignored in popcount (A2) | LoanManage.cpp:31-32; TxFlags.h:60-63; preflight_universal_flag_ignored_in_popcount | tesSUCCESS | verified |
| Universal flags only (A2) | LoanManage.cpp:29-41; preflight_universal_flags_only_ok | tesSUCCESS | verified |
| Unknown single bit: preflight passes, mask rejects (A2) | LoanManage.cpp:16-20,31-32; preflight_unknown_single_bit_mask_rejects | temINVALID_FLAG | verified |
| Missing loan (A3) | LoanManage.cpp:52-57; TER.h:306; preclaim_missing_loan_no_entry | tecNO_ENTRY | verified |
| Defaulted loan immutable (A3) | LoanManage.cpp:64-69; TER.h:305; preclaim_defaulted_loan_immutable | tecNO_PERMISSION | verified |
| Impaired cannot impair twice (A3) | LoanManage.cpp:70-75; preclaim_impaired_cannot_impair_twice | tecNO_PERMISSION | verified |
| Unimpaired cannot unimpair (A3) | LoanManage.cpp:76-83; preclaim_unimpaired_cannot_unimpair | tecNO_PERMISSION | verified |
| Impaired unimpair ok (A3) | LoanManage.cpp:76-83,115; preclaim_impaired_unimpair_ok | tesSUCCESS | verified |
| Unimpaired impair ok (A3) | LoanManage.cpp:70-75,115; preclaim_unimpaired_impair_ok | tesSUCCESS | verified |
| Unimpaired default after grace (A3) | LoanManage.cpp:90-98,115; preclaim_unimpaired_default_after_grace_ok | tesSUCCESS | verified |
| Impaired default after grace (A3) | LoanManage.cpp:64-75,90-98; preclaim_impaired_default_after_grace_ok | tesSUCCESS | verified |
| Noop unimpaired/impaired (A3) | LoanManage.cpp:64-89,115; preclaim_noop_unimpaired_or_impaired_ok | tesSUCCESS | verified |
| Fully paid (A3) | LoanManage.cpp:84-89; preclaim_fully_paid_no_permission | tecNO_PERMISSION | verified |
| One payment remaining boundary (A3) | LoanManage.cpp:84-89,115; preclaim_one_payment_remaining_boundary_ok | tesSUCCESS | verified |
| Default before grace expiry (A3) | LoanManage.cpp:90-98; TER.h:318; preclaim_default_before_grace_too_soon | tecTOO_SOON | verified |
| Default at grace expiry (A3) | LoanManage.cpp:90-98,115; preclaim_default_at_grace_expiry_ok | tesSUCCESS | verified |
| Non-default flags not too-soon gated (A3) | LoanManage.cpp:90-98; preclaim_non_default_flags_not_too_soon_gated | tesSUCCESS | verified |
| Missing broker (A3) | LoanManage.cpp:100-106; TER.h:310; preclaim_missing_broker_internal | tecINTERNAL | verified |
| Not broker owner (A3) | LoanManage.cpp:107-113; preclaim_not_broker_owner_no_permission | tecNO_PERMISSION | verified |
| Broker owner (A3) | LoanManage.cpp:107-115; preclaim_broker_owner_ok | tesSUCCESS | verified |
| Order defaulted before paid-off/owner (A3) | LoanManage.cpp:64-89,107-113; preclaim_order_default_before_paid_off_and_owner | tecNO_PERMISSION | verified |
| Order double-impair before paid-off (A3) | LoanManage.cpp:70-89; preclaim_order_double_impair_before_paid_off | tecNO_PERMISSION | verified |
| Order paid-off before too-soon (A3) | LoanManage.cpp:84-98; preclaim_order_paid_off_before_too_soon | tecNO_PERMISSION | verified |
| Order too-soon before broker/owner (A3) | LoanManage.cpp:90-113; preclaim_order_too_soon_before_broker_and_owner | tecTOO_SOON | verified |
| Order missing broker before owner (A3) | LoanManage.cpp:100-113; preclaim_order_missing_broker_before_owner | tecINTERNAL | verified |
| Owed = total minus mgmt fee (A4) | LoanManage.cpp:118-134; owed_to_vault_total_minus_mgmt_fee | 900/1000/0 | verified |
| Covered = min cover x liquidation (A6) | LoanManage.cpp:152-176; default_covered_min_cover_times_liquidation | 100 | verified |
| Covered capped by default amount (A6) | LoanManage.cpp:169-172; default_covered_capped_by_default_amount | 50 | verified |
| Covered capped by cover available (A6) | LoanManage.cpp:173-175; default_covered_capped_by_cover_available | 40 | verified |
| Vault/broker/loan accounting (A6) | LoanManage.cpp:178,201-206,260-290; default_vault_broker_loan_accounting | total/avail/debt/cover/zeroed | verified |
| Vault total below default, equal boundary (A6) | LoanManage.cpp:187-203; default_vault_total_below_default_bad_ledger | tefBAD_LEDGER | verified |
| Avail above total, dust adjustment (A6) | LoanManage.cpp:207-237; default_avail_above_total_internal_and_dust | tecINTERNAL | verified |
| Impaired default clears unrealized loss (A6) | LoanManage.cpp:239-256; default_impaired_clears_unrealized_loss | loss 0/tefBAD_LEDGER | verified |
| Cover send failure passthrough (A6) | LoanManage.cpp:292-300; default_send_failure_passthrough | passthrough | verified |
| Impair loss/flag, due moved to now (A5) | LoanManage.cpp:311-342; impair_adds_loss_sets_flag_due_moved_to_now | loss/flag/due | verified |
| Impair due already expired unchanged (A5) | LoanManage.cpp:335-342; impair_due_already_expired_unchanged | due kept | verified |
| Impair loss limit and boundary (A5) | LoanManage.cpp:319-330; TER.h:361; impair_loss_limit_exceeded_and_boundary | tecLIMIT_EXCEEDED | verified |
| Unimpair reverses loss, normal due (A5) | LoanManage.cpp:361-388; unimpair_reverses_loss_restores_normal_due | loss/flag/due | verified |
| Unimpair after interval, max(prev,start) (A5) | LoanManage.cpp:379-394; unimpair_after_interval_due_now_plus_interval | due+interval | verified |
| Unimpair loss below reversal, boundary (A5) | LoanManage.cpp:362-373; unimpair_loss_below_reversal_bad_ledger_and_boundary | tefBAD_LEDGER | verified |
| Apply dispatch, noop associate, missing objects (A6) | LoanManage.cpp:406-435; apply_dispatch_and_noop_associate | dispatch/tesSUCCESS/tefBAD_LEDGER | verified |
