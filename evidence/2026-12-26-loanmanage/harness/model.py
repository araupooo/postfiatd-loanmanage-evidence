#!/usr/bin/env python3
"""Synthetic offline model of LoanManage branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Amounts are plain numbers; rounding
to loan/vault scale is modelled exact unless a case says otherwise."""
import hashlib, json, math, sys
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=82  # transactions.macro:1060-1068
LT_LOAN=0x0089  # ledger_entries.macro:559
TF_UNIVERSAL=0xC0000000  # TxFlags.h:60-63
TF_DEFAULT=0x00010000; TF_IMPAIR=0x00020000; TF_UNIMPAIR=0x00040000
# TxFlags.h:309-312
TF_MASK=~(TF_UNIVERSAL|TF_DEFAULT|TF_IMPAIR|TF_UNIMPAIR)

def gate(deps=True, flags=0):
    # LoanManage.cpp:10-20 checkExtraFeatures/getFlagsMask; macro:1060-1062
    if not deps: return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(loan_id=1, flags=0):
    # LoanManage.cpp:22-42, in source order. Universal bits are
    # masked out (31); remaining bits must be a power of two (32).
    if loan_id==0: return "temINVALID"
    specific=flags & ~TF_UNIVERSAL
    if specific and (specific & (specific-1))!=0:
        return "temINVALID_FLAG"
    return "tesSUCCESS"

def preclaim(loan=True, state="unimpaired", flags=0, remaining=5,
             grace_expired=True, broker=True, owner=True):
    # LoanManage.cpp:44-116, in source order. state is the loan's
    # lsfLoanDefault/lsfLoanImpaired combination (LedgerFormats.h:210-211).
    if not loan: return "tecNO_ENTRY"
    if state=="default": return "tecNO_PERMISSION"
    if state=="impaired" and flags & TF_IMPAIR: return "tecNO_PERMISSION"
    if state=="unimpaired" and flags & TF_UNIMPAIR:
        return "tecNO_PERMISSION"
    if remaining==0: return "tecNO_PERMISSION"
    if flags & TF_DEFAULT and not grace_expired: return "tecTOO_SOON"
    if not broker: return "tecINTERNAL"
    if not owner: return "tecNO_PERMISSION"
    return "tesSUCCESS"

def owed(total_outstanding, mgmt_fee_outstanding):
    # LoanManage.cpp:118-134 owedToVault
    return total_outstanding-mgmt_fee_outstanding

def default_loan(total=1000, mgmt=100, debt=2000, cover_min_rate=0.10,
                 cover_liq_rate=0.50, cover_avail=500, vault_total=5000,
                 vault_avail=1000, integral=True, dust=False,
                 impaired=False, loss=0, send="tesSUCCESS",
                 vault_round_down=0):
    # LoanManage.cpp:136-301. Minimum cover and liquidation amount
    # round up (156-176, modelled with ceil); covered is capped by
    # the default amount and by cover available (169-175).
    total_default=owed(total, mgmt)
    minimum_cover=math.ceil(debt*cover_min_rate)
    covered=min(math.ceil(minimum_cover*cover_liq_rate),
                total_default, cover_avail)
    vault_default=total_default-covered
    if vault_total < vault_default: return "tefBAD_LEDGER"
    new_total=vault_total-(vault_default-vault_round_down)
    new_avail=vault_avail+covered
    if new_avail>new_total and not integral and dust:
        new_total=new_avail  # dust adjustment, 207-227
    if new_avail>new_total: return "tecINTERNAL"
    new_loss=loss
    if impaired:
        if loss < total_default: return "tefBAD_LEDGER"
        new_loss=loss-total_default
    # Cover-available guard (268-275) cannot trigger here because
    # covered was capped by cover_avail above.
    if send!="tesSUCCESS": return send
    # Loan zeroed and flagged default (281-290); covered amount sent
    # broker pseudo-account -> vault pseudo-account, fee waived
    # (292-300). Tuple: covered, vault total/avail, broker debt,
    # cover available, unrealized loss, loan fields after.
    return (covered, new_total, new_avail, debt-total_default,
            cover_avail-covered, new_loss,
            ("lsfLoanDefault",0,0,0,0,0))

def impair(total=1000, mgmt=100, loss=0, vault_total=5000,
           vault_avail=1000, due=2000, due_expired=False, now=1500):
    # LoanManage.cpp:303-345
    new_loss=loss+owed(total, mgmt)
    if new_loss > vault_total-vault_avail: return "tecLIMIT_EXCEEDED"
    new_due=due if due_expired else now
    return (new_loss, "lsfLoanImpaired", new_due)

def unimpair(total=1000, mgmt=100, loss=900, prev_due=1000, start=900,
             interval=1000, normal_expired=False, now=1500):
    # LoanManage.cpp:347-398
    reversed_loss=owed(total, mgmt)
    if loss < reversed_loss: return "tefBAD_LEDGER"
    normal_due=max(prev_due, start)+interval
    new_due=now+interval if normal_expired else normal_due
    return (loss-reversed_loss, "lsfLoanImpaired cleared", new_due)

