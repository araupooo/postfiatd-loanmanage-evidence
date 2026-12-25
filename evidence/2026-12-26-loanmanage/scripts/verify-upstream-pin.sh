#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "LoanManage::checkExtraFeatures" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::getFlagsMask" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::preflight" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::preclaim" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::defaultLoan" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::impairLoan" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::unimpairLoan" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "LoanManage::doApply" src/xrpld/app/tx/detail/LoanManage.cpp
grep -n "TRANSACTION(ttLOAN_MANAGE, 82, LoanManage," include/xrpl/protocol/detail/transactions.macro
grep -n "tfLoanManageMask = ~(tfUniversal |" include/xrpl/protocol/TxFlags.h
grep -n "lsfLoanImpaired = 0x00020000" include/xrpl/protocol/LedgerFormats.h
grep -n "tecTOO_SOON = 152" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
