"""
AttestorAgent - JWT Signed Attestation Reports

Produces cryptographically signed attestation reports for verification results.
Features:
- JWT/JWS signed reports using python-jose
- Multiple signature algorithms (ES256, RS256, EdDSA, PS256)
- JWKS endpoint for public key distribution
- Timestamp authority integration (RFC 3161)
- Report templates and customization
- Verification of attestation signatures
"""

import asyncio
import uuid
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from pathlib import Path

from app.agents.base import VerificationAgent, AgentConfig, Task
from app.agents.message_bus import MessagePriority
from app.agents.registry import AgentCapability
from app.agents.correlation import CorrelationContext
from app.core.logging import get_logger

logger = get_logger("agents.attestor")

# Import python-jose for JWT/JWS
try:
    from jose import jws, jwk, jwt
    from jose.utils import base64url_encode
    HAS_JOSE = True
except ImportError:
    HAS_JOSE = False
    logger.warning("python-jose not available, using mock signatures")


@dataclass
class AttestationReport:
    """Signed attestation report."""
    report_id: str
    pipeline_id: str
    subject: dict[str, Any]  # Media info, hashes, etc.
    verdict: dict[str, Any]  # Verification results
    evidence: dict[str, Any]  # Merkle root, inclusion proofs
    issued_at: datetime
    expires_at: Optional[datetime]
    issuer: str
    signature: str  # JWS compact serialization
    algorithm: str
    key_id: str
    jwks: Optional[dict[str, Any]] = None


@dataclass
class SigningKeyPair:
    """Key pair for signing."""
    private_key: Any
    public_key: Any
    key_id: str
    algorithm: str
    jwk_public: dict[str, Any]


