#!/usr/bin/env python3
"""Synthetic branch model of MPTokenIssuanceSet at a pinned commit.

This harness is synthetic: it does NOT execute postfiatd, does not build or
link any upstream code, and observes no ledger. It mirrors, in pure Python
(standard library only), the branch order read from the pinned source:
feature gate and extra-features check, flag mask, the transactor's own
preflight, delegate permission check, preclaim, and doApply effects.
Result strings are the TER names used by that source; one label
("format_rejected") is a modelling label for a path where the source
produces no TER at all, and is marked as such in the report.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
TF_UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF
TF_MPT_LOCK = 0x00000001
TF_MPT_UNLOCK = 0x00000002
# tfMPTokenIssuanceSetMask = ~(tfUniversal | tfMPTLock | tfMPTUnlock)
SET_MASK = (~(TF_UNIVERSAL | TF_MPT_LOCK | TF_MPT_UNLOCK)) & 0xFFFFFFFF

LSF_MPT_LOCKED = 0x00000001
LSF_MPT_CAN_LOCK = 0x00000002
LSF_MPT_REQUIRE_AUTH = 0x00000004
LSF_MPT_CAN_TRANSFER = 0x00000020

# (set bit, clear bit, can-mutate bit) rows of mptMutabilityFlags, in order.
MUTABILITY = (
    (0x0001, 0x0002, 0x00000002),  # CanLock
    (0x0004, 0x0008, 0x00000004),  # RequireAuth
    (0x0010, 0x0020, 0x00000008),  # CanEscrow
    (0x0040, 0x0080, 0x00000010),  # CanTrade
    (0x0100, 0x0200, 0x00000020),  # CanTransfer
    (0x0400, 0x0800, 0x00000040),  # CanClawback
)
TMF_CLEAR_CAN_TRANSFER = 0x0200
# tmfMPTokenIssuanceSetMutableMask = ~(all twelve set/clear bits)
MUTABLE_MASK = (~0x0FFF) & 0xFFFFFFFF
LSMF_CAN_MUTATE_METADATA = 0x00010000
LSMF_CAN_MUTATE_TRANSFER_FEE = 0x00020000

MAX_TRANSFER_FEE = 50000
MAX_METADATA_LENGTH = 1024

TX_FIELDS = (
    ("sfMPTokenIssuanceID", "soeREQUIRED"),
    ("sfHolder", "soeOPTIONAL"),
    ("sfDomainID", "soeOPTIONAL"),
    ("sfMPTokenMetadata", "soeOPTIONAL"),
    ("sfTransferFee", "soeOPTIONAL"),
    ("sfMutableFlags", "soeOPTIONAL"),
)


def format_check(present_fields):
    """Template format: every soeREQUIRED field must be present.

    A missing required field is rejected during transaction construction,
    before any TER exists; the model labels that outcome.
    """
    for name, style in TX_FIELDS:
        if style == "soeREQUIRED" and name not in present_fields:
            return "format_rejected"
    return "format_ok"


def gate(feature_mptokens_v1):
    """Generic invokePreflight feature check, before anything else."""
    if not feature_mptokens_v1:
        return "temDISABLED"
    return "tesSUCCESS"


def extra_features(domain_present, permissioned_domains, single_asset_vault):
    """checkExtraFeatures: a present sfDomainID needs both features.

    A false return becomes temDISABLED in generic dispatch.
    """
    if not domain_present:
        return "tesSUCCESS"
    if permissioned_domains and single_asset_vault:
        return "tesSUCCESS"
    return "temDISABLED"


def flag_check(flags, feature_batch=True):
    """preflight0 mask check, then preflight1 inner-batch feature check."""
    if flags & SET_MASK:
        return "temINVALID_FLAG"
    if flags & TF_INNER_BATCH_TXN and not feature_batch:
        return "temINVALID_FLAG"
    return "tesSUCCESS"


def own_preflight(flags=0, holder=None, domain_present=False,
                  mutable_flags=None, metadata_length=None,
                  transfer_fee=None, dynamic_mpt=False,
                  single_asset_vault=False):
    """MPTokenIssuanceSet::preflight in source order.

    holder is None, "self", or "other". Optional fields are None when
    absent; a present zero/empty value still counts as present.
    """
    is_mutate = (mutable_flags is not None or metadata_length is not None
                 or transfer_fee is not None)
    if is_mutate and not dynamic_mpt:
        return "temDISABLED"
    if domain_present and holder is not None:
        return "temMALFORMED"
    if (flags & TF_MPT_LOCK) and (flags & TF_MPT_UNLOCK):
        return "temINVALID_FLAG"
    if holder == "self":
        return "temMALFORMED"
    if single_asset_vault or dynamic_mpt:
        if flags == 0 and not domain_present and not is_mutate:
            return "temMALFORMED"
    if dynamic_mpt:
        if is_mutate and holder is not None:
            return "temMALFORMED"
        if is_mutate and (flags & TF_UNIVERSAL_MASK):
            return "temMALFORMED"
        if transfer_fee is not None and transfer_fee > MAX_TRANSFER_FEE:
            return "temBAD_TRANSFER_FEE"
        if (metadata_length is not None
                and metadata_length > MAX_METADATA_LENGTH):
            return "temMALFORMED"
        if mutable_flags is not None:
            if not mutable_flags or (mutable_flags & MUTABLE_MASK):
                return "temINVALID_FLAG"
            for set_bit, clear_bit, _can in MUTABILITY:
                if (mutable_flags & set_bit) and (mutable_flags & clear_bit):
                    return "temINVALID_FLAG"
            if transfer_fee and (mutable_flags & TMF_CLEAR_CAN_TRANSFER):
                return "temMALFORMED"
    return "tesSUCCESS"


def check_permission(delegate_present=False, delegate_entry_exists=True,
                     tx_permission_granted=False, flags=0,
                     granular_lock=False, granular_unlock=False):
    """MPTokenIssuanceSet::checkPermission in source order."""
    if not delegate_present:
        return "tesSUCCESS"
    if not delegate_entry_exists:
        return "tecNO_DELEGATE_PERMISSION"
    if tx_permission_granted:
        return "tesSUCCESS"
    if flags & SET_MASK:
        # Permission mask equals the set mask; source marks it unreachable
        # after the flag-mask check, modelled here for completeness.
        return "tecNO_DELEGATE_PERMISSION"
    if (flags & TF_MPT_LOCK) and not granular_lock:
        return "tecNO_DELEGATE_PERMISSION"
    if (flags & TF_MPT_UNLOCK) and not granular_unlock:
        return "tecNO_DELEGATE_PERMISSION"
    return "tesSUCCESS"


def preclaim(exists=True, can_lock=True, single_asset_vault=False,
             dynamic_mpt=False, flags=0, issuer_matches=True,
             holder_present=False, holder_account_exists=True,
             mptoken_exists=True, domain=None, require_auth=True,
             domain_exists=True, mutable_flags=None, current_mutable=0,
             metadata_present=False, transfer_fee=None, can_transfer=True):
    """Transactor preclaim in source order. Returns (result, branch).

    domain is None (absent), "zero", or "nonzero".
    """
    if not exists:
        return ("tecOBJECT_NOT_FOUND", "not_found")
    if not can_lock:
        if not single_asset_vault and not dynamic_mpt:
            return ("tecNO_PERMISSION", "can_lock_gate_no_features")
        if flags & (TF_MPT_LOCK | TF_MPT_UNLOCK):
            return ("tecNO_PERMISSION", "can_lock_gate_lock_flag")
    if not issuer_matches:
        return ("tecNO_PERMISSION", "issuer_mismatch")
    if holder_present:
        if not holder_account_exists:
            return ("tecNO_DST", "holder_account_absent")
        if not mptoken_exists:
            return ("tecOBJECT_NOT_FOUND", "holder_mptoken_absent")
    if domain is not None:
        if not require_auth:
            return ("tecNO_PERMISSION", "domain_without_require_auth")
        if domain != "zero" and not domain_exists:
            return ("tecOBJECT_NOT_FOUND", "domain_absent")
    if mutable_flags is not None:
        for set_bit, clear_bit, can_bit in MUTABILITY:
            if not (current_mutable & can_bit) and (
                    mutable_flags & (set_bit | clear_bit)):
                return ("tecNO_PERMISSION", "mutable_not_permitted")
    if metadata_present and not (current_mutable
                                 & LSMF_CAN_MUTATE_METADATA):
        return ("tecNO_PERMISSION", "metadata_not_mutable")
    if transfer_fee is not None:
        if transfer_fee > 0 and not can_transfer:
            return ("tecNO_PERMISSION", "fee_without_can_transfer")
        if not (current_mutable & LSMF_CAN_MUTATE_TRANSFER_FEE):
            return ("tecNO_PERMISSION", "fee_not_mutable")
    return ("tesSUCCESS", "ok")


def do_apply(target_exists=True, holder_present=False, flags=0,
             flags_in=0, mutable_flags=None, transfer_fee=None,
             metadata=None, domain=None, domain_present_on_entry=False):
    """Transactor doApply in source order. Returns (result, effects).

    metadata is None (absent), "" (empty), or a non-empty string.
    domain is None, "zero", or "nonzero".
    """
    if not target_exists:
        return ("tecINTERNAL", ())
    effects = ["target_mptoken" if holder_present else "target_issuance"]
    flags_out = flags_in
    if flags & TF_MPT_LOCK:
        flags_out |= LSF_MPT_LOCKED
    elif flags & TF_MPT_UNLOCK:
        flags_out &= ~LSF_MPT_LOCKED
    if mutable_flags:
        for set_bit, clear_bit, can_bit in MUTABILITY:
            if mutable_flags & set_bit:
                flags_out |= can_bit
            elif mutable_flags & clear_bit:
                flags_out &= ~can_bit
        if mutable_flags & TMF_CLEAR_CAN_TRANSFER:
            effects.append("remove_transfer_fee_field")
    if flags_in != flags_out:
        effects.append("flags_0x%08x_to_0x%08x" % (flags_in, flags_out))
    else:
        effects.append("flags_unchanged")
    if transfer_fee is not None:
        if transfer_fee == 0:
            effects.append("remove_transfer_fee_field")
        else:
            effects.append("set_transfer_fee_%d" % transfer_fee)
    if metadata is not None:
        if metadata == "":
            effects.append("remove_metadata_field")
        else:
            effects.append("set_metadata")
    if domain is not None:
        if domain != "zero":
            effects.append("set_domain_id")
        elif domain_present_on_entry:
            effects.append("remove_domain_id_field")
        else:
            effects.append("domain_absent_noop")
    effects.append("update_entry")
    return ("tesSUCCESS", tuple(effects))


def apply_flow(feature_mptokens_v1=True, permissioned_domains=True,
               single_asset_vault=True, dynamic_mpt=False,
               feature_batch=True, flags=0, holder=None,
               domain_present=False, mutable_flags=None,
               metadata_length=None, transfer_fee=None,
               generic_preclaim="tesSUCCESS", **preclaim_kwargs):
    """Full modelled flow: gate, extra features, flags, own preflight,
    generic preclaim, own preclaim, then doApply on preclaim success."""
    result = gate(feature_mptokens_v1)
    if result != "tesSUCCESS":
        return (result, ())
    result = extra_features(domain_present, permissioned_domains,
                            single_asset_vault)
    if result != "tesSUCCESS":
        return (result, ())
    result = flag_check(flags, feature_batch)
    if result != "tesSUCCESS":
        return (result, ())
    result = own_preflight(flags, holder, domain_present, mutable_flags,
                           metadata_length, transfer_fee, dynamic_mpt,
                           single_asset_vault)
    if result != "tesSUCCESS":
        return (result, ())
    if generic_preclaim != "tesSUCCESS":
        return (generic_preclaim, ())
    result, _branch = preclaim(
        single_asset_vault=single_asset_vault, dynamic_mpt=dynamic_mpt,
        flags=flags, holder_present=holder is not None,
        domain=("nonzero" if domain_present else None),
        mutable_flags=mutable_flags,
        metadata_present=metadata_length is not None,
        transfer_fee=transfer_fee, **preclaim_kwargs)
    if result != "tesSUCCESS":
        return (result, ())
    return do_apply(holder_present=holder is not None, flags=flags,
                    mutable_flags=mutable_flags, transfer_fee=transfer_fee)


def check(case, detail, condition):
    return {"case": case, "detail": detail, "pass": bool(condition)}


def run_cases():
    cases = []
    add = cases.append

    # Format, feature gates, flags.
    add(check("format_required_id_present",
              "required sfMPTokenIssuanceID present: format ok",
              format_check({"sfMPTokenIssuanceID"}) == "format_ok"))
    add(check("format_required_id_absent_rejected",
              "required field absent: construction rejects, no TER",
              format_check({"sfHolder"}) == "format_rejected"))
    add(check("gate_mptokensv1_off_tem_disabled",
              "featureMPTokensV1 off -> temDISABLED",
              gate(False) == "temDISABLED"))
    add(check("extra_features_domain_both_on_passes",
              "sfDomainID with PermissionedDomains and SingleAssetVault "
              "on passes",
              extra_features(True, True, True) == "tesSUCCESS"))
    add(check("extra_features_domain_missing_one_disabled",
              "sfDomainID with either feature off -> temDISABLED",
              extra_features(True, True, False) == "temDISABLED"
              and extra_features(True, False, True) == "temDISABLED"))
    add(check("gate_off_precedes_extra_and_flag",
              "gate off masks extra-features failure and invalid flag",
              apply_flow(feature_mptokens_v1=False, domain_present=True,
                         permissioned_domains=False, flags=0x4)[0]
              == "temDISABLED"))
    add(check("flags_lock_unlock_universal_pass",
              "tfMPTLock, tfMPTUnlock, tfFullyCanonicalSig each pass mask",
              flag_check(TF_MPT_LOCK) == "tesSUCCESS"
              and flag_check(TF_MPT_UNLOCK) == "tesSUCCESS"
              and flag_check(TF_FULLY_CANONICAL_SIG) == "tesSUCCESS"))
    add(check("flags_bit2_invalid",
              "flags=0x00000004 -> temINVALID_FLAG",
              flag_check(0x00000004) == "temINVALID_FLAG"))
    add(check("flags_inner_batch_without_batch_feature_invalid",
              "tfInnerBatchTxn with featureBatch off -> temINVALID_FLAG",
              flag_check(TF_INNER_BATCH_TXN, False) == "temINVALID_FLAG"))

    # The transactor's own preflight.
    add(check("preflight_mutate_without_dynamic_disabled",
              "any of mutable flags, metadata, transfer fee present "
              "without featureDynamicMPT -> temDISABLED",
              own_preflight(mutable_flags=1) == "temDISABLED"
              and own_preflight(metadata_length=0) == "temDISABLED"
              and own_preflight(transfer_fee=0) == "temDISABLED"))
    add(check("preflight_domain_plus_holder_malformed_first",
              "domain plus holder -> temMALFORMED, before lock/unlock "
              "flag check",
              own_preflight(flags=TF_MPT_LOCK | TF_MPT_UNLOCK,
                            holder="other", domain_present=True)
              == "temMALFORMED"))
    add(check("preflight_lock_plus_unlock_invalid_flag",
              "tfMPTLock and tfMPTUnlock together -> temINVALID_FLAG",
              own_preflight(flags=TF_MPT_LOCK | TF_MPT_UNLOCK)
              == "temINVALID_FLAG"))
    add(check("preflight_holder_equals_account_malformed",
              "holder equal to account -> temMALFORMED",
              own_preflight(flags=TF_MPT_LOCK, holder="self")
              == "temMALFORMED"))
    add(check("preflight_noop_without_new_features_passes",
              "flags=0, no domain, no mutation passes when neither "
              "SingleAssetVault nor DynamicMPT is on",
              own_preflight() == "tesSUCCESS"))
    add(check("preflight_noop_with_sav_or_dynamic_malformed",
              "same no-op -> temMALFORMED under SingleAssetVault or "
              "DynamicMPT",
              own_preflight(single_asset_vault=True) == "temMALFORMED"
              and own_preflight(dynamic_mpt=True) == "temMALFORMED"))
    add(check("preflight_mutate_plus_holder_dynamic_malformed",
              "mutation plus holder under DynamicMPT -> temMALFORMED",
              own_preflight(holder="other", metadata_length=1,
                            dynamic_mpt=True) == "temMALFORMED"))
    add(check("preflight_mutate_plus_lock_flag_dynamic_malformed",
              "mutation plus tfMPTLock under DynamicMPT -> temMALFORMED",
              own_preflight(flags=TF_MPT_LOCK, metadata_length=1,
                            dynamic_mpt=True) == "temMALFORMED"))
    add(check("preflight_mutate_plus_canonical_sig_passes",
              "mutation plus tfFullyCanonicalSig only passes: universal "
              "bits are outside tfUniversalMask",
              own_preflight(flags=TF_FULLY_CANONICAL_SIG,
                            metadata_length=1, dynamic_mpt=True)
              == "tesSUCCESS"))
    add(check("preflight_transfer_fee_boundary",
              "transfer fee 50000 passes, 50001 -> temBAD_TRANSFER_FEE",
              own_preflight(transfer_fee=MAX_TRANSFER_FEE,
                            dynamic_mpt=True) == "tesSUCCESS"
              and own_preflight(transfer_fee=MAX_TRANSFER_FEE + 1,
                                dynamic_mpt=True) == "temBAD_TRANSFER_FEE"))
    add(check("preflight_metadata_length_boundary",
              "metadata length 1024 passes, 1025 -> temMALFORMED",
              own_preflight(metadata_length=MAX_METADATA_LENGTH,
                            dynamic_mpt=True) == "tesSUCCESS"
              and own_preflight(metadata_length=MAX_METADATA_LENGTH + 1,
                                dynamic_mpt=True) == "temMALFORMED"))
    add(check("preflight_mutable_flags_zero_invalid",
              "mutable flags present but zero -> temINVALID_FLAG",
              own_preflight(mutable_flags=0, dynamic_mpt=True)
              == "temINVALID_FLAG"))
    add(check("preflight_mutable_flags_outside_mask_invalid",
              "mutable flags bit 0x1000 outside twelve allowed bits "
              "-> temINVALID_FLAG",
              own_preflight(mutable_flags=0x1000, dynamic_mpt=True)
              == "temINVALID_FLAG"))
    add(check("preflight_mutable_set_clear_same_invalid",
              "set and clear of same capability -> temINVALID_FLAG",
              own_preflight(mutable_flags=0x0001 | 0x0002,
                            dynamic_mpt=True) == "temINVALID_FLAG"))
    add(check("preflight_fee_nonzero_clear_can_transfer_malformed",
              "nonzero transfer fee plus clear-CanTransfer "
              "-> temMALFORMED; fee zero passes",
              own_preflight(transfer_fee=1,
                            mutable_flags=TMF_CLEAR_CAN_TRANSFER,
                            dynamic_mpt=True) == "temMALFORMED"
              and own_preflight(transfer_fee=0,
                                mutable_flags=TMF_CLEAR_CAN_TRANSFER,
                                dynamic_mpt=True) == "tesSUCCESS"))
    add(check("preflight_order_disabled_before_domain_holder",
              "mutation without DynamicMPT masks domain-plus-holder "
              "malformed",
              own_preflight(holder="other", domain_present=True,
                            metadata_length=1) == "temDISABLED"))
    add(check("preflight_order_fee_bound_before_metadata",
              "fee over bound and metadata over length: "
              "temBAD_TRANSFER_FEE reported first",
              own_preflight(transfer_fee=MAX_TRANSFER_FEE + 1,
                            metadata_length=MAX_METADATA_LENGTH + 1,
                            dynamic_mpt=True) == "temBAD_TRANSFER_FEE"))

    # Delegate permission check.
    add(check("permission_no_delegate_passes",
              "no sfDelegate -> tesSUCCESS without reading delegate entry",
              check_permission() == "tesSUCCESS"))
    add(check("permission_delegate_entry_absent",
              "delegate entry absent -> tecNO_DELEGATE_PERMISSION",
              check_permission(delegate_present=True,
                               delegate_entry_exists=False)
              == "tecNO_DELEGATE_PERMISSION"))
    add(check("permission_tx_permission_granted_passes",
              "whole-transaction permission granted passes even for lock",
              check_permission(delegate_present=True,
                               tx_permission_granted=True,
                               flags=TF_MPT_LOCK) == "tesSUCCESS"))
    add(check("permission_lock_without_granular_denied",
              "lock without MPTokenIssuanceLock granular permission "
              "-> tecNO_DELEGATE_PERMISSION",
              check_permission(delegate_present=True, flags=TF_MPT_LOCK)
              == "tecNO_DELEGATE_PERMISSION"))
    add(check("permission_unlock_granular_checked_separately",
              "unlock denied without its own granular permission, "
              "passes with it",
              check_permission(delegate_present=True,
                               flags=TF_MPT_UNLOCK, granular_lock=True)
              == "tecNO_DELEGATE_PERMISSION"
              and check_permission(delegate_present=True,
                                   flags=TF_MPT_UNLOCK,
                                   granular_unlock=True) == "tesSUCCESS"))

    # Preclaim, source order.
    add(check("preclaim_not_found",
              "issuance absent -> tecOBJECT_NOT_FOUND",
              preclaim(exists=False)
              == ("tecOBJECT_NOT_FOUND", "not_found")))
    add(check("preclaim_no_can_lock_no_features_denied",
              "no lsfMPTCanLock and neither new feature: denied even "
              "with flags=0",
              preclaim(can_lock=False)
              == ("tecNO_PERMISSION", "can_lock_gate_no_features")))
    add(check("preclaim_no_can_lock_sav_lock_flag_denied",
              "no lsfMPTCanLock under SingleAssetVault: lock flag denied",
              preclaim(can_lock=False, single_asset_vault=True,
                       flags=TF_MPT_LOCK)
              == ("tecNO_PERMISSION", "can_lock_gate_lock_flag")))
    add(check("preclaim_no_can_lock_dynamic_mutate_passes_gate",
              "no lsfMPTCanLock under DynamicMPT: mutation without "
              "lock/unlock flag passes the gate",
              preclaim(can_lock=False, dynamic_mpt=True,
                       metadata_present=True,
                       current_mutable=LSMF_CAN_MUTATE_METADATA)
              == ("tesSUCCESS", "ok")))
    add(check("preclaim_can_lock_gate_precedes_issuer",
              "can-lock gate reported before issuer mismatch",
              preclaim(can_lock=False, issuer_matches=False)[1]
              == "can_lock_gate_no_features"))
    add(check("preclaim_issuer_mismatch_denied",
              "sfIssuer != sfAccount -> tecNO_PERMISSION",
              preclaim(issuer_matches=False)
              == ("tecNO_PERMISSION", "issuer_mismatch")))
    add(check("preclaim_holder_account_absent_no_dst",
              "holder account absent -> tecNO_DST",
              preclaim(holder_present=True, holder_account_exists=False)
              == ("tecNO_DST", "holder_account_absent")))
    add(check("preclaim_holder_mptoken_absent_not_found",
              "holder MPToken absent -> tecOBJECT_NOT_FOUND",
              preclaim(holder_present=True, mptoken_exists=False)
              == ("tecOBJECT_NOT_FOUND", "holder_mptoken_absent")))
    add(check("preclaim_domain_without_require_auth_denied",
              "domain set without lsfMPTRequireAuth -> tecNO_PERMISSION",
              preclaim(domain="nonzero", require_auth=False)
              == ("tecNO_PERMISSION", "domain_without_require_auth")))
    add(check("preclaim_domain_nonzero_absent_not_found",
              "nonzero domain entry absent -> tecOBJECT_NOT_FOUND",
              preclaim(domain="nonzero", domain_exists=False)
              == ("tecOBJECT_NOT_FOUND", "domain_absent")))
    add(check("preclaim_domain_zero_skips_existence",
              "zero domain (clearing) needs no domain entry",
              preclaim(domain="zero", domain_exists=False)
              == ("tesSUCCESS", "ok")))
    add(check("preclaim_mutable_without_can_mutate_denied",
              "set-CanLock without lsmfMPTCanMutateCanLock "
              "-> tecNO_PERMISSION",
              preclaim(mutable_flags=0x0001, current_mutable=0)
              == ("tecNO_PERMISSION", "mutable_not_permitted")))
    add(check("preclaim_mutable_with_can_mutate_passes",
              "set-CanLock with its can-mutate bit passes; clear of a "
              "different capability without its bit is denied",
              preclaim(mutable_flags=0x0001, current_mutable=0x0002)
              == ("tesSUCCESS", "ok")
              and preclaim(mutable_flags=0x0001 | 0x0008,
                           current_mutable=0x0002)[1]
              == "mutable_not_permitted"))
    add(check("preclaim_metadata_without_can_mutate_denied",
              "metadata present without lsmfMPTCanMutateMetadata "
              "-> tecNO_PERMISSION",
              preclaim(metadata_present=True, current_mutable=0)
              == ("tecNO_PERMISSION", "metadata_not_mutable")))
    add(check("preclaim_fee_nonzero_without_can_transfer_denied",
              "nonzero fee without lsfMPTCanTransfer denied before "
              "fee-mutability check",
              preclaim(transfer_fee=1, can_transfer=False,
                       current_mutable=0)
              == ("tecNO_PERMISSION", "fee_without_can_transfer")))
    add(check("preclaim_fee_zero_still_needs_can_mutate_fee",
              "fee zero needs lsmfMPTCanMutateTransferFee; with it, "
              "and no CanTransfer, passes",
              preclaim(transfer_fee=0, can_transfer=False,
                       current_mutable=0)
              == ("tecNO_PERMISSION", "fee_not_mutable")
              and preclaim(transfer_fee=0, can_transfer=False,
                           current_mutable=LSMF_CAN_MUTATE_TRANSFER_FEE)
              == ("tesSUCCESS", "ok")))

    # doApply, source order.
    add(check("apply_target_absent_tec_internal",
              "peeked target absent -> tecINTERNAL, no effects",
              do_apply(target_exists=False) == ("tecINTERNAL", ())))
    add(check("apply_lock_issuance_sets_locked_bit",
              "lock on issuance sets lsfMPTLocked in sfFlags",
              do_apply(flags=TF_MPT_LOCK,
                       flags_in=LSF_MPT_CAN_LOCK)[1]
              == ("target_issuance",
                  "flags_0x00000002_to_0x00000003", "update_entry")))
    add(check("apply_unlock_holder_clears_locked_bit",
              "unlock with holder targets MPToken and clears "
              "lsfMPTLocked",
              do_apply(holder_present=True, flags=TF_MPT_UNLOCK,
                       flags_in=LSF_MPT_LOCKED)[1]
              == ("target_mptoken",
                  "flags_0x00000001_to_0x00000000", "update_entry")))
    add(check("apply_mutable_set_clear_rewrites_flag_bits",
              "set-CanEscrow sets bit 0x08, clear-CanTrade clears "
              "bit 0x10 in sfFlags",
              "flags_0x00000010_to_0x00000008" in do_apply(
                  flags_in=0x10,
                  mutable_flags=0x0010 | 0x0080)[1]))
    add(check("apply_clear_can_transfer_removes_fee_field",
              "clear-CanTransfer clears bit 0x20 and removes "
              "sfTransferFee field",
              do_apply(flags_in=LSF_MPT_CAN_TRANSFER,
                       mutable_flags=TMF_CLEAR_CAN_TRANSFER)[1]
              == ("target_issuance", "remove_transfer_fee_field",
                  "flags_0x00000020_to_0x00000000", "update_entry")))
    add(check("apply_transfer_fee_zero_removes_nonzero_sets",
              "fee zero removes field, fee nonzero sets U16 value",
              "remove_transfer_fee_field" in do_apply(transfer_fee=0)[1]
              and "set_transfer_fee_250" in do_apply(transfer_fee=250)[1]))
    add(check("apply_metadata_empty_removes_nonempty_sets",
              "empty metadata removes field, non-empty sets VL field",
              "remove_metadata_field" in do_apply(metadata="")[1]
              and "set_metadata" in do_apply(metadata="x")[1]))
    add(check("apply_domain_nonzero_sets_zero_removes",
              "nonzero domain sets sfDomainID, zero removes it when "
              "present and is a no-op when absent",
              "set_domain_id" in do_apply(domain="nonzero")[1]
              and "remove_domain_id_field" in do_apply(
                  domain="zero", domain_present_on_entry=True)[1]
              and "domain_absent_noop" in do_apply(domain="zero")[1]))
    add(check("apply_no_change_still_updates_entry",
              "unchanged flags: no sfFlags write, entry still updated, "
              "tesSUCCESS",
              do_apply() == ("tesSUCCESS",
                             ("target_issuance", "flags_unchanged",
                              "update_entry"))))

    # Full flow and negative space.
    add(check("flow_preclaim_failure_no_effects",
              "preclaim tecNO_PERMISSION propagates, doApply never runs",
              apply_flow(flags=TF_MPT_LOCK, issuer_matches=False)
              == ("tecNO_PERMISSION", ())))
    success_effects = do_apply(flags=TF_MPT_LOCK, flags_in=LSF_MPT_CAN_LOCK,
                               metadata="x", transfer_fee=10)[1]
    add(check("never_creates_or_erases_entries",
              "success effects contain no creation or erase",
              not any("create" in e or "erase" in e
                      for e in success_effects)))
    add(check("never_changes_amounts_or_owner_count",
              "success effects touch no amount field and no owner count",
              not any("amount" in e or "owner" in e
                      for e in success_effects)))

    return cases


def main():
    results = run_cases()
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    compact = json.dumps(results, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(compact.encode("utf-8")).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    sys.stdout.write(json.dumps(payload, sort_keys=True, indent=2) + "\n")
    if passed == total:
        sys.stderr.write(
            "HARNESS PASS: %d/%d cases passed\n" % (passed, total))
    else:
        sys.stderr.write(
            "HARNESS FAIL: %d/%d cases passed\n" % (passed, total))
    sys.stderr.write("digest: %s\n" % digest)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
