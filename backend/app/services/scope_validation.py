"""
Scope Validation Engine — Tencent Bug Bounty Program Rules

Validates targets, vulnerability classes, and severity against
Tencent's bug bounty program scope and exclusion rules.

TENCENT-001 Program Rules:
- In-scope assets: *.tencent.com, *.qq.com, *.wechat.com, *.weixin.qq.com
- Excluded vuln classes: DoS, self-XSS, rate limiting issues, social engineering
- Max severity caps per class
- Payment logic class NOT excluded (confirmed in scope)
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional
from datetime import datetime

from app.core.logging import get_logger

logger = get_logger("services.scope_validation")


class AssetType(Enum):
    """Asset types in scope."""
    WEB = "web"
    API = "api"
    MOBILE = "mobile"
    DESKTOP = "desktop"
    IOT = "iot"
    OTHER = "other"


class VulnClass(Enum):
    """Vulnerability classes with Tencent-specific handling."""
    # In-scope classes
    SQL_INJECTION = "sql_injection"
    AUTH_BYPASS = "auth_bypass"
    IDOR = "idor"
    RCE = "rce"
    SSRF = "ssrf"
    XXE = "xxe"
    DESERIALIZATION = "deserialization"
    PATH_TRAVERSAL = "path_traversal"
    FILE_UPLOAD = "file_upload"
    BUSINESS_LOGIC = "business_logic"
    PAYMENT_LOGIC = "payment_logic"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    INFO_DISCLOSURE = "info_disclosure"
    XSS_REFLECTED = "xss_reflected"
    XSS_STORED = "xss_stored"
    XSS_DOM = "xss_dom"
    CSRF = "csrf"
    CORS_MISCONFIG = "cors_misconfig"
    OPEN_REDIRECT = "open_redirect"
    SUBDOMAIN_TAKEOVER = "subdomain_takeover"
    TEMPLATE_INJECTION = "template_injection"
    PROTOTYPE_POLLUTION = "prototype_pollution"

    # Excluded classes (per Tencent program rules)
    DOS = "dos"
    SELF_XSS = "self_xss"
    RATE_LIMITING = "rate_limiting"
    SOCIAL_ENGINEERING = "social_engineering"
    PHISHING = "phishing"
    CLICKJACKING = "clickjacking"
    TABNABBING = "tabnabbing"
    CONTENT_SPOOFING = "content_spoofing"
    MISSING_SECURITY_HEADERS = "missing_security_headers"
    COOKIE_FLAGS = "cookie_flags"
    INFORMATION_DISCLOSURE_LOW = "information_disclosure_low"
    VERSION_DISCLOSURE = "version_disclosure"
    DIRECTORY_LISTING = "directory_listing"
    ERROR_MESSAGES = "error_messages"
    BANNER_DISCLOSURE = "banner_disclosure"


class Severity(Enum):
    """CVSS-style severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class ScopeRule:
    """Single scope rule."""
    pattern: str  # Regex pattern
    asset_type: AssetType
    in_scope: bool = True
    description: str = ""


@dataclass
class VulnClassRule:
    """Vulnerability class rule with severity cap."""
    vuln_class: VulnClass
    in_scope: bool = True
    max_severity: Severity = Severity.CRITICAL
    requires_poc: bool = True
    min_impact_description: str = ""
    excluded_conditions: list[str] = field(default_factory=list)


