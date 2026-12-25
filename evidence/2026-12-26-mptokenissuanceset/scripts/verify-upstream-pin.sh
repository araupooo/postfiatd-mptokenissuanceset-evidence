#!/usr/bin/env bash
# Anchors-only check: this script verifies that the pinned upstream commit
# exists and that the source anchors cited in REPORT.md are present at that
# commit. It does not build or execute upstream code and does not verify
# behaviour beyond the presence of those anchors.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/repo"
git -C "$WORK/repo" remote add origin https://github.com/postfiatorg/postfiatd.git
git -C "$WORK/repo" fetch -q --depth 1 origin "$PIN"
git -C "$WORK/repo" checkout -q FETCH_HEAD

HEAD="$(git -C "$WORK/repo" rev-parse HEAD)"
if [ "$HEAD" != "$PIN" ]; then
  echo "PIN MISMATCH: HEAD=$HEAD expected=$PIN" >&2
  exit 1
fi
echo "PIN VERIFIED: $PIN"

cd "$WORK/repo"
grep -n "MPTokenIssuanceSet::checkExtraFeatures" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "MPTokenIssuanceSet::getFlagsMask" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "MPTokenIssuanceSet::preflight" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "MPTokenIssuanceSet::checkPermission" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "MPTokenIssuanceSet::preclaim" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "MPTokenIssuanceSet::doApply" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "temBAD_TRANSFER_FEE" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "tecNO_DELEGATE_PERMISSION" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "tecOBJECT_NOT_FOUND" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "tecNO_DST" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "tecINTERNAL" src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp
grep -n "ttMPTOKEN_ISSUANCE_SET, 56" include/xrpl/protocol/detail/transactions.macro
grep -n "tfMPTokenIssuanceSetMask" include/xrpl/protocol/TxFlags.h
grep -n "featureMPTokensV1" include/xrpl/protocol/detail/transactions.macro
grep -n "ltMPTOKEN_ISSUANCE, 0x007e" include/xrpl/protocol/detail/ledger_entries.macro

echo "UPSTREAM PIN CHECK PASS"
