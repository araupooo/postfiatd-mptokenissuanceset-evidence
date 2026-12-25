# Claim index — MPTokenIssuanceSet

Pinned upstream commit `0085a1ff885d6a446369cf73a4430f75af22be55`. One row per harness case in `harness/model.py`, in harness order. The harness is synthetic and does not execute postfiatd.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| C1 | `include/xrpl/protocol/detail/transactions.macro:740`; `format_required_id_present` | format ok | verified |
| C2 | `include/xrpl/protocol/detail/transactions.macro:740; src/libxrpl/protocol/STTx.cpp:90-94`; `format_required_id_absent_rejected` | format_rejected (modelling label, no TER) | verified |
| C3 | `include/xrpl/protocol/detail/transactions.macro:737; src/xrpld/app/tx/detail/Transactor.h:416-420`; `gate_mptokensv1_off_tem_disabled` | temDISABLED | verified |
| C4 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:29-35`; `extra_features_domain_both_on_passes` | tesSUCCESS | verified |
| C5 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:32-34; src/xrpld/app/tx/detail/Transactor.h:422-423`; `extra_features_domain_missing_one_disabled` | temDISABLED | verified |
| C6 | `src/xrpld/app/tx/detail/Transactor.h:419-426`; `gate_off_precedes_extra_and_flag` | temDISABLED | verified |
| C7 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:37-41; include/xrpl/protocol/TxFlags.h:176-178`; `flags_lock_unlock_universal_pass` | tesSUCCESS | verified |
| C8 | `include/xrpl/protocol/TxFlags.h:178; src/xrpld/app/tx/detail/Transactor.cpp:87-93`; `flags_bit2_invalid` | temINVALID_FLAG | verified |
| C9 | `src/xrpld/app/tx/detail/Transactor.cpp:234-235`; `flags_inner_batch_without_batch_feature_invalid` | temINVALID_FLAG | verified |
| C10 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:70-76`; `preflight_mutate_without_dynamic_disabled` | temDISABLED | verified |
| C11 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:78-85`; `preflight_domain_plus_holder_malformed_first` | temMALFORMED | verified |
| C12 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:83-85`; `preflight_lock_plus_unlock_invalid_flag` | temINVALID_FLAG | verified |
| C13 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:87-90`; `preflight_holder_equals_account_malformed` | temMALFORMED | verified |
| C14 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:92-98`; `preflight_noop_without_new_features_passes` | tesSUCCESS | verified |
| C15 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:92-98`; `preflight_noop_with_sav_or_dynamic_malformed` | temMALFORMED | verified |
| C16 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:100-104`; `preflight_mutate_plus_holder_dynamic_malformed` | temMALFORMED | verified |
| C17 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:106-108; include/xrpl/protocol/TxFlags.h:63`; `preflight_mutate_plus_lock_flag_dynamic_malformed` | temMALFORMED | verified |
| C18 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:106-108; include/xrpl/protocol/TxFlags.h:60-63`; `preflight_mutate_plus_canonical_sig_passes` | tesSUCCESS | verified |
| C19 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:110-111; include/xrpl/protocol/Protocol.h:86`; `preflight_transfer_fee_boundary` | 50000 tesSUCCESS; 50001 temBAD_TRANSFER_FEE | verified |
| C20 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:113-114; include/xrpl/protocol/Protocol.h:254`; `preflight_metadata_length_boundary` | 1024 tesSUCCESS; 1025 temMALFORMED | verified |
| C21 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:116-120`; `preflight_mutable_flags_zero_invalid` | temINVALID_FLAG | verified |
| C22 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:118-120; include/xrpl/protocol/TxFlags.h:195-198`; `preflight_mutable_flags_outside_mask_invalid` | temINVALID_FLAG | verified |
| C23 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:53-65,122-130`; `preflight_mutable_set_clear_same_invalid` | temINVALID_FLAG | verified |
| C24 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:132-136`; `preflight_fee_nonzero_clear_can_transfer_malformed` | temMALFORMED; fee zero tesSUCCESS | verified |
| C25 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:75-79`; `preflight_order_disabled_before_domain_holder` | temDISABLED | verified |
| C26 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:110-114`; `preflight_order_fee_bound_before_metadata` | temBAD_TRANSFER_FEE | verified |
| C27 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:146-148`; `permission_no_delegate_passes` | tesSUCCESS | verified |
| C28 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:150-154`; `permission_delegate_entry_absent` | tecNO_DELEGATE_PERMISSION | verified |
| C29 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:156-157`; `permission_tx_permission_granted_passes` | tesSUCCESS | verified |
| C30 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:166-171`; `permission_lock_without_granular_denied` | tecNO_DELEGATE_PERMISSION | verified |
| C31 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:173-175`; `permission_unlock_granular_checked_separately` | tecNO_DELEGATE_PERMISSION without unlock permission; tesSUCCESS with it | verified |
| C32 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:183-187`; `preclaim_not_found` | tecOBJECT_NOT_FOUND | verified |
| C33 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:189-194`; `preclaim_no_can_lock_no_features_denied` | tecNO_PERMISSION (can_lock_gate_no_features) | verified |
| C34 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:189-196`; `preclaim_no_can_lock_sav_lock_flag_denied` | tecNO_PERMISSION (can_lock_gate_lock_flag) | verified |
| C35 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:189-197,250-252`; `preclaim_no_can_lock_dynamic_mutate_passes_gate` | tesSUCCESS | verified |
| C36 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:189-201`; `preclaim_can_lock_gate_precedes_issuer` | tecNO_PERMISSION (can_lock_gate_no_features) | verified |
| C37 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:199-201`; `preclaim_issuer_mismatch_denied` | tecNO_PERMISSION (issuer_mismatch) | verified |
| C38 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:203-207`; `preclaim_holder_account_absent_no_dst` | tecNO_DST | verified |
| C39 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:209-212`; `preclaim_holder_mptoken_absent_not_found` | tecOBJECT_NOT_FOUND | verified |
| C40 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:215-218`; `preclaim_domain_without_require_auth_denied` | tecNO_PERMISSION | verified |
| C41 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:220-225`; `preclaim_domain_nonzero_absent_not_found` | tecOBJECT_NOT_FOUND | verified |
| C42 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:220-227`; `preclaim_domain_zero_skips_existence` | tesSUCCESS | verified |
| C43 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:238-248`; `preclaim_mutable_without_can_mutate_denied` | tecNO_PERMISSION | verified |
| C44 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:238-248; include/xrpl/protocol/LedgerFormats.h:191-196`; `preclaim_mutable_with_can_mutate_passes` | tesSUCCESS; mixed denied | verified |
| C45 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:250-252`; `preclaim_metadata_without_can_mutate_denied` | tecNO_PERMISSION | verified |
| C46 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:254-261`; `preclaim_fee_nonzero_without_can_transfer_denied` | tecNO_PERMISSION (fee_without_can_transfer) | verified |
| C47 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:260-264`; `preclaim_fee_zero_still_needs_can_mutate_fee` | tecNO_PERMISSION (fee_not_mutable); tesSUCCESS with bit | verified |
| C48 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:279-285`; `apply_target_absent_tec_internal` | tecINTERNAL, no effects | verified |
| C49 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:290-293,313-314`; `apply_lock_issuance_sets_locked_bit` | flags 0x2 to 0x3, update | verified |
| C50 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:279-293`; `apply_unlock_holder_clears_locked_bit` | target MPToken, flags 0x1 to 0x0, update | verified |
| C51 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:295-303`; `apply_mutable_set_clear_rewrites_flag_bits` | flags 0x10 to 0x08 | verified |
| C52 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:305-314`; `apply_clear_can_transfer_removes_fee_field` | fee field removed, flags 0x20 to 0x0 | verified |
| C53 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:316-326`; `apply_transfer_fee_zero_removes_nonzero_sets` | remove field; set 250 | verified |
| C54 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:328-334`; `apply_metadata_empty_removes_nonempty_sets` | remove field; set metadata | verified |
| C55 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:336-352`; `apply_domain_nonzero_sets_zero_removes` | set domain; remove domain; absent no-op | verified |
| C56 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:313-356`; `apply_no_change_still_updates_entry` | tesSUCCESS, flags unchanged, update | verified |
| C57 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:199-201`; `flow_preclaim_failure_no_effects` | tecNO_PERMISSION, no effects | verified |
| C58 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:270-357`; `never_creates_or_erases_entries` | no creation or erase effect | verified |
| C59 | `src/xrpld/app/tx/detail/MPTokenIssuanceSet.cpp:270-357`; `never_changes_amounts_or_owner_count` | no amount or owner-count effect | verified |
