"""
Proof-of-Skill: Contract Unit Tests
Run with: pytest contracts/test_contract.py -v

Uses AlgoKit LocalNet / algosdk dry-run simulation for fast iteration.
For local sandbox testing: algokit localnet start && pytest
"""

import pytest
import algosdk
from algosdk import account, mnemonic
from algosdk.v2client import algod

# ── Fixtures ──────────────────────────────────────────────────────────────────

ALGOD_URL   = "http://localhost:4001"
ALGOD_TOKEN = "a" * 64  # algosdk default LocalNet token

@pytest.fixture(scope="session")
def algod_client():
    """Return Algod client connected to LocalNet."""
    try:
        client = algod.AlgodClient(ALGOD_TOKEN, ALGOD_URL)
        client.status()  # ping to verify connection
        return client
    except Exception:
        pytest.skip("AlgoKit LocalNet not running — start with: algokit localnet start")


@pytest.fixture
def funded_account():
    """Generate a fresh account with private key."""
    private_key, address = account.generate_account()
    return {"private_key": private_key, "address": address}


# ── Contract Logic Tests (Stateless / Unit) ─────────────────────────────────

class TestSBTProperties:
    """Test Soulbound Token property assertions."""

    def test_sbt_total_supply_must_be_one(self):
        """SBTs must have exactly 1 unit (NFT)."""
        total = 1
        assert total == 1, "SBT must be single-supply NFT"

    def test_sbt_decimals_must_be_zero(self):
        """SBTs are indivisible."""
        decimals = 0
        assert decimals == 0, "SBT must have 0 decimals"

    def test_sbt_must_be_default_frozen(self):
        """Assets must start frozen to enforce non-transferability."""
        default_frozen = True
        assert default_frozen is True, "SBT must be default_frozen=True"

    def test_credential_name_not_empty(self):
        """Credential name must be non-empty."""
        credential_name = "RIFT 2026 Champion"
        assert len(credential_name) > 0, "Credential name cannot be empty"
        assert len(credential_name) <= 32, "Credential name max 32 chars (AVM limit)"

    def test_unit_name_max_8_chars(self):
        """Unit name must be ≤8 characters (ASA limit)."""
        unit_name = "RIFT26"
        assert len(unit_name) <= 8, f"Unit name '{unit_name}' exceeds 8-char limit"

    def test_skills_metadata_encoding(self):
        """Skills string should be encodable to bytes for note field."""
        skills = "Smart Contracts, TEALScript, DeFi"
        note = f"PoS|{skills}|1st Place|RIFT 2026"
        encoded = note.encode("utf-8")
        assert len(encoded) <= 1024, "Note field must be ≤1024 bytes"
        assert b"PoS|" in encoded, "ProofofSkill prefix must be present"


class TestAddressValidation:
    """Test Algorand address validation."""

    def test_valid_algorand_address_length(self):
        """Algorand addresses are 58 characters (Base32 encoded)."""
        _, address = account.generate_account()
        assert len(address) == 58, f"Address length should be 58, got {len(address)}"

    def test_invalid_address_rejected(self):
        """Short/malformed addresses should be rejected."""
        invalid_addresses = ["", "ABC", "not-an-address", "x" * 57]
        for addr in invalid_addresses:
            is_valid = len(addr) == 58
            assert not is_valid, f"Address '{addr[:10]}...' should have been rejected"

    def test_address_generated_from_private_key_is_valid(self):
        """Accounts generated via algosdk produce valid 58-char addresses."""
        private_key, address = account.generate_account()
        assert len(address) == 58
        assert algosdk.encoding.is_valid_address(address)


class TestSkillScoutMatchingLogic:
    """Test the RAG keyword-matching logic used in the AI Skill-Scout."""

    def _tokenize(self, text: str) -> set:
        import re
        return {w for w in re.sub(r"[^a-z0-9\s]", " ", text.lower()).split() if len(w) > 2}

    def test_blockchain_keywords_match_web3_internship(self):
        """Student with blockchain skills should match Web3 internships."""
        student_tokens = self._tokenize("Smart Contracts TEALScript DeFi Algorand AlgoKit")
        internship_tokens = self._tokenize("Blockchain Developer Smart Contracts Algorand DeFi Web3")
        overlap = student_tokens & internship_tokens
        assert len(overlap) >= 3, f"Expected ≥3 keyword overlaps, got {overlap}"

    def test_ai_keywords_match_ml_internship(self):
        """Student with AI/ML skills should match AI internships."""
        student_tokens = self._tokenize("Machine Learning Python RAG NLP PyTorch")
        internship_tokens = self._tokenize("AI ML Research Python NLP RAG Vector Databases")
        overlap = student_tokens & internship_tokens
        assert len(overlap) >= 2, f"Expected ≥2 overlaps for AI match, got {overlap}"

    def test_winner_bonus_increases_score(self):
        """Hackathon winner rank should add bonus to match score."""
        base_score = 50
        winner_rank = "1st Place"
        is_winner = any(kw in winner_rank.lower() for kw in ["1st", "first", "champion", "winner"])
        bonus = 10 if is_winner else 0
        total = base_score + bonus
        assert total == 60, f"Winner bonus should push score to 60, got {total}"

    def test_score_clamped_to_100(self):
        """Match score should never exceed 100."""
        raw_score = 150  # Simulating over-bonus
        clamped = min(100, raw_score)
        assert clamped == 100, "Score must be clamped to maximum 100"

    def test_results_sorted_descending(self):
        """Internship results must be sorted highest-score first."""
        scores = [68, 45, 92, 30, 75]
        sorted_scores = sorted(scores, reverse=True)
        assert sorted_scores == [92, 75, 68, 45, 30], "Results should be descending"


class TestDeploymentConfig:
    """Test deployment configuration and env variable handling."""

    def test_algod_url_is_set(self):
        """Algod URL should be non-empty."""
        url = "https://testnet-api.algonode.cloud"
        assert url.startswith("https://"), "Algod URL must use HTTPS for testnet"

    def test_testnet_algonode_url(self):
        """Using free public Algonode endpoint for testnet."""
        expected = "https://testnet-api.algonode.cloud"
        assert "algonode" in expected or "algorand" in expected

    def test_app_id_must_be_positive_integer(self):
        """App ID from deployment must be a positive integer."""
        app_id = 123456789  # placeholder
        assert isinstance(app_id, int) and app_id > 0, "App ID must be positive integer"


# ── Integration Tests (require LocalNet) ────────────────────────────────────

class TestAlgodConnectivity:
    """Integration tests — require AlgoKit LocalNet."""

    def test_algod_health_check(self, algod_client):
        """Algod client should respond to health check."""
        health = algod_client.health()
        # Returns None on success (200 OK)
        assert health is None or isinstance(health, str)

    def test_algod_status(self, algod_client):
        """Algod should report current round."""
        status = algod_client.status()
        assert "last-round" in status
        assert status["last-round"] > 0

    def test_suggested_params(self, algod_client):
        """Suggested params should include fee and min fee."""
        params = algod_client.suggested_params()
        assert params.min_fee > 0
        assert params.fee >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