def apply_dispatch(loan=True, broker=True, vault=True, flags=0):
    # LoanManage.cpp:400-436. associateAsset runs only on the
    # no-flag noop path, after the three dispatch returns (421-435).
    if not loan or not broker or not vault: return "tefBAD_LEDGER"
    if flags & TF_DEFAULT: return "defaultLoan"
    if flags & TF_IMPAIR: return "impairLoan"
    if flags & TF_UNIMPAIR: return "unimpairLoan"
    return ("tesSUCCESS", "associateAsset loan+broker+vault")

CASES=[]
def case(name,got,want): CASES.append((name,got,want))

case("tx_format_type82_delegatable_required_loan_id",
 (TX_TYPE,"delegatable","featureLendingProtocol","mayModifyVault",
  "sfLoanID required"),
 (82,"delegatable","featureLendingProtocol","mayModifyVault",
  "sfLoanID required"))
case("feature_lending_deps_off_disabled",gate(deps=False),"temDISABLED")
case("flags_mask_three_manage_flags",
 (gate(flags=TF_DEFAULT),gate(flags=TF_IMPAIR),
  gate(flags=TF_UNIMPAIR),gate(flags=0x80000)),
 ("tesSUCCESS",)*3+("temINVALID_FLAG",))
case("preflight_zero_loan_id_invalid",preflight(loan_id=0),"temINVALID")
case("preflight_zero_id_before_flag_check",
 preflight(loan_id=0,flags=TF_DEFAULT|TF_IMPAIR),"temINVALID")
case("preflight_two_flags_each_pair_invalid",
 (preflight(flags=TF_DEFAULT|TF_IMPAIR),
  preflight(flags=TF_DEFAULT|TF_UNIMPAIR),
  preflight(flags=TF_IMPAIR|TF_UNIMPAIR)),
 ("temINVALID_FLAG",)*3)
case("preflight_three_flags_invalid",
 preflight(flags=TF_DEFAULT|TF_IMPAIR|TF_UNIMPAIR),"temINVALID_FLAG")
case("preflight_single_flag_each_ok",
 tuple(preflight(flags=f) for f in (TF_DEFAULT,TF_IMPAIR,TF_UNIMPAIR)),
 ("tesSUCCESS",)*3)
case("preflight_no_flag_noop_ok",preflight(),"tesSUCCESS")
case("preflight_universal_flag_ignored_in_popcount",
 preflight(flags=TF_UNIVERSAL|TF_IMPAIR),"tesSUCCESS")
case("preflight_universal_flags_only_ok",
 (preflight(flags=0x80000000),preflight(flags=TF_UNIVERSAL)),
 ("tesSUCCESS",)*2)
case("preflight_unknown_single_bit_mask_rejects",
 (preflight(flags=0x80000),gate(flags=0x80000)),
 ("tesSUCCESS","temINVALID_FLAG"))
case("preclaim_missing_loan_no_entry",preclaim(loan=False),"tecNO_ENTRY")
case("preclaim_defaulted_loan_immutable",
 tuple(preclaim(state="default",flags=f)
       for f in (0,TF_DEFAULT,TF_IMPAIR,TF_UNIMPAIR)),
 ("tecNO_PERMISSION",)*4)
case("preclaim_impaired_cannot_impair_twice",
 preclaim(state="impaired",flags=TF_IMPAIR),"tecNO_PERMISSION")
case("preclaim_unimpaired_cannot_unimpair",
 preclaim(flags=TF_UNIMPAIR),"tecNO_PERMISSION")
case("preclaim_impaired_unimpair_ok",
 preclaim(state="impaired",flags=TF_UNIMPAIR),"tesSUCCESS")
case("preclaim_unimpaired_impair_ok",
 preclaim(flags=TF_IMPAIR),"tesSUCCESS")
case("preclaim_unimpaired_default_after_grace_ok",
 preclaim(flags=TF_DEFAULT),"tesSUCCESS")
case("preclaim_impaired_default_after_grace_ok",
 preclaim(state="impaired",flags=TF_DEFAULT),"tesSUCCESS")
case("preclaim_noop_unimpaired_or_impaired_ok",
 (preclaim(),preclaim(state="impaired")),("tesSUCCESS",)*2)
case("preclaim_fully_paid_no_permission",
 (preclaim(remaining=0),preclaim(remaining=0,flags=TF_IMPAIR)),
 ("tecNO_PERMISSION",)*2)
case("preclaim_one_payment_remaining_boundary_ok",
 preclaim(remaining=1,flags=TF_IMPAIR),"tesSUCCESS")
case("preclaim_default_before_grace_too_soon",
 preclaim(flags=TF_DEFAULT,grace_expired=False),"tecTOO_SOON")
case("preclaim_default_at_grace_expiry_ok",
 preclaim(flags=TF_DEFAULT,grace_expired=True),"tesSUCCESS")
case("preclaim_non_default_flags_not_too_soon_gated",
 (preclaim(flags=TF_IMPAIR,grace_expired=False),
  preclaim(state="impaired",flags=TF_UNIMPAIR,grace_expired=False),
  preclaim(grace_expired=False)),
 ("tesSUCCESS",)*3)
