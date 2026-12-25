# MPTokenIssuanceSet — source evidence report

Pinned upstream: `postfiatorg/postfiatd` at commit `0085a1ff885d6a446369cf73a4430f75af22be55`. Every line citation
below was taken from a local checkout of that commit with `grep -n` / direct reading; no other source was used for
line numbers.

Labels: [FAKTA] is a fact read directly from the pinned source, with its citation. [ANALISIS] is modelled inference
about how those facts compose. [ESTIMASI] is a numeric example computed from a stated rule, not a measured value. The
accompanying harness (`harness/model.py`) is synthetic: it does not execute postfiatd, builds and links no upstream
code, and observes no ledger. It mirrors branch order only.

## A1. Format, feature gates, and flags

- [FAKTA] The transaction type is `ttMPTOKEN_ISSUANCE_SET`, numeric type 56, handled by class
  `MPTokenIssuanceSet` (`include/xrpl/protocol/detail/transactions.macro:735`).
- [FAKTA] The macro entry marks the type `Delegation::delegatable`
  (`include/xrpl/protocol/detail/transactions.macro:736`), gates it on `featureMPTokensV1`
  (`include/xrpl/protocol/detail/transactions.macro:737`), and assigns `noPriv`
  (`include/xrpl/protocol/detail/transactions.macro:738`).
- [FAKTA] The format lists one required field, `{sfMPTokenIssuanceID, soeREQUIRED}`, and five optional fields:
  `sfHolder`, `sfDomainID`, `sfMPTokenMetadata`, `sfTransferFee`, and `sfMutableFlags`, each `soeOPTIONAL`
  (`include/xrpl/protocol/detail/transactions.macro:740-745`).
- [FAKTA] Field types: `sfMPTokenIssuanceID` is UINT192 code 1
  (`include/xrpl/protocol/detail/sfields.macro:181`), `sfHolder` is ACCOUNT code 11
  (`include/xrpl/protocol/detail/sfields.macro:334`), `sfDomainID` is UINT256 code 34
  (`include/xrpl/protocol/detail/sfields.macro:220`), `sfMPTokenMetadata` is VL code 30
  (`include/xrpl/protocol/detail/sfields.macro:319`), `sfTransferFee` is UINT16 code 4
  (`include/xrpl/protocol/detail/sfields.macro:53`), and `sfMutableFlags` is UINT32 code 53
  (`include/xrpl/protocol/detail/sfields.macro:120`).
- [FAKTA] Transaction construction applies the type template and may throw (`src/libxrpl/protocol/STTx.cpp:90-94`); a
  missing required field is therefore rejected before any result code exists.
- [ANALISIS] The harness labels that outcome `format_rejected`; it is a modelling label, not a TER from the source.
- [FAKTA] `featureMPTokensV1` is declared `Supported::yes` with `VoteBehavior::DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:64`). Generic preflight returns `temDISABLED` when the transaction's
  feature is not enabled (`src/xrpld/app/tx/detail/Transactor.h:416-420`).
- [FAKTA] This transactor overrides `checkExtraFeatures`: it returns true when `sfDomainID` is absent, and otherwise
  requires both `featurePermissionedDomains` and `featureSingleAssetVault` to be enabled
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:29-35`). A false return becomes `temDISABLED` in generic dispatch
  (`src/xrpld/app/tx/detail/Transactor.h:422-423`).
- [FAKTA] `featurePermissionedDomains` and `featureSingleAssetVault` are each `Supported::yes`, `DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:59`, `include/xrpl/protocol/detail/features.macro:52`), while
  `featureDynamicMPT`, used by the mutation paths below, is `Supported::no`, `DefaultNo`
  (`include/xrpl/protocol/detail/features.macro:39`).
- [ANALISIS] A domain-bearing transaction therefore needs three features at once (MPTokensV1 plus both extra
  features), and `featureDynamicMPT` alone never satisfies the domain gate.
- [FAKTA] Dispatch order is feature gate, extra-features check, `preflight1` (which includes the flag-mask check),
  then the transactor's `preflight`, then `preflight2`
  (`src/xrpld/app/tx/detail/Transactor.h:419-434`).
- [FAKTA] `getFlagsMask` returns `tfMPTokenIssuanceSetMask`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:37-41`). That mask is
  `~(tfUniversal | tfMPTLock | tfMPTUnlock)` (`include/xrpl/protocol/TxFlags.h:178`), with `tfMPTLock = 0x00000001`
  and `tfMPTUnlock = 0x00000002` (`include/xrpl/protocol/TxFlags.h:176-177`) and `tfUniversal` equal to
  `tfFullyCanonicalSig | tfInnerBatchTxn` (`include/xrpl/protocol/TxFlags.h:60-62`).