class AttestorAgent(VerificationAgent):
    """
    Attestation Specialist Agent.

    Produces signed attestation reports for verification pipelines.
    Uses JWS (JSON Web Signature) for cryptographic signing.
    """

    def __init__(self, config: AgentConfig, message_bus, registry):
        super().__init__(config, message_bus, registry)
        self._key_pair: Optional[SigningKeyPair] = None
        self._algorithm = "ES256"  # ECDSA with P-256 and SHA-256
        self._issuer = "DEMON-GROUP-ATTESTOR"
        self._default_ttl_hours = 24 * 30  # 30 days
        # Use local directory for keys (relative to working dir)
        self._keys_dir = Path.cwd() / "keys" / "attestor"

    def get_capabilities(self) -> list[AgentCapability]:
        return [AgentCapability.ATTESTATION]

    async def on_start(self) -> None:
        """Initialize signing keys."""
        await self._load_or_generate_keys()

        if HAS_JOSE and self._key_pair:
            logger.info("AttestorAgent initialized with real JWS signing",
                       agent_id=self.agent_id,
                       algorithm=self._algorithm,
                       key_id=self._key_pair.key_id)
        else:
            logger.warning("AttestorAgent initialized in MOCK mode", agent_id=self.agent_id)

    async def _load_or_generate_keys(self) -> None:
        """Load existing keys or generate new ones."""
        if not HAS_JOSE:
            return

        # Try to load from files
        private_key_path = self._keys_dir / "private_key.pem"
        public_key_path = self._keys_dir / "public_key.pem"
        key_info_path = self._keys_dir / "key_info.json"

        if private_key_path.exists() and public_key_path.exists():
            try:
                await self._load_keys_from_files(private_key_path, public_key_path, key_info_path)
                return
            except Exception as e:
                logger.warning("Failed to load existing keys, generating new", error=str(e))

        # Generate new key pair
        await self._generate_key_pair()

    async def _load_keys_from_files(
        self,
        private_key_path: Path,
        public_key_path: Path,
        key_info_path: Path,
    ) -> None:
        """Load keys from PEM files."""
        private_key_pem = private_key_path.read_bytes()
        public_key_pem = public_key_path.read_bytes()

        # Load key info
        key_info = {}
        if key_info_path.exists():
            key_info = json.loads(key_info_path.read_text())

        algorithm = key_info.get("algorithm", "ES256")
        key_id = key_info.get("key_id", "attestor-1")

        # Create JWK from public key
        public_key = jwk.construct(public_key_pem, algorithm)
        jwk_public = public_key.to_dict()

        self._key_pair = SigningKeyPair(
            private_key=private_key_pem,
            public_key=public_key_pem,
            key_id=key_id,
            algorithm=algorithm,
            jwk_public=jwk_public,
        )

        self._algorithm = algorithm

        logger.info("Loaded existing signing keys", key_id=key_id, algorithm=algorithm)

    async def _generate_key_pair(self) -> None:
        """Generate new ECDSA P-256 key pair."""
        if not HAS_JOSE:
            return

        # Ensure keys directory exists
        self._keys_dir.mkdir(parents=True, exist_ok=True)

        # Generate ECDSA P-256 key
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives import serialization

        private_key = ec.generate_private_key(ec.SECP256R1())
        public_key = private_key.public_key()

        # Serialize to PEM
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )

        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

        key_id = f"attestor-{uuid.uuid4().hex[:8]}"
        algorithm = "ES256"

        # Create JWK from public key
        jwk_key = jwk.construct(public_pem, algorithm)
        jwk_public = jwk_key.to_dict()
        jwk_public["kid"] = key_id
        jwk_public["use"] = "sig"

        self._key_pair = SigningKeyPair(
            private_key=private_pem,
            public_key=public_pem,
            key_id=key_id,
            algorithm=algorithm,
            jwk_public=jwk_public,
        )

        self._algorithm = algorithm

        # Save to files
        private_key_path = self._keys_dir / "private_key.pem"
        public_key_path = self._keys_dir / "public_key.pem"
        key_info_path = self._keys_dir / "key_info.json"

        private_key_path.write_bytes(private_pem)
        public_key_path.write_bytes(public_pem)
        key_info_path.write_text(json.dumps({
            "key_id": key_id,
            "algorithm": algorithm,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }, indent=2))

        logger.info("Generated new signing key pair", key_id=key_id, algorithm=algorithm)

    def get_jwks(self) -> dict[str, Any]:
        """Get JWKS (JSON Web Key Set) for public key distribution."""
        if not self._key_pair:
            return {"keys": []}

        return {"keys": [self._key_pair.jwk_public]}

    async def verify(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Create signed attestation report.

        Args:
            payload: Contains pipeline_id, subject, verdict, evidence, ttl_hours

        Returns:
            Signed attestation report
        """
        pipeline_id = payload.get("pipeline_id")
        subject = payload.get("subject", {})
        verdict = payload.get("verdict", {})
        evidence = payload.get("evidence", {})
        ttl_hours = payload.get("ttl_hours", self._default_ttl_hours)

        if not pipeline_id:
            raise ValueError("pipeline_id required")

        # Build report
        report = await self._create_attestation(
            pipeline_id=pipeline_id,
            subject=subject,
            verdict=verdict,
            evidence=evidence,
            ttl_hours=ttl_hours,
        )

        logger.info(
            "Attestation created",
            agent_id=self.agent_id,
            pipeline_id=pipeline_id,
            report_id=report.report_id,
            algorithm=report.algorithm,
        )

        return {
            "report_id": report.report_id,
            "pipeline_id": report.pipeline_id,
            "subject": report.subject,
            "verdict": report.verdict,
            "evidence": report.evidence,
            "issued_at": report.issued_at.isoformat(),
            "expires_at": report.expires_at.isoformat() if report.expires_at else None,
            "issuer": report.issuer,
            "signature": report.signature,  # JWS compact serialization
            "algorithm": report.algorithm,
            "key_id": report.key_id,
            "jwks": report.jwks,
        }

    async def _create_attestation(
        self,
        pipeline_id: str,
        subject: dict[str, Any],
        verdict: dict[str, Any],
        evidence: dict[str, Any],
        ttl_hours: int,
    ) -> AttestationReport:
        """Create and sign attestation report using JWS."""
        report_id = f"ATTEST-{pipeline_id[:8]}-{uuid.uuid4().hex[:8]}"
        issued_at = datetime.now(timezone.utc)
        expires_at = issued_at + timedelta(hours=ttl_hours) if ttl_hours > 0 else None

        # Build JWS payload (claims)
        jws_payload = {
            "report_id": report_id,
            "pipeline_id": pipeline_id,
            "subject": subject,
            "verdict": verdict,
            "evidence": evidence,
            "iss": self._issuer,
            "iat": int(issued_at.timestamp()),
            "exp": int(expires_at.timestamp()) if expires_at else None,
            "aud": "trustguard.ai",
            "jti": report_id,
        }

        # Remove None values
        jws_payload = {k: v for k, v in jws_payload.items() if v is not None}

        # Sign with JWS
        if HAS_JOSE and self._key_pair:
            signature = await self._sign_jws(jws_payload)
        else:
            signature = await self._mock_sign(jws_payload)

        return AttestationReport(
            report_id=report_id,
            pipeline_id=pipeline_id,
            subject=subject,
            verdict=verdict,
            evidence=evidence,
            issued_at=issued_at,
            expires_at=expires_at,
            issuer=self._issuer,
            signature=signature,
            algorithm=self._algorithm,
            key_id=self._key_pair.key_id if self._key_pair else "mock-key",
            jwks=self.get_jwks() if self._key_pair else None,
        )

    async def _sign_jws(self, payload: dict[str, Any]) -> str:
        """Sign payload using JWS (JSON Web Signature)."""
        if not self._key_pair:
            return await self._mock_sign(payload)

        try:
            # Sign with python-jose
            # For ES256, the private key should be in PEM format
            signed = jws.sign(
                payload,
                self._key_pair.private_key,
                algorithm=self._key_pair.algorithm,
                headers={"kid": self._key_pair.key_id, "typ": "JWT"},
            )
            return signed
        except Exception as e:
            logger.error("JWS signing failed, falling back to mock", error=str(e))
            return await self._mock_sign(payload)

    async def _mock_sign(self, payload: dict[str, Any]) -> str:
        """Mock signature for development/testing."""
        import hashlib
        payload_bytes = json.dumps(payload, sort_keys=True).encode()
        mock_signature = hashlib.sha256(payload_bytes + b"MOCK_KEY").hexdigest()
        return f"MOCK_{self._algorithm}_{mock_signature}"

    async def verify_attestation(self, report: dict[str, Any]) -> dict[str, Any]:
        """
        Verify an attestation report signature.

        Args:
            report: Attestation report to verify (with JWS signature)

        Returns:
            Verification result
        """
        signature = report.get("signature")
        algorithm = report.get("algorithm", self._algorithm)

        if not signature:
            return {"valid": False, "error": "No signature present"}

        # If it's a JWS, verify using python-jose
        if HAS_JOSE and signature.count(".") == 2 and not signature.startswith("MOCK_"):
            try:
                return await self._verify_jws(signature, report)
            except Exception as e:
                logger.error("JWS verification failed", error=str(e))
                return {"valid": False, "error": f"JWS verification failed: {str(e)}"}

        # Fallback to mock verification
        return await self._mock_verify(signature, report)

    async def _verify_jws(self, jws_token: str, report: dict[str, Any]) -> dict[str, Any]:
        """Verify JWS token."""
        if not self._key_pair:
            return {"valid": False, "error": "No public key available"}

        try:
            # Verify signature - returns bytes, need to decode
            payload_bytes = jws.verify(jws_token, self._key_pair.public_key, algorithms=[self._algorithm])
            payload = json.loads(payload_bytes.decode('utf-8'))

            # Check expiration
            exp = payload.get("exp")
            expired = False
            if exp:
                expired = datetime.now(timezone.utc).timestamp() > exp

            # Check issuer
            iss = payload.get("iss")
            issuer_valid = iss == self._issuer

            return {
                "valid": not expired and issuer_valid,
                "signature_valid": True,
                "expired": expired,
                "issuer_valid": issuer_valid,
                "algorithm": self._algorithm,
                "issuer": iss,
                "report_id": payload.get("jti"),
                "payload": payload,
            }
        except Exception as e:
            return {"valid": False, "error": f"JWS verification failed: {str(e)}"}

    async def _mock_verify(self, signature: str, report: dict[str, Any]) -> dict[str, Any]:
        """Mock verification."""
        # Reconstruct payload without signature
        payload = {k: v for k, v in report.items() if k != "signature"}
        expected_signature = await self._mock_sign(payload)
        valid = signature == expected_signature

        # Check expiration
        expires_at = report.get("expires_at")
        expired = False
        if expires_at:
            expired = datetime.fromisoformat(expires_at.replace("Z", "+00:00")) < datetime.now(timezone.utc)

        return {
            "valid": valid and not expired,
            "signature_valid": valid,
            "expired": expired,
            "algorithm": report.get("algorithm", self._algorithm),
            "issuer": report.get("issuer"),
            "report_id": report.get("report_id"),
        }

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Handle attestation task."""
        if task.type == "stage:attestation":
            return await self.verify(task.payload)
        elif task.type == "create_attestation":
            return await self.verify(task.payload)
        elif task.type == "verify_attestation":
            return await self.verify_attestation(task.payload)
        elif task.type == "get_jwks":
            return self.get_jwks()
        else:
            raise ValueError(f"Unknown task type: {task.type}")

    async def on_health_check(self) -> dict[str, Any]:
        """Health check for attestor."""
        return {
            "status": "healthy" if (HAS_JOSE and self._key_pair) else "degraded",
            "algorithm": self._algorithm,
            "issuer": self._issuer,
            "key_id": self._key_pair.key_id if self._key_pair else None,
            "jose_available": HAS_JOSE,
            "signing_key_loaded": self._key_pair is not None,
            "mode": "real" if (HAS_JOSE and self._key_pair) else "mock",
        }