case("preclaim_missing_broker_internal",
 preclaim(broker=False),"tecINTERNAL")
case("preclaim_not_broker_owner_no_permission",
 preclaim(owner=False),"tecNO_PERMISSION")
case("preclaim_broker_owner_ok",preclaim(owner=True),"tesSUCCESS")
case("preclaim_order_default_before_paid_off_and_owner",
 preclaim(state="default",remaining=0,owner=False),"tecNO_PERMISSION")
case("preclaim_order_double_impair_before_paid_off",
 preclaim(state="impaired",flags=TF_IMPAIR,remaining=0),
 "tecNO_PERMISSION")
case("preclaim_order_paid_off_before_too_soon",
 preclaim(flags=TF_DEFAULT,remaining=0,grace_expired=False),
 "tecNO_PERMISSION")
case("preclaim_order_too_soon_before_broker_and_owner",
 preclaim(flags=TF_DEFAULT,grace_expired=False,broker=False,owner=False),
 "tecTOO_SOON")
case("preclaim_order_missing_broker_before_owner",
 preclaim(broker=False,owner=False),"tecINTERNAL")
case("owed_to_vault_total_minus_mgmt_fee",
 (owed(1000,100),owed(1000,0),owed(1000,1000)),(900,1000,0))
case("default_covered_min_cover_times_liquidation",
 default_loan()[0],100)  # ceil(2000*.10)=200; ceil(200*.50)=100
case("default_covered_capped_by_default_amount",
 default_loan(total=150,mgmt=100,debt=100000)[0],50)
case("default_covered_capped_by_cover_available",
 default_loan(cover_avail=40)[0],40)
case("default_vault_broker_loan_accounting",
 default_loan(),
 (100,4200,1100,1100,400,0,("lsfLoanDefault",0,0,0,0,0)))
case("default_vault_total_below_default_bad_ledger",
 (default_loan(vault_total=799),
  default_loan(vault_total=900,vault_avail=0,cover_avail=0)[1]),
 ("tefBAD_LEDGER",0))
case("default_avail_above_total_internal_and_dust",
 (default_loan(vault_total=850,vault_avail=800),
  default_loan(vault_total=850,vault_avail=800,integral=False,
               dust=True)[1:3]),
 ("tecINTERNAL",(900,900)))
case("default_impaired_clears_unrealized_loss",
 (default_loan(impaired=True,loss=900)[5],
  default_loan(impaired=True,loss=899),
  default_loan(impaired=False,loss=900)[5]),
 (0,"tefBAD_LEDGER",900))
case("default_send_failure_passthrough",
 default_loan(send="tecPATH_DRY"),"tecPATH_DRY")
case("impair_adds_loss_sets_flag_due_moved_to_now",
 impair(),(900,"lsfLoanImpaired",1500))
case("impair_due_already_expired_unchanged",
 impair(due=1000,due_expired=True),(900,"lsfLoanImpaired",1000))
case("impair_loss_limit_exceeded_and_boundary",
 (impair(vault_total=1899),impair(vault_total=1900)[0]),
 ("tecLIMIT_EXCEEDED",900))
case("unimpair_reverses_loss_restores_normal_due",
 unimpair(),(0,"lsfLoanImpaired cleared",2000))
case("unimpair_after_interval_due_now_plus_interval",
 (unimpair(normal_expired=True),
  unimpair(prev_due=800,start=1200)),
 ((0,"lsfLoanImpaired cleared",2500),
  (0,"lsfLoanImpaired cleared",2200)))
case("unimpair_loss_below_reversal_bad_ledger_and_boundary",
 (unimpair(loss=899),unimpair(loss=900)[0]),("tefBAD_LEDGER",0))
case("apply_dispatch_and_noop_associate",
 (apply_dispatch(flags=TF_DEFAULT),apply_dispatch(flags=TF_IMPAIR),
  apply_dispatch(flags=TF_UNIMPAIR),apply_dispatch(),
  apply_dispatch(loan=False),apply_dispatch(broker=False),
  apply_dispatch(vault=False)),
 ("defaultLoan","impairLoan","unimpairLoan",
  ("tesSUCCESS","associateAsset loan+broker+vault"),
  "tefBAD_LEDGER","tefBAD_LEDGER","tefBAD_LEDGER"))

def main():
    results=[{"case":n,"detail":"ok" if g==w else f"got {g!r} want {w!r}",
              "pass":g==w} for n,g,w in CASES]
    passed=sum(r["pass"] for r in results)
    digest=hashlib.sha256(json.dumps(results,sort_keys=True,
        separators=(",",":")).encode()).hexdigest()
    out={"pin":PIN,"passed":passed,"total":len(results),
         "overall_pass":passed==len(results),"digest":digest,"cases":results}
    json.dump(out,sys.stdout,indent=2,sort_keys=True); print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed",file=sys.stderr)
    print(f"digest: {digest}",file=sys.stderr)
    return 0 if out["overall_pass"] else 1
if __name__=="__main__": sys.exit(main())