- [ESTIMASI] The only flag bits that can pass the mask are `0x00000001`, `0x00000002`, `0x80000000`, and
  `0x40000000`; `0x00000004` and `0xFFFFFFFF` intersect the mask.
- [FAKTA] Generic `preflight0` returns `temINVALID_FLAG` when `ctx.tx.getFlags() & flagMask` is nonzero
  (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`), and `preflight1` separately returns `temINVALID_FLAG` when
  `tfInnerBatchTxn` is set but `featureBatch` is not enabled
  (`src/xrpld/app/tx/detail/Transactor.cpp:234-235`).
- [FAKTA] The class uses the `Normal` consequences factory (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.h:30`) and
  declares `checkExtraFeatures`, `getFlagsMask`, `preflight`, `checkPermission`, `preclaim`, and `doApply`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.h:36-52`).
- [FAKTA] The issuance entry is `ltMPTOKEN_ISSUANCE`, code `0x007e`
  (`include/xrpl/protocol/detail/ledger_entries.macro:407`), with `sfTransferFee` and `sfMutableFlags` as
  `soeDEFAULT` and `sfMPTokenMetadata` and `sfDomainID` as `soeOPTIONAL`
  (`include/xrpl/protocol/detail/ledger_entries.macro:410-420`). The holder entry is `ltMPTOKEN`, code `0x007f`
  (`include/xrpl/protocol/detail/ledger_entries.macro:426`).

## A2. Preflight (own)

- [FAKTA] The transactor reads the three mutation fields first: `sfMutableFlags`, `sfMPTokenMetadata`, and
  `sfTransferFee`; presence of any one makes `isMutate` true
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:70-73`).
- [ANALISIS] Presence, not value, decides: a present zero transfer fee, empty metadata, or zero mutable-flags value
  still counts as a mutation for every check that uses `isMutate`.
- [FAKTA] Step 1: a mutation while `featureDynamicMPT` is disabled returns `temDISABLED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:75-76`). This precedes every other own-preflight check.
- [FAKTA] Step 2: `sfDomainID` and `sfHolder` both present returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:78-79`).
- [FAKTA] Step 3: `tfMPTLock` and `tfMPTUnlock` both set returns `temINVALID_FLAG`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:83-85`), even though each bit individually passes the flag mask.
- [FAKTA] Step 4: a holder equal to the transaction account returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:87-90`).
- [FAKTA] Step 5: when `featureSingleAssetVault` or `featureDynamicMPT` is enabled, a transaction with flags zero,
  no domain field, and no mutation returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:92-98`).
- [ANALISIS] The same no-op passes own preflight when neither feature is enabled, and a holder-only transaction with
  flags zero is a no-op by this definition, since `sfHolder` is not counted as a change.
- [FAKTA] Step 6, only under `featureDynamicMPT`: mutation plus holder returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:102-104`); mutation plus any flag bit inside `tfUniversalMask`
  returns `temMALFORMED` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:106-108`), where `tfUniversalMask` is
  `~tfUniversal` (`include/xrpl/protocol/TxFlags.h:63`).
- [ANALISIS] Under mutation, `tfMPTLock`/`tfMPTUnlock` are therefore malformed, while `tfFullyCanonicalSig` alone is
  not, because the universal bits sit outside `tfUniversalMask`.
- [FAKTA] Still under `featureDynamicMPT`: a transfer fee above `maxTransferFee` returns `temBAD_TRANSFER_FEE`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:110-111`), and `maxTransferFee` is 50000
  (`include/xrpl/protocol/Protocol.h:86`). Metadata longer than `maxMPTokenMetadataLength` returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:113-114`), and that bound is 1024
  (`include/xrpl/protocol/Protocol.h:254`).