@dataclass
class ValidationResult:
    """Result of scope validation."""
    valid: bool
    asset_valid: bool
    vuln_class_valid: bool
    severity_valid: bool
    asset_matched: Optional[str] = None
    vuln_class_matched: Optional[VulnClass] = None
    max_allowed_severity: Optional[Severity] = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class ScopeValidationEngine:
    """
    Tencent Bug Bounty Program Scope Validation Engine.

    Validates:
    1. Target asset is in scope (domain/subdomain matching)
    2. Vulnerability class is in scope (not excluded)
    3. Claimed severity doesn't exceed class cap
    4. Required evidence (PoC) is present for the class
    """

    # Tencent in-scope domains (from program scope)
    TENCENT_IN_SCOPE_PATTERNS = [
        r"^.*\.tencent\.com$",
        r"^.*\.qq\.com$",
        r"^.*\.wechat\.com$",
        r"^.*\.weixin\.qq\.com$",
        r"^tencent\.com$",
        r"^qq\.com$",
        r"^wechat\.com$",
    ]

    # Explicitly out-of-scope domains
    TENCENT_OUT_OF_SCOPE_PATTERNS = [
        r"^(.*\.)?test\.tencent\.com$",
        r"^(.*\.)?staging\.tencent\.com$",
        r"^(.*\.)?dev\.tencent\.com$",
        r"^(.*\.)?internal\.tencent\.com$",
        r"^(.*\.)?corp\.tencent\.com$",
        r"^(.*\.)?qa\.tencent\.com$",
    ]

    def __init__(self):
        self._asset_rules: list[ScopeRule] = []
        self._vuln_rules: dict[VulnClass, VulnClassRule] = {}
        self._initialize_default_rules()

    def _initialize_default_rules(self) -> None:
        """Initialize default Tencent program rules."""

        # Asset scope rules
        for pattern in self.TENCENT_IN_SCOPE_PATTERNS:
            self._asset_rules.append(ScopeRule(
                pattern=pattern,
                asset_type=AssetType.WEB,
                in_scope=True,
                description="Tencent primary domains",
            ))

        for pattern in self.TENCENT_OUT_OF_SCOPE_PATTERNS:
            self._asset_rules.append(ScopeRule(
                pattern=pattern,
                asset_type=AssetType.WEB,
                in_scope=False,
                description="Tencent test/staging/internal environments",
            ))

        # Vulnerability class rules (Tencent-specific)
        vuln_rules = {
            # In-scope critical/high classes
            VulnClass.SQL_INJECTION: VulnClassRule(
                vuln_class=VulnClass.SQL_INJECTION,
                in_scope=True,
                max_severity=Severity.CRITICAL,
                requires_poc=True,
                min_impact_description="Data extraction or modification",
            ),
            VulnClass.AUTH_BYPASS: VulnClassRule(
                vuln_class=VulnClass.AUTH_BYPASS,
                in_scope=True,
                max_severity=Severity.CRITICAL,
                requires_poc=True,
                min_impact_description="Account takeover or privilege escalation",
            ),
            VulnClass.IDOR: VulnClassRule(
                vuln_class=VulnClass.IDOR,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Unauthorized data access",
            ),
            VulnClass.RCE: VulnClassRule(
                vuln_class=VulnClass.RCE,
                in_scope=True,
                max_severity=Severity.CRITICAL,
                requires_poc=True,
                min_impact_description="Remote code execution",
            ),
            VulnClass.SSRF: VulnClassRule(
                vuln_class=VulnClass.SSRF,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Internal service access or cloud metadata",
            ),
            VulnClass.XXE: VulnClassRule(
                vuln_class=VulnClass.XXE,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="File read or SSRF via XXE",
            ),
            VulnClass.DESERIALIZATION: VulnClassRule(
                vuln_class=VulnClass.DESERIALIZATION,
                in_scope=True,
                max_severity=Severity.CRITICAL,
                requires_poc=True,
                min_impact_description="RCE or auth bypass via deserialization",
            ),
            VulnClass.PATH_TRAVERSAL: VulnClassRule(
                vuln_class=VulnClass.PATH_TRAVERSAL,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Arbitrary file read/write",
            ),
            VulnClass.FILE_UPLOAD: VulnClassRule(
                vuln_class=VulnClass.FILE_UPLOAD,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="RCE via malicious file upload",
            ),
            VulnClass.BUSINESS_LOGIC: VulnClassRule(
                vuln_class=VulnClass.BUSINESS_LOGIC,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Financial loss or privilege escalation",
            ),
            VulnClass.PAYMENT_LOGIC: VulnClassRule(
                vuln_class=VulnClass.PAYMENT_LOGIC,
                in_scope=True,
                max_severity=Severity.CRITICAL,  # CONFIRMED in scope per ExpressVPN bounty
                requires_poc=True,
                min_impact_description="Payment bypass, price manipulation, currency confusion",
            ),
            VulnClass.PRIVILEGE_ESCALATION: VulnClassRule(
                vuln_class=VulnClass.PRIVILEGE_ESCALATION,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Horizontal or vertical privilege escalation",
            ),
            VulnClass.INFO_DISCLOSURE: VulnClassRule(
                vuln_class=VulnClass.INFO_DISCLOSURE,
                in_scope=True,
                max_severity=Severity.MEDIUM,
                requires_poc=True,
                min_impact_description="PII, credentials, or sensitive config exposure",
            ),
            VulnClass.XSS_REFLECTED: VulnClassRule(
                vuln_class=VulnClass.XSS_REFLECTED,
                in_scope=True,
                max_severity=Severity.MEDIUM,
                requires_poc=True,
                min_impact_description="Account takeover via reflected XSS",
            ),
            VulnClass.XSS_STORED: VulnClassRule(
                vuln_class=VulnClass.XSS_STORED,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Persistent XSS affecting multiple users",
            ),
            VulnClass.XSS_DOM: VulnClassRule(
                vuln_class=VulnClass.XSS_DOM,
                in_scope=True,
                max_severity=Severity.MEDIUM,
                requires_poc=True,
                min_impact_description="DOM-based XSS with exploit chain",
            ),
            VulnClass.CSRF: VulnClassRule(
                vuln_class=VulnClass.CSRF,
                in_scope=True,
                max_severity=Severity.MEDIUM,
                requires_poc=True,
                min_impact_description="State-changing action without user consent",
            ),
            VulnClass.CORS_MISCONFIG: VulnClassRule(
                vuln_class=VulnClass.CORS_MISCONFIG,
                in_scope=True,
                max_severity=Severity.MEDIUM,
                requires_poc=True,
                min_impact_description="Credentialed cross-origin data access",
            ),
            VulnClass.OPEN_REDIRECT: VulnClassRule(
                vuln_class=VulnClass.OPEN_REDIRECT,
                in_scope=True,
                max_severity=Severity.LOW,
                requires_poc=True,
                min_impact_description="Phishing vector with OAuth/SAML",
            ),
            VulnClass.SUBDOMAIN_TAKEOVER: VulnClassRule(
                vuln_class=VulnClass.SUBDOMAIN_TAKEOVER,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="Full control of subdomain",
            ),
            VulnClass.TEMPLATE_INJECTION: VulnClassRule(
                vuln_class=VulnClass.TEMPLATE_INJECTION,
                in_scope=True,
                max_severity=Severity.CRITICAL,
                requires_poc=True,
                min_impact_description="RCE via template injection (SSTI)",
            ),
            VulnClass.PROTOTYPE_POLLUTION: VulnClassRule(
                vuln_class=VulnClass.PROTOTYPE_POLLUTION,
                in_scope=True,
                max_severity=Severity.HIGH,
                requires_poc=True,
                min_impact_description="RCE or auth bypass via prototype pollution",
            ),

            # Excluded classes (per Tencent program rules)
            VulnClass.DOS: VulnClassRule(
                vuln_class=VulnClass.DOS,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["All DoS/load testing excluded"],
            ),
            VulnClass.SELF_XSS: VulnClassRule(
                vuln_class=VulnClass.SELF_XSS,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Self-XSS requires social engineering"],
            ),
            VulnClass.RATE_LIMITING: VulnClassRule(
                vuln_class=VulnClass.RATE_LIMITING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Rate limiting bypass without impact excluded"],
            ),
            VulnClass.SOCIAL_ENGINEERING: VulnClassRule(
                vuln_class=VulnClass.SOCIAL_ENGINEERING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["All social engineering excluded"],
            ),
            VulnClass.PHISHING: VulnClassRule(
                vuln_class=VulnClass.PHISHING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Phishing campaigns excluded"],
            ),
            VulnClass.CLICKJACKING: VulnClassRule(
                vuln_class=VulnClass.CLICKJACKING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Clickjacking without sensitive action excluded"],
            ),
            VulnClass.TABNABBING: VulnClassRule(
                vuln_class=VulnClass.TABNABBING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Tabnabbing excluded"],
            ),
            VulnClass.CONTENT_SPOOFING: VulnClassRule(
                vuln_class=VulnClass.CONTENT_SPOOFING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Content spoofing without impact excluded"],
            ),
            VulnClass.MISSING_SECURITY_HEADERS: VulnClassRule(
                vuln_class=VulnClass.MISSING_SECURITY_HEADERS,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Missing headers without exploit excluded"],
            ),
            VulnClass.COOKIE_FLAGS: VulnClassRule(
                vuln_class=VulnClass.COOKIE_FLAGS,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Missing HttpOnly/Secure without exploit excluded"],
            ),
            VulnClass.INFORMATION_DISCLOSURE_LOW: VulnClassRule(
                vuln_class=VulnClass.INFORMATION_DISCLOSURE_LOW,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
                excluded_conditions=["Version disclosure, directory listing, error messages"],
            ),
            VulnClass.VERSION_DISCLOSURE: VulnClassRule(
                vuln_class=VulnClass.VERSION_DISCLOSURE,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
            ),
            VulnClass.DIRECTORY_LISTING: VulnClassRule(
                vuln_class=VulnClass.DIRECTORY_LISTING,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
            ),
            VulnClass.ERROR_MESSAGES: VulnClassRule(
                vuln_class=VulnClass.ERROR_MESSAGES,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
            ),
            VulnClass.BANNER_DISCLOSURE: VulnClassRule(
                vuln_class=VulnClass.BANNER_DISCLOSURE,
                in_scope=False,
                max_severity=Severity.INFO,
                requires_poc=False,
            ),
        }

        for vuln_class, rule in vuln_rules.items():
            self._vuln_rules[vuln_class] = rule

    def validate_asset(self, url_or_domain: str) -> tuple[bool, Optional[str], list[str]]:
        """
        Validate if an asset (URL or domain) is in scope.

        Returns:
            (is_valid, matched_pattern, warnings)
        """
        # Extract domain from URL
        domain = self._extract_domain(url_or_domain)
        warnings = []

        # Check out-of-scope first (explicit exclusions)
        for rule in self._asset_rules:
            if not rule.in_scope:
                if re.match(rule.pattern, domain, re.IGNORECASE):
                    return False, rule.pattern, [f"Explicitly out of scope: {rule.description}"]

        # Check in-scope patterns
        for rule in self._asset_rules:
            if rule.in_scope:
                if re.match(rule.pattern, domain, re.IGNORECASE):
                    return True, rule.pattern, warnings

        return False, None, [f"Domain '{domain}' not in Tencent in-scope patterns"]

    def _compare_severity(self, severity1: Severity, severity2: Severity) -> int:
        """Compare two severities. Returns -1 if s1 < s2, 0 if equal, 1 if s1 > s2."""
        severity_order = {
            Severity.INFO: 0,
            Severity.LOW: 1,
            Severity.MEDIUM: 2,
            Severity.HIGH: 3,
            Severity.CRITICAL: 4,
        }
        return (severity_order[severity1] > severity_order[severity2]) - (severity_order[severity1] < severity_order[severity2])

    def _extract_domain(self, url_or_domain: str) -> str:
        """Extract domain from URL or return domain as-is."""
        # Remove protocol
        domain = re.sub(r"^https?://", "", url_or_domain, flags=re.IGNORECASE)
        # Remove path, query, fragment
        domain = domain.split("/")[0].split("?")[0].split("#")[0]
        # Remove port
        domain = domain.split(":")[0]
        # Remove www prefix for matching
        domain = domain.lower().strip()
        if domain.startswith("www."):
            domain = domain[4:]
        return domain

    def validate_vuln_class(
        self,
        vuln_class: VulnClass,
        claimed_severity: Severity,
        has_poc: bool = True,
        impact_description: str = "",
    ) -> tuple[bool, Optional[Severity], list[str], list[str]]:
        """
        Validate vulnerability class and severity.

        Returns:
            (is_valid, max_allowed_severity, errors, warnings)
        """
        rule = self._vuln_rules.get(vuln_class)
        if not rule:
            return False, None, [f"Unknown vulnerability class: {vuln_class.value}"], []

        if not rule.in_scope:
            return False, None, [f"Vulnerability class '{vuln_class.value}' is excluded from Tencent program"], []

        errors = []
        warnings = []

        # Check severity cap
        if self._compare_severity(claimed_severity, rule.max_severity) > 0:
            errors.append(
                f"Claimed severity {claimed_severity.value} exceeds maximum "
                f"allowed {rule.max_severity.value} for {vuln_class.value}"
            )

        # Check PoC requirement
        if rule.requires_poc and not has_poc:
            errors.append(f"Proof of concept required for {vuln_class.value}")

        # Check impact description
        if rule.min_impact_description and not impact_description:
            warnings.append(f"Impact description recommended: {rule.min_impact_description}")

        return len(errors) == 0, rule.max_severity, errors, warnings

    def validate_finding(
        self,
        asset: str,
        vuln_class: VulnClass,
        claimed_severity: Severity,
        has_poc: bool = True,
        impact_description: str = "",
    ) -> ValidationResult:
        """
        Full validation of a bug bounty finding against Tencent scope.

        Args:
            asset: Target URL or domain
            vuln_class: Vulnerability class
            claimed_severity: Claimed severity level
            has_poc: Whether PoC is provided
            impact_description: Description of business impact

        Returns:
            ValidationResult with detailed validation status
        """
        asset_valid, asset_matched, asset_warnings = self.validate_asset(asset)
        vuln_valid, max_severity, vuln_errors, vuln_warnings = self.validate_vuln_class(
            vuln_class, claimed_severity, has_poc, impact_description
        )

        # Severity validation
        severity_valid = True
        if vuln_valid and max_severity:
            if self._compare_severity(claimed_severity, max_severity) > 0:
                severity_valid = False

        all_errors = []
        all_warnings = asset_warnings + vuln_warnings

        if not asset_valid:
            all_errors.append(f"Asset out of scope: {asset}")
        if not vuln_valid:
            all_errors.extend(vuln_errors)
        if not severity_valid:
            all_errors.append(
                f"Severity {claimed_severity.value} exceeds cap {max_severity.value} for {vuln_class.value}"
            )

        return ValidationResult(
            valid=asset_valid and vuln_valid and severity_valid,
            asset_valid=asset_valid,
            vuln_class_valid=vuln_valid,
            severity_valid=severity_valid,
            asset_matched=asset_matched,
            vuln_class_matched=vuln_class if vuln_valid else None,
            max_allowed_severity=max_severity,
            errors=all_errors,
            warnings=all_warnings,
            metadata={
                "asset": asset,
                "vuln_class": vuln_class.value,
                "claimed_severity": claimed_severity.value,
                "has_poc": has_poc,
                "validated_at": datetime.utcnow().isoformat(),
            },
        )

    def get_in_scope_classes(self) -> list[VulnClass]:
        """Get all in-scope vulnerability classes."""
        return [vc for vc, rule in self._vuln_rules.items() if rule.in_scope]

    def get_excluded_classes(self) -> list[VulnClass]:
        """Get all excluded vulnerability classes."""
        return [vc for vc, rule in self._vuln_rules.items() if not rule.in_scope]

    def get_class_rule(self, vuln_class: VulnClass) -> Optional[VulnClassRule]:
        """Get rule for a specific vulnerability class."""
        return self._vuln_rules.get(vuln_class)

    def add_custom_asset_rule(self, pattern: str, asset_type: AssetType, in_scope: bool, description: str) -> None:
        """Add custom asset scope rule."""
        self._asset_rules.append(ScopeRule(
            pattern=pattern,
            asset_type=asset_type,
            in_scope=in_scope,
            description=description,
        ))

    def add_custom_vuln_rule(self, rule: VulnClassRule) -> None:
        """Add or override vulnerability class rule."""
        self._vuln_rules[rule.vuln_class] = rule


# Global instance for easy access
_scope_engine: Optional[ScopeValidationEngine] = None


def get_scope_engine() -> ScopeValidationEngine:
    """Get or create global scope validation engine."""
    global _scope_engine
    if _scope_engine is None:
        _scope_engine = ScopeValidationEngine()
    return _scope_engine