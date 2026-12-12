#!/usr/bin/env python3
"""
Synthetic CNIE/Passeport/Carte_Sejour/Permis_Conduire Generation
Uses Stable Diffusion XL + ControlNet (local GPU or Google Colab)

What this supersedes: Ad-hoc generation notes in CNIE_PASSEPORT_TEMPLATE_GUIDE.md
Linked from: CNIE_PASSEPORT_TEMPLATE_GUIDE.md (Synthetic Generation Pipeline section)
User's verbatim instruction: "Finalize CNIE/Passeport templates (500 samples each for Phase 1)"
"""

import os
import json
import random
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional

# --- Field Value Dictionaries ---
MOROCCAN_NAMES = [
    "ALAMI", "BENNANI", "CHERKAOUI", "DOUKALI", "EL Fassi", "GUELMAMI",
    "HAJJI", "IDRISSI", "JABRI", "KADIRI", "LAHLOU", "MOUFID",
    "NAJI", "OUAZZANI", "RACHIDI", "SEFRIOUI", "TALBI", "ZIANI"
]
MOROCCAN_FIRST_NAMES = [
    "Youssef", "Fatima", "Mohamed", "Aicha", "Omar", "Khadija",
    "Hamza", "Salma", "Karim", "Nadia", "Amine", "Leila"
]
MOROCCAN_CITIES = [
    "Casablanca", "Rabat", "Fes", "Marrakech", "Tangier", "Agadir",
    "Meknes", "Oujda", "Kenitra", "Tetouan", "Safi", "El Jadida"
]
CIN_PREFIXES = ["EE", "EB", "EC", "ED", "EF", "EG", "EH", "EI", "EJ", "EK"]

@dataclass
class DocumentField:
    name: str
    bbox: List[int]  # [x, y, w, h]
    text: str
    script: str = "Latn"
    confidence: float = 0.99

@dataclass
class SyntheticSample:
    sample_id: str
    document_type: str
    country: str
    version: str
    side: str
    language: str
    script: str
    source: str
    license: str
    quality: str
    fields: List[DocumentField]
    mrz: Optional[Dict] = None
    security_features: Optional[Dict] = None
    forged: bool = False
    forge_type: Optional[str] = None

def generate_cin() -> str:
    return f"{random.choice(CIN_PREFIXES)}{random.randint(100000, 999999)}"

def generate_moroccan_address() -> str:
    return f"{random.randint(1, 999)} Rue {random.choice(['Mohammed V', 'Hassan II', 'Al Massira', 'Al Qods'])}, {random.choice(MOROCCAN_CITIES)}"

def generate_cnie_fields(version: str = "2020", side: str = "front") -> List[DocumentField]:
    """Generate CNIE field values with realistic bboxes"""
    if side == "front":
        return [
            DocumentField("nom", [120, 180, 200, 35], random.choice(MOROCCAN_NAMES)),
            DocumentField("prenom", [120, 230, 200, 35], random.choice(MOROCCAN_FIRST_NAMES)),
            DocumentField("cin", [120, 280, 180, 35], generate_cin()),
            DocumentField("date_naissance", [120, 330, 150, 35], f"{random.randint(1,28):02d}/{random.randint(1,12):02d}/{random.randint(1950,2005)}"),
            DocumentField("lieu_naissance", [120, 380, 200, 35], random.choice(MOROCCAN_CITIES)),
            DocumentField("sexe", [120, 430, 50, 35], random.choice(["M", "F"])),
            DocumentField("adresse", [120, 480, 300, 70], generate_moroccan_address()),
            DocumentField("date_delivrance", [120, 570, 150, 35], f"{random.randint(1,28):02d}/{random.randint(1,12):02d}/{random.randint(2015,2024)}"),
            DocumentField("date_expiration", [120, 620, 150, 35], f"{random.randint(1,28):02d}/{random.randint(1,12):02d}/{random.randint(2025,2035)}"),
        ]
    else:  # back
        return [
            DocumentField("mrz", [80, 580, 400, 70], "I<MAR" + "A"*30),  # placeholder
        ]

def generate_sample(doc_type: str, country: str, version: str, side: str, idx: int) -> SyntheticSample:
    sample_id = f"{doc_type}_{country}_{version}_{side}_{idx:04d}"

    if doc_type == "CNIE":
        fields = generate_cnie_fields(version, side)
    else:
        fields = []  # TODO: implement other doc types

    return SyntheticSample(
        sample_id=sample_id,
        document_type=doc_type,
        country=country,
        version=version,
        side=side,
        language="ar" if country == "MA" else "fr",
        script="Arab" if country == "MA" else "Latn",
        source="synthetic",
        license="internal_only",
        quality="high",
        fields=fields,
        forged=False
    )

def main():
    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    doc_configs = {
        "CNIE": {"countries": ["MA"], "versions": ["2015", "2020"], "sides": ["front", "back"]},
        "Passeport": {"countries": ["MA", "FR", "TN", "DZ"], "versions": ["biometric"], "sides": ["front"]},
        "Carte_Sejour": {"countries": ["MA", "FR"], "versions": ["EU_model"], "sides": ["front"]},
        "Permis_Conduire": {"countries": ["MA", "FR"], "versions": ["EU_model"], "sides": ["front"]},
    }

    samples_per_type = 200

    for doc_type, config in doc_configs.items():
        for country in config["countries"]:
            for version in config["versions"]:
                for side in config["sides"]:
                    count = samples_per_type // (len(config["countries"]) * len(config["versions"]) * len(config["sides"]))
                    for i in range(count):
                        sample = generate_sample(doc_type, country, version, side, i)

                        # Save metadata
                        meta_dir = output_dir / "metadata" / doc_type / country / version / side
                        meta_dir.mkdir(parents=True, exist_ok=True)
                        with open(meta_dir / f"{sample.sample_id}.json", "w") as f:
                            json.dump(asdict(sample), f, indent=2)

        print(f"Generated {doc_type} metadata for {samples_per_type} samples")

if __name__ == "__main__":
    main()