- [ESTIMASI] Boundary values: fee 50000 passes and 50001 fails; metadata length 1024 passes and 1025 fails. The fee
  bound is evaluated before the metadata bound, so both-bad input reports `temBAD_TRANSFER_FEE`.
- [FAKTA] Mutable flags, when present, must be nonzero and use only the twelve set/clear bits: zero or any bit inside
  `tmfMPTokenIssuanceSetMutableMask` returns `temINVALID_FLAG`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:116-120`). The mask is the complement of the twelve bits
  `0x0001` through `0x0800` (`include/xrpl/protocol/TxFlags.h:183-198`).
- [FAKTA] Setting and clearing the same capability in one transaction returns `temINVALID_FLAG`, checked across the
  six set/clear pairs of the mutability table (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:53-65`,
  `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:122-130`).
- [FAKTA] A nonzero transfer fee combined with `tmfMPTClearCanTransfer` (`0x0200`,
  `include/xrpl/protocol/TxFlags.h:192`) returns `temMALFORMED`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:132-136`); a zero fee with the same clear bit passes this check.
- [FAKTA] Otherwise own preflight returns `tesSUCCESS`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:140`).

## A3. Delegate permission check

- [FAKTA] Generic dispatch runs sequence, prior-transaction/last-ledger, signature, and fee checks, then
  `checkPermission`, then the transactor's `preclaim`, returning early on any failure
  (`src/xrpld/app/tx/detail/applySteps.cpp:196-221`).
- [FAKTA] With no `sfDelegate`, `checkPermission` returns `tesSUCCESS` immediately
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:146-148`). A delegate whose entry is absent returns
  `tecNO_DELEGATE_PERMISSION` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:150-154`), and a delegate holding
  whole-transaction permission passes (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:156-157`).
- [FAKTA] A further mask check against `tfMPTokenIssuanceSetPermissionMask` is present but commented as currently
  unreachable (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:159-164`); that mask equals the flag mask
  (`include/xrpl/protocol/TxFlags.h:179`).
- [FAKTA] Granular permissions are then checked per flag: `tfMPTLock` needs `MPTokenIssuanceLock` and `tfMPTUnlock`
  needs `MPTokenIssuanceUnlock`, each missing permission returning `tecNO_DELEGATE_PERMISSION`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:166-175`). The two permissions are codes 65547 and 65548 for this
  transaction type (`include/xrpl/protocol/detail/permissions.macro:65`,
  `include/xrpl/protocol/detail/permissions.macro:68`).
- [ANALISIS] Lock and unlock permissions are independent: holding the lock permission does not authorize unlock.
  Domain and mutation changes have no granular check here; they rely on the whole-transaction permission path.

## A4. Preclaim

- [FAKTA] Step 1: the issuance entry is read by `keylet::mptIssuance(ctx.tx[sfMPTokenIssuanceID])`, and a missing
  entry returns `tecOBJECT_NOT_FOUND` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:183-187`). That keylet hashes
  the issuance ID under the MPTOKEN_ISSUANCE namespace (`src/libxrpl/protocol/Indexes.cpp:540-545`).
- [FAKTA] Step 2, the can-lock gate: if the entry lacks `lsfMPTCanLock` (`0x00000002`,
  `include/xrpl/protocol/LedgerFormats.h:184`), then with neither `featureSingleAssetVault` nor `featureDynamicMPT`
  enabled the result is `tecNO_PERMISSION` unconditionally, and with either enabled a set lock or unlock flag also
  gives `tecNO_PERMISSION` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:189-197`).
- [ANALISIS] Without `lsfMPTCanLock`, a mutation or domain change can still pass this gate under the newer features,
  but a plain lock/unlock never can; and with no newer feature, even a flags-zero transaction is denied here. This
  gate runs before the issuer check, so it masks issuer mismatch.
- [FAKTA] Step 3: if `sfIssuer` on the entry differs from `sfAccount` on the transaction, the result is
  `tecNO_PERMISSION` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:199-201`).
