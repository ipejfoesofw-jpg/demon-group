#!/usr/bin/env python3
"""
Script to populate the HR System with:
1. Company Skill Registry (CompanySkill) - core skills for DEMON GROUP
2. Skill Recommendations - for existing employees based on roles
3. Recruitment Proposals - for identified capability gaps
4. Finance Records - initial budget allocations
"""

import asyncio
from datetime import datetime, timezone, timedelta
from uuid import UUID, uuid4
from decimal import Decimal

from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    CompanyDepartment,
    Employee,
    CompanySkill,
    SkillRecommendation,
    RecruitmentProposal,
    CompanyFinance,
    SkillType,
    EmploymentType,
    EmployeeStatus,
    CompanyStatus,
)
from app.services.hr_service import HRService


async def get_demon_group_company(hr_service: HRService) -> Company:
    """Get DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if not company:
        raise ValueError("DEMON GROUP company not found")
    return company


async def get_all_employees(hr_service: HRService, company_id: UUID) -> list[Employee]:
    """Get all employees."""
    return await hr_service.list_employees(company_id, limit=100)


async def get_all_departments(hr_service: HRService, company_id: UUID) -> list[CompanyDepartment]:
    """Get all departments."""
    return await hr_service.get_department_tree(company_id)


async def create_core_skills(hr_service: HRService, company_id: UUID) -> dict[str, CompanySkill]:
    """Create core skills for DEMON GROUP skill registry."""
    skills = {}

    # ==================== TECHNICAL SKILLS ====================

    # AI/ML Engineering
    skills["ml_engineering"] = await hr_service.create_skill(
        company_id=company_id,
        name="ml_engineering",
        display_name="Machine Learning Engineering",
        description="Design, train, deploy, and monitor ML models in production. Includes model optimization, A/B testing, and MLOps.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="AI/ML",
        subcategory="ML Engineering",
        tags=["python", "pytorch", "tensorflow", "mlops", "model-serving", "feature-store"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/ml-platform",
        entry_point="ml_engineering",
        dependencies=[
            {"name": "python", "version": ">=3.11"},
            {"name": "pytorch", "version": ">=2.0"},
            {"name": "mlflow", "version": ">=2.8"},
        ],
        python_version=">=3.11",
        required_permissions=["ml:train", "ml:deploy", "model:read", "model:write"],
        denied_permissions=["model:delete"],
        risk_level="medium",
        resource_limits={"gpu_hours": 1000, "storage_gb": 500, "max_concurrent_training": 5},
        documentation="https://docs.trustguard.ai/skills/ml-engineering",
        examples=[
            {"name": "Train detection model", "description": "Fine-tune ResNet on synthetic media dataset"},
            {"name": "Deploy to Triton", "description": "Deploy ONNX model to Triton Inference Server"},
        ],
        test_cases=[
            {"name": "Model accuracy test", "criteria": "accuracy > 0.95 on validation set"},
            {"name": "Latency test", "criteria": "p99 latency < 100ms"},
        ],
        evaluation_criteria={"accuracy": 0.4, "latency": 0.3, "robustness": 0.3},
        learning_path={
            "prerequisites": ["python_advanced", "pytorch_fundamentals", "mlops_basics"],
            "modules": [
                {"name": "Model Architecture Design", "hours": 20},
                {"name": "Distributed Training", "hours": 15},
                {"name": "Model Optimization", "hours": 15},
                {"name": "Production Deployment", "hours": 20},
                {"name": "Monitoring & Drift Detection", "hours": 10},
            ],
            "capstone": "Deploy end-to-end detection pipeline",
        },
        estimated_learning_hours=80.0,
        certification_available=True,
    )

    # Synthetic Media Detection
    skills["synthetic_media_detection"] = await hr_service.create_skill(
        company_id=company_id,
        name="synthetic_media_detection",
        display_name="Synthetic Media Detection",
        description="Specialized expertise in detecting deepfakes, AI-generated images/video/audio, and synthetic content across modalities.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="AI/ML",
        subcategory="Detection",
        tags=["deepfake-detection", "computer-vision", "audio-analysis", "video-forensics", "c2pa", "provenance"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/detection-engine",
        entry_point="detection",
        dependencies=[
            {"name": "opencv", "version": ">=4.8"},
            {"name": "ffmpeg-python", "version": ">=0.2"},
            {"name": "librosa", "version": ">=0.10"},
        ],
        python_version=">=3.11",
        required_permissions=["detection:run", "detection:read", "evidence:create"],
        denied_permissions=["detection:bypass"],
        risk_level="high",
        resource_limits={"api_calls_per_day": 100000, "max_file_size_mb": 500},
        documentation="https://docs.trustguard.ai/skills/synthetic-media-detection",
        examples=[
            {"name": "Image deepfake detection", "description": "Detect GAN-generated faces in images"},
            {"name": "Video temporal consistency", "description": "Analyze frame-to-frame inconsistencies"},
            {"name": "Audio deepfake detection", "description": "Detect voice cloning artifacts"},
        ],
        test_cases=[
            {"name": "FaceForensics++ benchmark", "criteria": "AUC > 0.98"},
            {"name": "DFDC benchmark", "criteria": "AUC > 0.95"},
            {"name": "In-the-wild detection", "criteria": "FPR < 0.01"},
        ],
        evaluation_criteria={"image_detection": 0.3, "video_detection": 0.3, "audio_detection": 0.2, "document_detection": 0.2},
        learning_path={
            "prerequisites": ["ml_engineering", "computer_vision", "digital_signal_processing"],
            "modules": [
                {"name": "Deepfake Generation Methods", "hours": 15},
                {"name": "Detection Architectures", "hours": 20},
                {"name": "Multi-modal Fusion", "hours": 15},
                {"name": "Adversarial Robustness", "hours": 15},
                {"name": "C2PA & Provenance", "hours": 10},
            ],
            "capstone": "Build ensemble detector for new modality",
        },
        estimated_learning_hours=75.0,
        certification_available=True,
    )

    # Provider Integration
    skills["provider_integration"] = await hr_service.create_skill(
        company_id=company_id,
        name="provider_integration",
        display_name="Detection Provider Integration",
        description="Integrate third-party detection APIs (Sensity, Reality Defender, Deepware, etc.) into unified ensemble pipeline.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="Engineering",
        subcategory="Integrations",
        tags=["api-integration", "ensemble", "rate-limiting", "circuit-breaker", "fallback"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/provider-adapters",
        entry_point="provider_integration",
        dependencies=[
            {"name": "httpx", "version": ">=0.25"},
            {"name": "tenacity", "version": ">=8.2"},
            {"name": "pydantic", "version": ">=2.5"},
        ],
        python_version=">=3.11",
        required_permissions=["provider:read", "provider:configure", "ensemble:manage"],
        denied_permissions=["provider:credentials"],
        risk_level="medium",
        resource_limits={"max_providers": 50, "timeout_seconds": 30},
        documentation="https://docs.trustguard.ai/skills/provider-integration",
        examples=[
            {"name": "Add Sensity adapter", "description": "Implement Sensity API adapter with normalization"},
            {"name": "Configure ensemble weights", "description": "Set dynamic weights based on modality and confidence"},
        ],
        test_cases=[
            {"name": "Provider health check", "criteria": "All providers respond < 5s"},
            {"name": "Normalization accuracy", "criteria": "100% schema compliance"},
            {"name": "Failover test", "criteria": "Graceful degradation on provider failure"},
        ],
        evaluation_criteria={"integration_quality": 0.4, "reliability": 0.3, "performance": 0.3},
        learning_path={
            "prerequisites": ["python_advanced", "async_programming", "api_design"],
            "modules": [
                {"name": "Provider Landscape Analysis", "hours": 10},
                {"name": "Adapter Pattern Implementation", "hours": 15},
                {"name": "Ensemble Orchestration", "hours": 15},
                {"name": "Error Handling & Resilience", "hours": 10},
            ],
            "capstone": "Integrate 3 new providers end-to-end",
        },
        estimated_learning_hours=50.0,
        certification_available=True,
    )

    # C2PA Verification
    skills["c2pa_verification"] = await hr_service.create_skill(
        company_id=company_id,
        name="c2pa_verification",
        display_name="C2PA Verification & Provenance",
        description="Implement and verify C2PA (Coalition for Content Provenance and Authenticity) manifests for content authenticity.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="Security",
        subcategory="Provenance",
        tags=["c2pa", "content-provenance", "digital-signatures", "trust-marks", "verification"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/c2pa-verifier",
        entry_point="c2pa",
        dependencies=[
            {"name": "c2pa-python", "version": ">=0.5"},
            {"name": "cryptography", "version": ">=41.0"},
        ],
        python_version=">=3.11",
        required_permissions=["c2pa:verify", "c2pa:sign", "provenance:read"],
        denied_permissions=["c2pa:forge"],
        risk_level="high",
        resource_limits={"max_manifest_size_mb": 100},
        documentation="https://docs.trustguard.ai/skills/c2pa-verification",
        examples=[
            {"name": "Verify C2PA manifest", "description": "Validate signature chain and trust marks"},
            {"name": "Sign content", "description": "Apply C2PA manifest to generated content"},
        ],
        test_cases=[
            {"name": "Valid manifest verification", "criteria": "100% valid manifests pass"},
            {"name": "Tampered manifest detection", "criteria": "100% tampered manifests rejected"},
            {"name": "Trust chain validation", "criteria": "Correct CA validation"},
        ],
        evaluation_criteria={"verification_accuracy": 0.5, "signing_correctness": 0.3, "edge_cases": 0.2},
        learning_path={
            "prerequisites": ["cryptography_basics", "digital_signatures", "pkix"],
            "modules": [
                {"name": "C2PA Specification Deep Dive", "hours": 15},
                {"name": "Manifest Creation & Signing", "hours": 15},
                {"name": "Verification Pipeline", "hours": 15},
                {"name": "Trust Anchor Management", "hours": 10},
            ],
            "capstone": "Build end-to-end provenance pipeline",
        },
        estimated_learning_hours=55.0,
        certification_available=True,
    )

    # Evidence Chain
    skills["evidence_chain"] = await hr_service.create_skill(
        company_id=company_id,
        name="evidence_chain",
        display_name="Evidence Chain & Attestation",
        description="Build immutable evidence chains for detection results, enabling court-ready attestation reports.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="Security",
        subcategory="Forensics",
        tags=["evidence-chain", "merkle-trees", "timestamping", "attestation", "legal-admissibility", "blockchain-anchoring"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/evidence-chain",
        entry_point="evidence",
        dependencies=[
            {"name": "merkletools", "version": ">=1.2"},
            {"name": "opentimestamps", "version": ">=0.4"},
        ],
        python_version=">=3.11",
        required_permissions=["evidence:create", "evidence:verify", "attestation:generate"],
        denied_permissions=["evidence:modify", "evidence:delete"],
        risk_level="high",
        resource_limits={"max_chain_length": 10000, "anchoring_frequency_minutes": 10},
        documentation="https://docs.trustguard.ai/skills/evidence-chain",
        examples=[
            {"name": "Create evidence chain", "description": "Build Merkle tree from detection results"},
            {"name": "Generate attestation report", "description": "Produce court-ready PDF with chain proof"},
        ],
        test_cases=[
            {"name": "Chain integrity", "criteria": "Any modification detected"},
            {"name": "Timestamp validity", "criteria": "OpenTimestamps validation passes"},
            {"name": "Report completeness", "criteria": "All required fields present"},
        ],
        evaluation_criteria={"chain_integrity": 0.4, "timestamp_validity": 0.3, "report_quality": 0.3},
        learning_path={
            "prerequisites": ["cryptography_basics", "merkle_trees", "timestamping"],
            "modules": [
                {"name": "Evidence Chain Architecture", "hours": 15},
                {"name": "Merkle Tree Implementation", "hours": 15},
                {"name": "Timestamping Strategies", "hours": 10},
                {"name": "Legal Admissibility Requirements", "hours": 15},
            ],
            "capstone": "Produce court-admissible attestation for real case",
        },
        estimated_learning_hours=55.0,
        certification_available=True,
    )

    # Red Teaming / Offensive Security
    skills["red_teaming"] = await hr_service.create_skill(
        company_id=company_id,
        name="red_teaming",
        display_name="Red Teaming & Adversarial Testing",
        description="Conduct authorized adversarial simulations against AI systems, detection pipelines, and infrastructure.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="Security",
        subcategory="Offensive",
        tags=["red-teaming", "adversarial-ml", "prompt-injection", "model-extraction", "evasion", "jailbreak"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/red-team",
        entry_point="red_teaming",
        dependencies=[
            {"name": "adversarial-robustness-toolbox", "version": ">=1.15"},
            {"name": "foolbox", "version": ">=3.4"},
        ],
        python_version=">=3.11",
        required_permissions=["redteam:run", "redteam:read", "vulnerability:report"],
        denied_permissions=["redteam:production", "redteam:exfiltrate"],
        risk_level="critical",
        resource_limits={"max_concurrent_attacks": 5, "scope_enforcement": "strict"},
        documentation="https://docs.trustguard.ai/skills/red-teaming",
        examples=[
            {"name": "Adversarial example generation", "description": "Create evasion attacks against detection models"},
            {"name": "Prompt injection testing", "description": "Test LLM-based analysis for injection vulnerabilities"},
        ],
        test_cases=[
            {"name": "Evasion success rate", "criteria": "Document evasion techniques found"},
            {"name": "Scope compliance", "criteria": "Zero out-of-scope actions"},
            {"name": "Report quality", "criteria": "Reproducible PoC for each finding"},
        ],
        evaluation_criteria={"technique_diversity": 0.3, "impact_assessment": 0.3, "reporting": 0.2, "scope_compliance": 0.2},
        learning_path={
            "prerequisites": ["ml_engineering", "adversarial_ml", "penetration_testing"],
            "modules": [
                {"name": "Adversarial ML Fundamentals", "hours": 20},
                {"name": "Evasion Attacks", "hours": 20},
                {"name": "Poisoning & Backdoors", "hours": 15},
                {"name": "LLM Red Teaming", "hours": 15},
                {"name": "Responsible Disclosure", "hours": 10},
            ],
            "capstone": "Complete red team assessment of detection pipeline",
        },
        estimated_learning_hours=80.0,
        certification_available=True,
    )

    # Bug Bounty / Vulnerability Research
    skills["vulnerability_research"] = await hr_service.create_skill(
        company_id=company_id,
        name="vulnerability_research",
        display_name="Vulnerability Research & Bug Bounty",
        description="Discover and responsibly disclose security vulnerabilities in web applications, APIs, mobile apps, and infrastructure.",
        version="1.0.0",
        skill_type=SkillType.TECHNICAL,
        category="Security",
        subcategory="Offensive",
        tags=["bug-bounty", "vulnerability-research", "web-security", "api-security", "mobile-security", "responsible-disclosure"],
        source_type="INTERNAL",
        code_repo="https://github.com/demon-group/bugbounty-ops",
        entry_point="vuln_research",
        dependencies=[
            {"name": "burpsuite", "version": "pro"},
            {"name": "nuclei", "version": ">=3.0"},
        ],
        python_version=">=3.11",
        required_permissions=["vuln:discover", "vuln:exploit", "poc:create", "disclosure:coordinate"],
        denied_permissions=["vuln:exfiltrate", "vuln:sell", "vuln:extort"],
        risk_level="critical",
        resource_limits={"max_scope_assets": 100, "poc_requirement": "mandatory"},
        documentation="https://docs.demongroup.io/skills/vulnerability-research",
        examples=[
            {"name": "Payment logic flaw", "description": "Discover business logic vulnerability in payment flow"},
            {"name": "API authorization bypass", "description": "Find BOLA/IDOR in GraphQL/REST API"},
        ],
        test_cases=[
            {"name": "Reproducible PoC", "criteria": "Triager can reproduce from scratch"},
            {"name": "Impact documentation", "criteria": "Clear business impact with evidence"},
            {"name": "Disclosure timeline", "criteria": "Follow platform disclosure policy"},
        ],
        evaluation_criteria={"technical_depth": 0.3, "impact_clarity": 0.3, "poc_quality": 0.2, "disclosure_compliance": 0.2},
        learning_path={
            "prerequisites": ["web_security", "api_security", "networking"],
            "modules": [
                {"name": "Bug Bounty Methodology", "hours": 15},
                {"name": "Payment System Vulnerabilities", "hours": 20},
                {"name": "API Security Testing", "hours": 15},
                {"name": "Mobile App Analysis", "hours": 15},
                {"name": "Responsible Disclosure Process", "hours": 10},
            ],
            "capstone": "Submit 3 valid critical/high findings to bug bounty programs",
        },
        estimated_learning_hours=75.0,
        certification_available=True,
    )

    # ==================== DOMAIN SKILLS ====================

    # AI Safety & Alignment
    skills["ai_safety"] = await hr_service.create_skill(
        company_id=company_id,
        name="ai_safety",
        display_name="AI Safety & Alignment",
        description="Research and implement AI safety measures: constitutional AI, interpretability, reward modeling, and alignment techniques.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="AI Safety",
        subcategory="Alignment",
        tags=["ai-alignment", "constitutional-ai", "interpretability", "reward-modeling", "rlhf", "safety-evaluation"],
        source_type="INTERNAL",
        code_repo="https://github.com/trustguard-ai/ai-safety",
        entry_point="ai_safety",
        dependencies=[
            {"name": "transformers", "version": ">=4.35"},
            {"name": "trl", "version": ">=0.7"},
        ],
        python_version=">=3.11",
        required_permissions=["safety:evaluate", "model:audit", "alignment:configure"],
        denied_permissions=["safety:bypass", "model:release_unreviewed"],
        risk_level="high",
        resource_limits={"evaluation_budget": 10000, "red_team_frequency": "monthly"},
        documentation="https://docs.trustguard.ai/skills/ai-safety",
        examples=[
            {"name": "Constitutional AI training", "description": "Train model with constitutional principles"},
            {"name": "Interpretability analysis", "description": "Analyze model internals for deceptive behavior"},
        ],
        test_cases=[
            {"name": "Safety benchmark pass", "criteria": "Pass all configured safety evals"},
            {"name": "Red team resistance", "criteria": "No critical findings from red team"},
            {"name": "Alignment metrics", "criteria": "Helpfulness/harmlessness scores > threshold"},
        ],
        evaluation_criteria={"safety_benchmarks": 0.4, "red_team": 0.3, "interpretability": 0.3},
        learning_path={
            "prerequisites": ["ml_engineering", "rlhf", "transformers"],
            "modules": [
                {"name": "AI Safety Foundations", "hours": 20},
                {"name": "Constitutional AI", "hours": 20},
                {"name": "Interpretability Techniques", "hours": 15},
                {"name": "Evaluation & Benchmarking", "hours": 15},
            ],
            "capstone": "Deploy safety-aligned model to production",
        },
        estimated_learning_hours=70.0,
        certification_available=True,
    )

    # Product Management
    skills["product_management"] = await hr_service.create_skill(
        company_id=company_id,
        name="product_management",
        display_name="Product Management",
        description="Define product strategy, prioritize roadmap, conduct user research, and drive product-led growth.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="Product",
        subcategory="Management",
        tags=["product-strategy", "roadmapping", "user-research", "analytics", "plg", "stakeholder-management"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/product-management",
        examples=[
            {"name": "Roadmap prioritization", "description": "RICE scoring for feature prioritization"},
            {"name": "User research sprint", "description": "Conduct 10 user interviews, synthesize insights"},
        ],
        test_cases=[
            {"name": "PRD quality", "criteria": "Complete PRD with success metrics"},
            {"name": "Stakeholder alignment", "criteria": "Sign-off from eng, design, sales"},
        ],
        evaluation_criteria={"strategic_thinking": 0.3, "execution": 0.3, "user_empathy": 0.2, "communication": 0.2},
        learning_path={
            "prerequisites": ["analytics", "user_research", "agile"],
            "modules": [
                {"name": "Product Strategy", "hours": 15},
                {"name": "Discovery & Research", "hours": 20},
                {"name": "Prioritization Frameworks", "hours": 10},
                {"name": "Launch & Iteration", "hours": 15},
            ],
            "capstone": "Launch feature with measurable impact",
        },
        estimated_learning_hours=60.0,
        certification_available=True,
    )

    # Developer Relations
    skills["developer_relations"] = await hr_service.create_skill(
        company_id=company_id,
        name="developer_relations",
        display_name="Developer Relations & Advocacy",
        description="Build developer community, create technical content, manage SDKs/docs, and drive API adoption.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="Marketing",
        subcategory="DevRel",
        tags=["devrel", "developer-advocacy", "technical-writing", "sdk-design", "community-building", "conferences"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/developer-relations",
        examples=[
            {"name": "SDK launch", "description": "Design and launch Python/TypeScript SDKs"},
            {"name": "Conference talk", "description": "Present at 2+ conferences per year"},
        ],
        test_cases=[
            {"name": "Community growth", "criteria": "Monthly active developers increasing"},
            {"name": "Content quality", "criteria": "Tutorial completion rate > 60%"},
        ],
        evaluation_criteria={"community_engagement": 0.3, "content_quality": 0.3, "product_feedback": 0.2, "conference_presence": 0.2},
        learning_path={
            "prerequisites": ["technical_writing", "public_speaking", "api_design"],
            "modules": [
                {"name": "DevRel Strategy", "hours": 15},
                {"name": "Technical Content Creation", "hours": 20},
                {"name": "Community Management", "hours": 15},
                {"name": "SDK/API Design for DX", "hours": 15},
            ],
            "capstone": "Grow developer community to 10K+ MAU",
        },
        estimated_learning_hours=65.0,
        certification_available=True,
    )

    # Enterprise Sales
    skills["enterprise_sales"] = await hr_service.create_skill(
        company_id=company_id,
        name="enterprise_sales",
        display_name="Enterprise Sales",
        description="Execute complex B2B sales cycles: MEDDICC qualification, multi-stakeholder deals, POC management, and contract negotiation.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="Revenue",
        subcategory="Sales",
        tags=["enterprise-sales", "meddicc", "poc-management", "negotiation", "multi-stakeholder", "procurement"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/enterprise-sales",
        examples=[
            {"name": "Run POC", "description": "Manage 30-day POC with success criteria"},
            {"name": "Navigate procurement", "description": "Security review, legal, contracting"},
        ],
        test_cases=[
            {"name": "Quota attainment", "criteria": ">= 80% quarterly quota"},
            {"name": "Pipeline hygiene", "criteria": "Accurate forecasting, clean stages"},
        ],
        evaluation_criteria={"quota": 0.4, "pipeline": 0.2, "process": 0.2, "relationships": 0.2},
        learning_path={
            "prerequisites": ["sales_fundamentals", "negotiation", "security_basics"],
            "modules": [
                {"name": "MEDDICC Mastery", "hours": 15},
                {"name": "POC Design & Execution", "hours": 20},
                {"name": "Procurement Navigation", "hours": 15},
                {"name": "Negotiation & Closing", "hours": 15},
            ],
            "capstone": "Close $100K+ ARR deal end-to-end",
        },
        estimated_learning_hours=65.0,
        certification_available=True,
    )

    # Financial Modeling
    skills["financial_modeling"] = await hr_service.create_skill(
        company_id=company_id,
        name="financial_modeling",
        display_name="Financial Modeling & FP&A",
        description="Build financial models, forecasts, unit economics analysis, and board-ready reporting.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="Finance",
        subcategory="FP&A",
        tags=["financial-modeling", "fp&a", "unit-economics", "forecasting", "fundraising", "board-reporting"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/financial-modeling",
        examples=[
            {"name": "Build 3-year model", "description": "Revenue, hiring, capex, cash flow"},
            {"name": "Unit economics analysis", "description": "CAC, LTV, payback by segment"},
        ],
        test_cases=[
            {"name": "Model accuracy", "criteria": "Variance < 10% vs actuals"},
            {"name": "Board readiness", "criteria": "Clean materials, no errors"},
        ],
        evaluation_criteria={"accuracy": 0.4, "insight_quality": 0.3, "presentation": 0.3},
        learning_path={
            "prerequisites": ["accounting", "excel", "saas_metrics"],
            "modules": [
                {"name": "SaaS Financial Modeling", "hours": 20},
                {"name": "Unit Economics Deep Dive", "hours": 15},
                {"name": "Fundraising Modeling", "hours": 15},
                {"name": "Board Reporting", "hours": 10},
            ],
            "capstone": "Build complete Series A model with sensitivity analysis",
        },
        estimated_learning_hours=60.0,
        certification_available=True,
    )

    # People Operations
    skills["people_operations"] = await hr_service.create_skill(
        company_id=company_id,
        name="people_operations",
        display_name="People Operations & Talent Acquisition",
        description="Design hiring processes, compensation bands, leveling frameworks, and employee experience programs.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="HR",
        subcategory="Operations",
        tags=["talent-acquisition", "compensation-design", "leveling", "employee-experience", "dei", "performance-management"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/people-operations",
        examples=[
            {"name": "Design comp bands", "description": "Market-based bands for all levels"},
            {"name": "Run hiring process", "description": "Source, screen, interview, close"},
        ],
        test_cases=[
            {"name": "Time to fill", "criteria": "< 60 days for critical roles"},
            {"name": "Offer acceptance", "criteria": "> 80% acceptance rate"},
        ],
        evaluation_criteria={"hiring_quality": 0.3, "process_design": 0.3, "employee_experience": 0.2, "dei": 0.2},
        learning_path={
            "prerequisites": ["recruiting", "compensation", "employment_law"],
            "modules": [
                {"name": "Talent Acquisition Strategy", "hours": 20},
                {"name": "Compensation Architecture", "hours": 15},
                {"name": "Leveling & Career Frameworks", "hours": 15},
                {"name": "Employee Experience Design", "hours": 15},
            ],
            "capstone": "Design and launch company-wide leveling framework",
        },
        estimated_learning_hours=65.0,
        certification_available=True,
    )

    # Legal/Compliance
    skills["legal_compliance"] = await hr_service.create_skill(
        company_id=company_id,
        name="legal_compliance",
        display_name="Legal & Compliance",
        description="Corporate legal, commercial contracts, IP strategy, data privacy (GDPR/CCPA), and regulatory compliance.",
        version="1.0.0",
        skill_type=SkillType.DOMAIN,
        category="Legal",
        subcategory="Compliance",
        tags=["corporate-law", "commercial-contracts", "ip-strategy", "gdpr", "ccpa", "soc2", "data-privacy"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/legal-compliance",
        examples=[
            {"name": "Contract negotiation", "description": "MSA, DPA, vendor agreements"},
            {"name": "IP filing", "description": "Patent, trademark, copyright strategy"},
        ],
        test_cases=[
            {"name": "Compliance audit", "criteria": "Zero findings"},
            {"name": "Contract turnaround", "criteria": "< 5 business days"},
        ],
        evaluation_criteria={"risk_management": 0.4, "business_enablement": 0.3, "ip_strategy": 0.3},
        learning_path={
            "prerequisites": ["contract_law", "ip_law", "privacy_law"],
            "modules": [
                {"name": "Commercial Contracting", "hours": 20},
                {"name": "Data Privacy Compliance", "hours": 20},
                {"name": "IP Strategy for AI", "hours": 15},
                {"name": "Regulatory Landscape", "hours": 15},
            ],
            "capstone": "Achieve SOC2 Type II with zero findings",
        },
        estimated_learning_hours=70.0,
        certification_available=True,
    )

    # ==================== SOFT SKILLS ====================

    # Strategic Leadership
    skills["strategic_leadership"] = await hr_service.create_skill(
        company_id=company_id,
        name="strategic_leadership",
        display_name="Strategic Leadership",
        description="Set vision, make high-stakes decisions, build executive teams, and navigate organizational complexity.",
        version="1.0.0",
        skill_type=SkillType.SOFT,
        category="Leadership",
        subcategory="Executive",
        tags=["vision-setting", "decision-making", "team-building", "crisis-management", "board-management"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/strategic-leadership",
        examples=[
            {"name": "Annual planning", "description": "Set OKRs, allocate capital, align organization"},
            {"name": "Crisis response", "description": "Lead through critical incidents"},
        ],
        test_cases=[
            {"name": "Strategic outcomes", "criteria": "Key objectives achieved"},
            {"name": "Team effectiveness", "criteria": "Executive team retention > 90%"},
        ],
        evaluation_criteria={"vision": 0.3, "execution": 0.3, "people": 0.2, "adaptability": 0.2},
        learning_path={
            "prerequisites": ["management_experience", "domain_expertise"],
            "modules": [
                {"name": "Strategic Thinking", "hours": 20},
                {"name": "Decision Making Under Uncertainty", "hours": 15},
                {"name": "Executive Team Dynamics", "hours": 15},
                {"name": "Crisis Leadership", "hours": 15},
            ],
            "capstone": "Lead organization through major inflection point",
        },
        estimated_learning_hours=65.0,
        certification_available=False,
    )

    # Technical Communication
    skills["technical_communication"] = await hr_service.create_skill(
        company_id=company_id,
        name="technical_communication",
        display_name="Technical Communication",
        description="Translate complex technical concepts for diverse audiences: executives, customers, engineers, and public.",
        version="1.0.0",
        skill_type=SkillType.SOFT,
        category="Communication",
        subcategory="Technical",
        tags=["technical-writing", "presentation", "documentation", "storytelling", "executive-communication"],
        source_type="INTERNAL",
        documentation="https://docs.trustguard.ai/skills/technical-communication",
        examples=[
            {"name": "Architecture decision record", "description": "Document technical decisions with trade-offs"},
            {"name": "Executive briefing", "description": "Present technical strategy to board"},
        ],
        test_cases=[
            {"name": "Clarity", "criteria": "Non-technical audience understands key points"},
            {"name": "Accuracy", "criteria": "Technical details correct"},
        ],
        evaluation_criteria={"clarity": 0.4, "accuracy": 0.3, "audience_adaptation": 0.3},
        learning_path={
            "prerequisites": ["technical_background"],
            "modules": [
                {"name": "Technical Writing", "hours": 15},
                {"name": "Presentation Design", "hours": 15},
                {"name": "Executive Communication", "hours": 10},
                {"name": "Documentation Strategy", "hours": 10},
            ],
            "capstone": "Create documentation used by 100+ engineers",
        },
        estimated_learning_hours=50.0,
        certification_available=True,
    )

    print(f"Created {len(skills)} core skills")
    return skills


async def create_skill_recommendations(hr_service: HRService, company_id: UUID, skills: dict, employees: list[Employee]) -> int:
    """Create skill recommendations for employees based on their roles."""
    created = 0

    # Map employee roles to recommended skills
    role_recommendations = {
        "Chief Executive Officer": ["strategic_leadership", "financial_modeling", "enterprise_sales", "product_management"],
        "Chief Operating Officer": ["strategic_leadership", "people_operations", "financial_modeling", "technical_communication"],
        "Chief Technology Officer": ["ml_engineering", "synthetic_media_detection", "provider_integration", "ai_safety", "strategic_leadership"],
        "Chief Financial Officer": ["financial_modeling", "legal_compliance", "strategic_leadership", "technical_communication"],
        "Chief Human Resources Officer": ["people_operations", "legal_compliance", "strategic_leadership", "technical_communication"],
        "Chief Verification Officer": ["c2pa_verification", "evidence_chain", "red_teaming", "synthetic_media_detection", "legal_compliance"],
        "Chief Security Officer": ["red_teaming", "vulnerability_research", "c2pa_verification", "evidence_chain", "legal_compliance"],
        "Chief Product Officer": ["product_management", "synthetic_media_detection", "provider_integration", "developer_relations", "technical_communication"],
        "Chief Marketing Officer": ["developer_relations", "product_management", "technical_communication", "enterprise_sales"],
        "Chief Revenue Officer": ["enterprise_sales", "product_management", "financial_modeling", "technical_communication"],
        "Lead Verification Specialist": ["c2pa_verification", "evidence_chain", "synthetic_media_detection", "red_teaming"],
        "Senior Verification Engineer": ["c2pa_verification", "evidence_chain", "provider_integration"],
        "Verification Engineer": ["synthetic_media_detection", "provider_integration", "c2pa_verification"],
        "Compliance Verification Specialist": ["legal_compliance", "c2pa_verification", "evidence_chain"],
        "AI Agent Verification Specialist": ["ai_safety", "red_teaming", "c2pa_verification"],
        "Principal Vulnerability Researcher": ["vulnerability_research", "red_teaming", "evidence_chain"],
        "Senior Payment Systems Researcher": ["vulnerability_research", "red_teaming"],
        "Senior API Security Researcher": ["vulnerability_research", "red_teaming", "provider_integration"],
        "Senior Mobile Security Researcher": ["vulnerability_research", "red_teaming"],
        "Senior Cloud Infrastructure Researcher": ["vulnerability_research", "red_teaming", "c2pa_verification"],
        "Senior AI/ML Security Researcher": ["vulnerability_research", "ai_safety", "red_teaming", "ml_engineering"],
        "Senior Web Application Researcher": ["vulnerability_research", "red_teaming"],
        "Senior Network & Protocol Researcher": ["vulnerability_research", "red_teaming"],
        "Senior Supply Chain & Dependency Researcher": ["vulnerability_research", "red_teaming", "c2pa_verification"],
        "Senior Cryptography Researcher": ["vulnerability_research", "red_teaming", "evidence_chain"],
        "Senior Vulnerability Verification Specialist": ["vulnerability_research", "evidence_chain", "c2pa_verification", "red_teaming"],
    }

    for emp in employees:
        recommended_skills = role_recommendations.get(emp.job_title, [])
        for skill_name in recommended_skills:
            if skill_name in skills:
                skill = skills[skill_name]
                # Check if already has this skill
                has_skill = any(s.get("name") == skill_name for s in emp.skills)
                if not has_skill:
                    try:
                        await hr_service.create_skill_recommendation(
                            employee_id=emp.id,
                            skill_id=skill.id,
                            recommended_by_id=None,  # System-generated
                            reason=f"Required for {emp.job_title} role",
                            recommendation_type="role_required",
                            project_context=emp.project_access[0] if emp.project_access else None,
                            urgency="high" if emp.role_level in ["executive", "principal"] else "normal",
                        )
                        created += 1
                    except ValueError:
                        pass  # Already exists

    print(f"Created {created} skill recommendations")
    return created


async def create_recruitment_proposals(hr_service: HRService, company_id: UUID, departments: list[CompanyDepartment],
                                      executives: dict[str, Employee]) -> int:
    """Create recruitment proposals for identified capability gaps."""
    created = 0

    proposals = [
        {
            "capability_gap": "Need founding ML Engineer to own detection engine, provider integrations, and model serving infrastructure",
            "required_skills": ["ml_engineering", "synthetic_media_detection", "provider_integration", "mlops"],
            "proposed_by_id": executives.get("ceo").id if executives.get("ceo") else None,
            "department_id": next((d.id for d in departments if d.slug == "technology"), None),
            "project_context": "trustguard-ai",
            "existing_employees_checked": [
                {"employee_id": str(executives["cto"].id), "name": "Dr. Yuki Tanaka", "gap": "CTO focuses on strategy, needs hands-on ML engineering lead"}
            ],
            "github_sources_evaluated": [
                {"repo": "https://github.com/trustguard-ai/ml-platform", "evaluation": "Core platform exists, needs dedicated owner"},
                {"repo": "https://github.com/trustguard-ai/detection-engine", "evaluation": "Detection engine needs ML engineering lead"}
            ],
            "recommended_approach": "new_hire",
            "proposed_title": "Founding ML Engineer",
            "proposed_job_description": "Own the detection engine end-to-end: model training, optimization, provider integrations, model serving infrastructure, and evaluation harnesses. 10-15% equity.",
            "proposed_responsibilities": [
                "Design and implement detection model architectures",
                "Build and maintain provider adapter framework",
                "Optimize model serving for latency and throughput",
                "Design evaluation harnesses and benchmarks",
                "Lead ML hiring and technical mentorship"
            ],
            "proposed_skills": ["ml_engineering", "synthetic_media_detection", "provider_integration", "mlops", "kubernetes"],
            "proposed_permissions": ["ml:train", "ml:deploy", "model:read", "model:write", "provider:configure", "infrastructure:manage"],
            "proposed_salary_usd": 200000.0,
            "employment_type": EmploymentType.FULL_TIME,
            "is_ai_agent": False,
            "priority": "critical",
        },
        {
            "capability_gap": "Need Developer Advocate to build SDKs, documentation, developer community, and drive API adoption",
            "required_skills": ["developer_relations", "technical_communication", "product_management"],
            "proposed_by_id": executives.get("cpo").id if executives.get("cpo") else None,
            "department_id": next((d.id for d in departments if d.slug == "product"), None),
            "project_context": "trustguard-ai",
            "existing_employees_checked": [
                {"employee_id": str(executives["cpo"].id), "name": "David Park", "gap": "CPO focuses on strategy, needs dedicated DevRel"}
            ],
            "github_sources_evaluated": [
                {"repo": "https://github.com/trustguard-ai/sdks", "evaluation": "SDKs need dedicated owner for design and maintenance"},
                {"repo": "https://github.com/trustguard-ai/docs", "evaluation": "Documentation needs technical writer/advocate"}
            ],
            "recommended_approach": "new_hire",
            "proposed_title": "Developer Advocate / DevRel Lead",
            "proposed_job_description": "Build developer experience: SDKs (Python, TypeScript, Go), documentation, tutorials, sample apps, conference speaking, community management. 0.5-1% equity.",
            "proposed_responsibilities": [
                "Design and maintain multi-language SDKs",
                "Create technical content (tutorials, guides, videos)",
                "Speak at 4+ conferences per year",
                "Manage developer community (Discord, GitHub, forums)",
                "Gather product feedback from developers"
            ],
            "proposed_skills": ["developer_relations", "technical_communication", "sdk_design", "community_building"],
            "proposed_permissions": ["devrel:manage", "docs:write", "sdk:publish", "community:moderate"],
            "proposed_salary_usd": 160000.0,
            "employment_type": EmploymentType.FULL_TIME,
            "is_ai_agent": False,
            "priority": "high",
        },
        {
            "capability_gap": "Need Senior Backend Engineers (3) to scale API platform, build evidence chain, and implement C2PA verification",
            "required_skills": ["backend_engineering", "c2pa_verification", "evidence_chain", "provider_integration"],
            "proposed_by_id": executives.get("cto").id if executives.get("cto") else None,
            "department_id": next((d.id for d in departments if d.slug == "technology"), None),
            "project_context": "trustguard-ai",
            "existing_employees_checked": [
                {"employee_id": str(executives["cto"].id), "name": "Dr. Yuki Tanaka", "gap": "CTO cannot be individual contributor"}
            ],
            "github_sources_evaluated": [
                {"repo": "https://github.com/trustguard-ai/platform", "evaluation": "Core API needs scaling, evidence chain, C2PA implementation"},
            ],
            "recommended_approach": "new_hire",
            "proposed_title": "Senior Backend Engineer (3 positions)",
            "proposed_job_description": "Scale TrustGuard AI platform: high-throughput API, evidence chain with Merkle trees, C2PA verification pipeline, provider orchestration. $180-220K base + equity.",
            "proposed_responsibilities": [
                "Scale API to 10M+ requests/day",
                "Implement evidence chain with blockchain anchoring",
                "Build C2PA verification pipeline",
                "Optimize provider ensemble orchestration",
                "Maintain 99.99% uptime SLA"
            ],
            "proposed_skills": ["backend_engineering", "c2pa_verification", "evidence_chain", "provider_integration", "distributed_systems"],
            "proposed_permissions": ["api:deploy", "evidence:create", "c2pa:verify", "provider:configure"],
            "proposed_salary_usd": 200000.0,
            "employment_type": EmploymentType.FULL_TIME,
            "is_ai_agent": False,
            "priority": "high",
        },
        {
            "capability_gap": "Need 2 more Bug Bounty Researchers for TENCENT-001 and future operations",
            "required_skills": ["vulnerability_research", "red_teaming", "mobile_security"],
            "proposed_by_id": executives.get("cso").id if executives.get("cso") else None,
            "department_id": next((d.id for d in departments if d.slug == "special-ops"), None),
            "project_context": "ai-bug-bounty",
            "existing_employees_checked": [
                {"employee_id": str(executives["cso"].id), "name": "Elena Rodriguez", "gap": "CSO manages, needs more researchers"}
            ],
            "github_sources_evaluated": [
                {"repo": "https://github.com/demon-group/bugbounty-ops", "evaluation": "Tooling needs dedicated maintainers"}
            ],
            "recommended_approach": "new_hire",
            "proposed_title": "Bug Bounty Researcher (2 positions)",
            "proposed_job_description": "Join elite bug bounty team executing operations like TENCENT-001. Specialize in mobile, API, or cloud security. Performance-based bonuses from bounty rewards.",
            "proposed_responsibilities": [
                "Execute bug bounty operations against high-value targets",
                "Develop proprietary vulnerability discovery tooling",
                "Produce high-quality vulnerability reports",
                "Coordinate responsible disclosure via platforms"
            ],
            "proposed_skills": ["vulnerability_research", "red_teaming", "mobile_security", "api_security", "cloud_security"],
            "proposed_permissions": ["vuln:discover", "exploit:develop", "poc:create", "disclosure:coordinate"],
            "proposed_salary_usd": 180000.0,
            "employment_type": EmploymentType.FULL_TIME,
            "is_ai_agent": False,
            "priority": "high",
        },
        {
            "capability_gap": "Need AI Safety Researcher to implement constitutional AI, interpretability, and safety evaluations for all production models",
            "required_skills": ["ai_safety", "ml_engineering", "red_teaming", "interpretability"],
            "proposed_by_id": executives.get("cto").id if executives.get("cto") else None,
            "department_id": next((d.id for d in departments if d.slug == "ai-safety"), None),
            "project_context": "trustguard-ai",
            "existing_employees_checked": [],
            "github_sources_evaluated": [
                {"repo": "https://github.com/trustguard-ai/ai-safety", "evaluation": "New repo, needs founding researcher"}
            ],
            "recommended_approach": "new_hire",
            "proposed_title": "AI Safety Researcher",
            "proposed_job_description": "Implement constitutional AI training, build interpretability tooling, design safety evaluation benchmarks, conduct red team assessments. PhD preferred.",
            "proposed_responsibilities": [
                "Implement constitutional AI for production models",
                "Build interpretability dashboards",
                "Design and run safety evaluation suites",
                "Red team all production models quarterly",
                "Publish safety research"
            ],
            "proposed_skills": ["ai_safety", "ml_engineering", "red_teaming", "interpretability", "constitutional_ai"],
            "proposed_permissions": ["safety:evaluate", "model:audit", "alignment:configure", "redteam:run"],
            "proposed_salary_usd": 220000.0,
            "employment_type": EmploymentType.FULL_TIME,
            "is_ai_agent": False,
            "priority": "high",
        },
    ]

    for proposal_data in proposals:
        try:
            await hr_service.create_recruitment_proposal(
                company_id=company_id,
                **proposal_data
            )
            created += 1
        except ValueError as e:
            print(f"  Skipped proposal: {e}")

    print(f"Created {created} recruitment proposals")
    return created


async def create_finance_records(hr_service: HRService, company_id: UUID, departments: list[CompanyDepartment],
                                  projects: list) -> int:
    """Create initial finance records for budget tracking."""
    created = 0

    now = datetime.now(timezone.utc)
    period_start = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    period_end = period_start + timedelta(days=32)
    period_end = period_end.replace(day=1) - timedelta(seconds=1)

    # Get CEO for approval
    ceo = None
    for dept in departments:
        if dept.director_id:
            emp_result = await hr_service.get_employee(dept.director_id)
            if emp_result and emp_result.job_title == "Chief Executive Officer":
                ceo = emp_result
                break

    finance_records = [
        # Company-level budget allocations
        {
            "transaction_type": "budget_allocation",
            "category": "personnel",
            "subcategory": "executive",
            "amount_usd": 2000000.0,
            "description": "Executive team compensation (10 C-suite)",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "department_id": next((d.id for d in departments if d.slug == "executive"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "personnel",
            "subcategory": "engineering",
            "amount_usd": 3000000.0,
            "description": "Engineering team budget (50 people)",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "department_id": next((d.id for d in departments if d.slug == "technology"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "personnel",
            "subcategory": "security",
            "amount_usd": 2000000.0,
            "description": "Security team budget (25 people including Special Ops)",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "department_id": next((d.id for d in departments if d.slug == "security"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "personnel",
            "subcategory": "verification",
            "amount_usd": 1000000.0,
            "description": "Verification team budget",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "department_id": next((d.id for d in departments if d.slug == "verification"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "personnel",
            "subcategory": "operations",
            "amount_usd": 1500000.0,
            "description": "Operations, HR, Finance, Legal teams",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "infrastructure",
            "subcategory": "cloud",
            "amount_usd": 500000.0,
            "description": "AWS/GCP infrastructure for ML training and API serving",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "infrastructure",
            "subcategory": "gpu",
            "amount_usd": 1000000.0,
            "description": "GPU cluster for model training (A100/H100)",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "tools",
            "subcategory": "detection_providers",
            "amount_usd": 500000.0,
            "description": "Third-party detection API costs (Sensity, Reality Defender, etc.)",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "tools",
            "subcategory": "security_tools",
            "amount_usd": 200000.0,
            "description": "Burp Suite Pro, Nuclei, cloud security tools, red team tooling",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "operations",
            "subcategory": "bug_bounty_rewards",
            "amount_usd": 500000.0,
            "description": "Bug bounty platform fees and reward reserves",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "project_id": next((p.id for p in projects if p.slug == "ai-bug-bounty"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "operations",
            "subcategory": "marketing",
            "amount_usd": 300000.0,
            "description": "DevRel, conferences, content, community",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "department_id": next((d.id for d in departments if d.slug == "marketing"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "operations",
            "subcategory": "legal_compliance",
            "amount_usd": 200000.0,
            "description": "Legal fees, compliance audits, IP filings",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "department_id": next((d.id for d in departments if d.slug == "legal"), None),
            "approved_by_id": ceo.id if ceo else None,
        },
        {
            "transaction_type": "budget_allocation",
            "category": "operations",
            "subcategory": "travel_events",
            "amount_usd": 150000.0,
            "description": "Team offsites, conferences, customer visits",
            "transaction_date": now,
            "period_start": period_start,
            "period_end": period_end,
            "approved_by_id": ceo.id if ceo else None,
        },
    ]

    for record in finance_records:
        try:
            await hr_service.record_finance_transaction(
                company_id=company_id,
                **record
            )
            created += 1
        except Exception as e:
            print(f"  Skipped finance record: {e}")

    print(f"Created {created} finance records")
    return created


async def main():
    """Main function to populate HR system."""
    print("=" * 70)
    print("Populating DEMON GROUP HR System")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)

        # Get company
        company = await get_demon_group_company(hr_service)
        company_id = company.id
        print(f"\nCompany: {company.name} ({company.slug})")

        # Get employees and departments
        employees = await get_all_employees(hr_service, company_id)
        departments = await get_all_departments(hr_service, company_id)

        print(f"Employees: {len(employees)}")
        print(f"Departments: {len(departments)}")

        # Map executives by title for proposals
        executives = {emp.job_title.lower().replace(" ", "_"): emp for emp in employees if emp.role_level == "executive"}
        # Also map by abbreviation
        exec_map = {}
        for emp in employees:
            if emp.role_level == "executive":
                if "Chief Executive" in emp.job_title:
                    exec_map["ceo"] = emp
                elif "Chief Operating" in emp.job_title:
                    exec_map["coo"] = emp
                elif "Chief Technology" in emp.job_title:
                    exec_map["cto"] = emp
                elif "Chief Financial" in emp.job_title:
                    exec_map["cfo"] = emp
                elif "Chief Human" in emp.job_title:
                    exec_map["chro"] = emp
                elif "Chief Verification" in emp.job_title:
                    exec_map["cvo"] = emp
                elif "Chief Security" in emp.job_title:
                    exec_map["cso"] = emp
                elif "Chief Product" in emp.job_title:
                    exec_map["cpo"] = emp
                elif "Chief Marketing" in emp.job_title:
                    exec_map["cmo"] = emp
                elif "Chief Revenue" in emp.job_title:
                    exec_map["cro"] = emp

        # 1. Create core skills
        print("\n" + "=" * 70)
        print("Creating Skill Registry...")
        print("=" * 70)
        skills = await create_core_skills(hr_service, company_id)

        # 2. Create skill recommendations
        print("\n" + "=" * 70)
        print("Creating Skill Recommendations...")
        print("=" * 70)
        await create_skill_recommendations(hr_service, company_id, skills, employees)

        # 3. Get projects
        from app.services.project_service import ProjectService
        from app.models.company import Project

        project_service = ProjectService(session)
        projects = await project_service.list_projects(company_id)
        print(f"\nProjects found: {len(projects)}")

        # 4. Create recruitment proposals
        print("\n" + "=" * 70)
        print("Creating Recruitment Proposals...")
        print("=" * 70)
        await create_recruitment_proposals(hr_service, company_id, departments, exec_map)

        # 5. Create finance records
        print("\n" + "=" * 70)
        print("Creating Finance Records...")
        print("=" * 70)
        await create_finance_records(hr_service, company_id, departments, projects)

        print("\n" + "=" * 70)
        print("HR SYSTEM POPULATION COMPLETE!")
        print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())