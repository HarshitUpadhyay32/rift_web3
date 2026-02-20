"""
Proof-of-Skill: Soulbound Token (SBT) Credential Smart Contract
Built with Algorand Python (ARC-4 / AlgoKit)
Author: RIFT 2026 Hackathon Team
"""

from algopy import (
    ARC4Contract,
    Asset,
    Global,
    GlobalState,
    LocalState,
    Txn,
    UInt64,
    arc4,
    gtxn,
    itxn,
    op,
    subroutine,
)


class CredentialContract(ARC4Contract):
    """
    Issues non-transferable Soulbound Token (SBT) credentials.

    SBT Pattern:
      - Asset freeze = True   (cannot be frozen by holder)
      - Asset clawback = issuer (issuer can revoke)
      - DefaultFrozen = True   (transfers blocked by default)
    """

    def __init__(self) -> None:
        # Global state
        self.issuer = GlobalState(arc4.Address)        # Authorized issuer (college admin)
        self.credential_count = GlobalState(UInt64)   # Total credentials minted

    @arc4.abimethod(create="require")
    def initialize(self, issuer_address: arc4.Address) -> None:
        """Bootstrap: called once on contract creation."""
        self.issuer.value = issuer_address
        self.credential_count.value = UInt64(0)

    @arc4.abimethod
    def mint_credential(
        self,
        recipient: arc4.Address,
        credential_name: arc4.String,     # e.g. "RIFT 2026 Winner"
        skill: arc4.String,               # e.g. "Smart Contracts, TEALScript"
        rank: arc4.String,                # e.g. "1st Place" or "Participant"
        event: arc4.String,               # e.g. "RIFT - PWIOI 2026"
        unit_name: arc4.String,           # e.g. "RIFT26"
    ) -> arc4.UInt64:
        """
        Mints a Soulbound Token credential NFT.
        ONLY callable by the authorized issuer.
        Returns the newly created Asset ID.
        """
        assert Txn.sender == self.issuer.value.native, "Only authorized issuer can mint"

        # Build ARC-3 metadata URL (can point to IPFS/HTTPS)
        # Format: #arc3 or #arc69 — here we use unit_name as shorthand
        metadata_hash = op.sha256(
            (credential_name.native + "|" + skill.native + "|" + rank.native).encode()
        )

        # Inner transaction: Create ASA (SBT)
        asset_txn = itxn.AssetConfig(
            total=1,                         # NFT: only 1 unit
            decimals=0,
            default_frozen=True,             # Frozen by default → non-transferable
            unit_name=unit_name.native,
            asset_name=credential_name.native,
            manager=Global.current_application_address,
            reserve=Global.current_application_address,
            freeze=Global.current_application_address,
            clawback=Global.current_application_address,  # Contract holds clawback
            note=(
                b"PoS|"
                + skill.native.encode()
                + b"|"
                + rank.native.encode()
                + b"|"
                + event.native.encode()
            ),
            metadata_hash=metadata_hash[:32],
            fee=Global.min_txn_fee,
        ).submit()

        # Opt-in the recipient to the asset (inner txn from contract)
        # NOTE: In practice the frontend must opt the user in first.
        # Here we record on global state for discovery.
        self.credential_count.value = self.credential_count.value + UInt64(1)

        # Transfer the SBT to the recipient via clawback (contract is clawback)
        itxn.AssetTransfer(
            xfer_asset=asset_txn.created_asset,
            asset_amount=1,
            asset_sender=Global.current_application_address,
            asset_receiver=recipient.native,
            fee=Global.min_txn_fee,
        ).submit()

        return arc4.UInt64(asset_txn.created_asset.id)

    @arc4.abimethod(readonly=True)
    def get_issuer(self) -> arc4.Address:
        """Return the authorized issuer address."""
        return self.issuer.value

    @arc4.abimethod(readonly=True)
    def get_credential_count(self) -> arc4.UInt64:
        """Return total credentials minted."""
        return arc4.UInt64(self.credential_count.value)

    @arc4.abimethod
    def revoke_credential(
        self,
        asset_id: arc4.UInt64,
        holder: arc4.Address,
    ) -> None:
        """
        Revoke (clawback) a credential from a holder.
        ONLY callable by the authorized issuer.
        """
        assert Txn.sender == self.issuer.value.native, "Only issuer can revoke"

        # Clawback the SBT back to contract address (effectively burns it)
        itxn.AssetTransfer(
            xfer_asset=Asset(asset_id.native),
            asset_amount=1,
            asset_sender=holder.native,
            asset_receiver=Global.current_application_address,
            fee=Global.min_txn_fee,
        ).submit()

    @arc4.abimethod
    def transfer_issuer(self, new_issuer: arc4.Address) -> None:
        """Transfer issuer role to a new address. Only current issuer can call."""
        assert Txn.sender == self.issuer.value.native, "Only current issuer can transfer role"
        self.issuer.value = new_issuer