- [FAKTA] Step 4, holder: a holder account that does not exist returns `tecNO_DST`, and a missing holder MPToken
  entry returns `tecOBJECT_NOT_FOUND` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:203-213`). The MPToken keylet
  hashes issuance key and holder under the MPTOKEN namespace (`src/libxrpl/protocol/Indexes.cpp:548-558`).
- [FAKTA] Step 5, domain: a present `sfDomainID` on an issuance without `lsfMPTRequireAuth` (`0x00000004`,
  `include/xrpl/protocol/LedgerFormats.h:185`) returns `tecNO_PERMISSION`; a nonzero domain whose permissioned-domain
  entry is absent returns `tecOBJECT_NOT_FOUND`; a zero domain skips the existence read
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:215-227`).
- [ANALISIS] Zero domain is the clearing form: it still needs `lsfMPTRequireAuth`, but no domain entry.
- [FAKTA] Step 6, mutable flags: the entry's current `sfMutableFlags` is read as U32, defaulting to 0 when absent
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:229-236`). If any requested set/clear bit belongs to a capability
  whose can-mutate bit is not currently set, the result is `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:238-248`). The six can-mutate bits are `0x02` through `0x40`
  (`include/xrpl/protocol/LedgerFormats.h:191-196`).
- [FAKTA] Step 7: present metadata without `lsmfMPTCanMutateMetadata` (`0x00010000`,
  `include/xrpl/protocol/LedgerFormats.h:197`) returns `tecNO_PERMISSION`, including empty metadata
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:250-252`).
- [FAKTA] Step 8, transfer fee: a nonzero fee while the entry lacks `lsfMPTCanTransfer` (`0x00000020`,
  `include/xrpl/protocol/LedgerFormats.h:188`) returns `tecNO_PERMISSION`, evaluated before the fee-mutability
  check; then any present fee without `lsmfMPTCanMutateTransferFee` (`0x00020000`,
  `include/xrpl/protocol/LedgerFormats.h:198`) also returns `tecNO_PERMISSION`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:254-265`). Setting CanTransfer in the same transaction does not
  satisfy the first check, per the source comment
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:256-259`).
- [ANALISIS] A zero fee needs no CanTransfer but still needs the fee-mutability bit. Otherwise preclaim returns
  `tesSUCCESS` (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:267`).

## A5. Apply

- [FAKTA] `doApply` peeks the holder MPToken entry when `sfHolder` is present and the issuance entry otherwise; a
  missing target returns `tecINTERNAL`, marked `LCOV_EXCL_LINE`
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:273-285`).
- [FAKTA] Lock sets `lsfMPTLocked` (`0x00000001`, `include/xrpl/protocol/LedgerFormats.h:183`) in the target's
  `sfFlags`, unlock clears it, and neither flag leaves it unchanged; lock is tested first
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:287-293`).
- [ANALISIS] With a holder, the locked bit changes on the holder entry, not the issuance; without one, on the
  issuance itself.
- [FAKTA] Mutable flags are then applied pair by pair in table order: a set bit ORs the capability's can-mutate bit
  into `sfFlags`, a clear bit ANDs it out (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:295-303`).
- [ANALISIS] Those can-mutate bit values (`0x02`–`0x40`) coincide numerically with the `lsfMPT*` capability bits in
  `sfFlags` (`include/xrpl/protocol/LedgerFormats.h:184-189`), so this step toggles capability flags on the entry.
  `sfMutableFlags` itself is never written by `doApply`.
- [FAKTA] Clearing CanTransfer additionally removes the `sfTransferFee` field from the entry
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:305-310`). `sfFlags` is written back only when it changed
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:313-314`).
- [FAKTA] A present transfer fee of zero removes `sfTransferFee`; a nonzero fee sets it as U16
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:316-326`). Present empty metadata removes `sfMPTokenMetadata`;
  non-empty metadata sets it as VL (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:328-334`).
- [FAKTA] A present nonzero domain sets `sfDomainID` as H256; a zero domain removes the field when present and does
  nothing when absent; an assertion states the target is the issuance entry in this branch
  (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:336-352`).
- [FAKTA] Finally the entry is updated with `view().update(sle)` and `tesSUCCESS` is returned, including when
  nothing changed (`src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:354-356`).
- [ESTIMASI] Example flag arithmetic: issuance flags `0x00000002` under lock become `0x00000003`; holder flags
  `0x00000001` under unlock become `0x00000000`; flags `0x00000010` with set-CanEscrow (`0x0010`) and
  clear-CanTrade (`0x0080`) become `0x00000008`.
- [ANALISIS] Negative space: this transactor never creates or erases an entry, never changes an amount, issuer, or
  owner count, and never transfers value. Its complete effect list is the flag/field writes above plus one entry
  update.

## A6. Result codes and negative cases

- [FAKTA] `tesSUCCESS` is code 0 (`include/xrpl/protocol/TER.h:244`); `tecNO_DST` is 124, `tecNO_PERMISSION` is
  139, `tecINTERNAL` is 144, `tecOBJECT_NOT_FOUND` is 160, and `tecNO_DELEGATE_PERMISSION` is 198
  (`include/xrpl/protocol/TER.h:290`, `include/xrpl/protocol/TER.h:305`, `include/xrpl/protocol/TER.h:310`,
  `include/xrpl/protocol/TER.h:326`, `include/xrpl/protocol/TER.h:364`).
- [FAKTA] `temMALFORMED` anchors the tem range at -299 (`include/xrpl/protocol/TER.h:87`), with `temINVALID_FLAG`,
  `temDISABLED`, and `temBAD_TRANSFER_FEE` in the same range (`include/xrpl/protocol/TER.h:111`,
  `include/xrpl/protocol/TER.h:114`, `include/xrpl/protocol/TER.h:142`).
- [ANALISIS] Complete negative-case map, in the order checks can first fire: missing required field (construction
  rejection, no TER); MPTokensV1 off (`temDISABLED`); domain without both extra features (`temDISABLED`); flag
  outside mask or inner-batch without `featureBatch` (`temINVALID_FLAG`); mutation without DynamicMPT
  (`temDISABLED`); domain plus holder, holder equals account, no-op under newer features, mutation plus holder or
  lock/unlock flag, over-length metadata, nonzero fee with clear-CanTransfer (`temMALFORMED`); lock plus unlock,
  zero or out-of-mask or set-and-clear mutable flags (`temINVALID_FLAG`); fee above 50000 (`temBAD_TRANSFER_FEE`);
  generic preclaim failure (passthrough); delegate absent or granular permission missing
  (`tecNO_DELEGATE_PERMISSION`); issuance absent (`tecOBJECT_NOT_FOUND`); can-lock gate (`tecNO_PERMISSION`);
  non-issuer (`tecNO_PERMISSION`); holder account absent (`tecNO_DST`); holder MPToken absent
  (`tecOBJECT_NOT_FOUND`); domain without RequireAuth (`tecNO_PERMISSION`); domain entry absent
  (`tecOBJECT_NOT_FOUND`); mutable, metadata, or fee change not permitted (`tecNO_PERMISSION`); apply target absent
  (`tecINTERNAL`).
- [ANALISIS] One code, `tecNO_PERMISSION`, covers six distinct preclaim conditions, so the code alone does not say
  which condition fired; ordering determines which is reported when several hold.
- [FAKTA] The upstream test file contains dedicated validation sections for this transaction in preflight and
  preclaim (`src/test/app/MPToken_test.cpp:569`, `src/test/app/MPToken_test.cpp:662`,
  `src/test/app/MPToken_test.cpp:700`) and a DynamicMPT invalid-case section
  (`src/test/app/MPToken_test.cpp:2785`).

## A7. Limitations

- [ANALISIS] This report covers one transactor and the generic dispatch immediately around it. Fee claiming, sequence
  handling, signature validation, delegate-entry contents beyond the cited checks, and invariant enforcement are
  modelled only as ordering passthroughs, not analysed.
- [ANALISIS] The harness is a synthetic branch model: it does not execute postfiatd, does not serialize transactions,
  and observes no ledger, so it cannot evidence consensus, fee, or reserve behaviour. Feature enablement states in
  harness cases are inputs, not observations; in particular `featureDynamicMPT` is `Supported::no` at the pin, so
  mutation-path cases model source branches, not reachable ledger behaviour at this commit.
- [ANALISIS] Paths the source marks `LCOV_EXCL_LINE` (permission-mask check, apply-time `tecINTERNAL`) are modelled
  from the code text; no claim is made that upstream tests reach them.
- [ANALISIS] The missing-required-field path produces no TER in the source; its harness label is a modelling label,
  flagged wherever it appears.
- [FAKTA] All citations are to the single pinned commit named at the top; behaviour at any other commit is out of
  scope.
