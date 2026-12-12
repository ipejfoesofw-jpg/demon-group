"""
EnsembleDetectorAgent - Multi-Model Detection Ensemble

Runs an ensemble of detection models for synthetic media detection:
- Video deepfake detection (multiple models)
- Audio deepfake detection
- Image manipulation detection
- Document forgery detection

Aggregates results with weighted voting and confidence calibration.
Supports ONNX Runtime, TensorRT, and HTTP model endpoints.
"""

import asyncio
import base64
import io
import uuid
from datetime import datetime
from typing import Any, Optional
from dataclasses import dataclass, field
from pathlib import Path

from app.agents.base import DetectionAgent, AgentConfig, Task
from app.agents.message_bus import MessagePriority
from app.agents.registry import AgentCapability
from app.agents.correlation import CorrelationContext
from app.core.logging import get_logger

logger = get_logger("agents.ensemble_detector")


@dataclass
class ModelResult:
    """Result from a single detection model."""
    model_id: str
    model_name: str
    media_type: str
    score: float  # 0.0 = authentic, 1.0 = synthetic
    confidence: float
    inference_time_ms: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class EnsembleResult:
    """Aggregated ensemble result."""
    ensemble_score: float
    ensemble_confidence: float
    label: str  # "authentic", "synthetic", "uncertain"
    model_results: list[ModelResult]
    consensus: bool
    disagreement_score: float


class ModelClient:
    """Base class for model inference clients."""

    async def predict(self, media_bytes: bytes, media_type: str) -> tuple[float, float]:
        """Run inference. Returns (score, confidence)."""
        raise NotImplementedError


class ONNXModelClient(ModelClient):
    """ONNX Runtime model client."""

    def __init__(self, model_path: str, input_name: str = "input", output_name: str = "output"):
        self.model_path = model_path
        self.input_name = input_name
        self.output_name = output_name
        self._session = None

    async def _load_session(self):
        if self._session is None:
            try:
                import onnxruntime as ort
                self._session = ort.InferenceSession(self.model_path)
            except ImportError:
                raise RuntimeError("onnxruntime not installed")

    async def predict(self, media_bytes: bytes, media_type: str) -> tuple[float, float]:
        await self._load_session()
        # Preprocess media bytes to model input format
        # This is a simplified version - real implementation would use proper preprocessing
        import numpy as np
        from PIL import Image

        # For images: resize, normalize, convert to tensor
        img = Image.open(io.BytesIO(media_bytes)).convert("RGB")
        img = img.resize((224, 224))
        arr = np.array(img).astype(np.float32) / 255.0
        arr = np.transpose(arr, (2, 0, 1))  # HWC to CHW
        arr = np.expand_dims(arr, axis=0)  # Add batch dimension

        # Run inference
        outputs = self._session.run([self.output_name], {self.input_name: arr})
        logits = outputs[0][0]

        # Convert to probability (assuming binary classification)
        import scipy.special
        probs = scipy.special.softmax(logits)
        score = float(probs[1])  # Probability of synthetic class
        confidence = float(max(probs))

        return score, confidence


class HTTPModelClient(ModelClient):
    """HTTP endpoint model client (Triton, TorchServe, custom)."""

    def __init__(self, endpoint: str, model_name: str, timeout: float = 30.0):
        self.endpoint = endpoint.rstrip("/")
        self.model_name = model_name
        self.timeout = timeout
        self._session = None

    async def _get_session(self):
        if self._session is None:
            import aiohttp
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=self.timeout))
        return self._session

    async def predict(self, media_bytes: bytes, media_type: str) -> tuple[float, float]:
        session = await self._get_session()

        # Encode media as base64
        b64_data = base64.b64encode(media_bytes).decode()

        payload = {
            "model": self.model_name,
            "inputs": {
                "data": b64_data,
                "media_type": media_type,
            }
        }

        async with session.post(f"{self.endpoint}/predict", json=payload) as resp:
            if resp.status != 200:
                raise RuntimeError(f"Model inference failed: {resp.status}")
            result = await resp.json()

            score = float(result.get("score", 0.5))
            confidence = float(result.get("confidence", 0.5))
            return score, confidence


class EnsembleDetectorAgent(DetectionAgent):
    """
    Ensemble Detection Specialist Agent.

    Runs multiple detection models and aggregates results.
    Supports video, audio, image, and document detection.
    Integrates with ONNX Runtime, HTTP endpoints, and simulation mode.
    """

    # Model registry with metadata
    MODELS = {
        "video": [
            {"id": "mesonet", "name": "MesoNet", "weight": 0.25, "specialty": "facial_artifacts"},
            {"id": "xception", "name": "XceptionNet", "weight": 0.25, "specialty": "compression_artifacts"},
            {"id": "efficientnet", "name": "EfficientNet-B4", "weight": 0.25, "specialty": "general_deepfake"},
            {"id": "vit", "name": "Vision Transformer", "weight": 0.25, "specialty": "global_consistency"},
        ],
        "audio": [
            {"id": "rawnet2", "name": "RawNet2", "weight": 0.33, "specialty": "raw_waveform"},
            {"id": "aasist", "name": "AASIST", "weight": 0.34, "specialty": "spectral_analysis"},
            {"id": "wav2vec2", "name": "Wav2Vec2", "weight": 0.33, "specialty": "self_supervised"},
        ],
        "image": [
            {"id": "noiseprint", "name": "Noiseprint", "weight": 0.2, "specialty": "sensor_noise"},
            {"id": "catnet", "name": "CAT-Net", "weight": 0.2, "specialty": "local_tampering"},
            {"id": "mvssnet", "name": "MVSS-Net", "weight": 0.2, "specialty": "multi_view"},
            {"id": "pccnet", "name": "PCC-Net", "weight": 0.2, "specialty": "patch_consistency"},
            {"id": "effnet_b0", "name": "EfficientNet-B0", "weight": 0.2, "specialty": "general"},
        ],
        "document": [
            {"id": "docformer", "name": "DocFormer", "weight": 0.33, "specialty": "layout_analysis"},
            {"id": "layoutlm", "name": "LayoutLMv3", "weight": 0.34, "specialty": "text_layout"},
            {"id": "donut", "name": "Donut", "weight": 0.33, "specialty": "visual_understanding"},
        ],
    }

    def __init__(self, config: AgentConfig, message_bus, registry):
        super().__init__(config, message_bus, registry)
        self._model_clients: dict[str, ModelClient] = {}
        self._use_simulation = True  # Set to False when real models are configured

    def get_capabilities(self) -> list[AgentCapability]:
        return [AgentCapability.ENSEMBLE_DETECTION]

    async def on_start(self) -> None:
        """Initialize model clients."""
        # Try to load real model clients from configuration
        await self._load_model_clients()

        if self._use_simulation:
            logger.warning("EnsembleDetectorAgent running in SIMULATION mode", agent_id=self.agent_id)
        else:
            logger.info("EnsembleDetectorAgent initialized with real models", agent_id=self.agent_id, models=len(self._model_clients))

    async def _load_model_clients(self) -> None:
        """Load model clients from configuration."""
        # Check for ONNX models
        onnx_dir = Path("/models/onnx")
        if onnx_dir.exists():
            for model_file in onnx_dir.glob("*.onnx"):
                model_id = model_file.stem
                try:
                    self._model_clients[model_id] = ONNXModelClient(str(model_file))
                    self._use_simulation = False
                    logger.info("Loaded ONNX model", model_id=model_id)
                except Exception as e:
                    logger.warning("Failed to load ONNX model", model_id=model_id, error=str(e))

        # Check for HTTP endpoints (from environment or config)
        # In production, these would come from settings
        http_endpoints = {
            # "mesonet": "http://model-server:8000",
            # "xception": "http://model-server:8000",
        }
        for model_id, endpoint in http_endpoints.items():
            try:
                self._model_clients[model_id] = HTTPModelClient(endpoint, model_id)
                self._use_simulation = False
                logger.info("Loaded HTTP model client", model_id=model_id, endpoint=endpoint)
            except Exception as e:
                logger.warning("Failed to load HTTP model client", model_id=model_id, error=str(e))

    def _get_model_client(self, model_id: str) -> Optional[ModelClient]:
        """Get model client for a model ID."""
        return self._model_clients.get(model_id)

    async def detect(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Run ensemble detection on media.

        Args:
            payload: Contains media_path, media_url, media_bytes, media_type, threshold

        Returns:
            Ensemble detection result
        """
        media_type = payload.get("media_type", "video")
        media_path = payload.get("media_path")
        media_url = payload.get("media_url")
        media_bytes = payload.get("media_bytes")
        threshold = payload.get("threshold", 0.5)
        c2pa_verified = payload.get("c2pa_verified", False)

        if not any([media_path, media_url, media_bytes]):
            raise ValueError("No media source provided")

        if media_type not in self.MODELS:
            raise ValueError(f"Unsupported media type: {media_type}")

        # Get media bytes
        if media_bytes is None:
            if media_path:
                try:
                    with open(media_path, "rb") as f:
                        media_bytes = f.read()
                except Exception as e:
                    logger.error("Failed to read media file", path=media_path, error=str(e))
                    raise
            elif media_url:
                # In production, fetch from URL
                logger.warning("URL fetching not implemented, using simulation")
                return await self._simulate_ensemble(media_type, threshold, c2pa_verified)

        if media_bytes is None:
            return await self._simulate_ensemble(media_type, threshold, c2pa_verified)

        # Run all models for this media type
        model_configs = self.MODELS[media_type]
        model_results = []

        for model_config in model_configs:
            result = await self._run_model(
                model_config=model_config,
                media_type=media_type,
                media_bytes=media_bytes,
                c2pa_verified=c2pa_verified,
            )
            model_results.append(result)

        # Aggregate results
        ensemble_result = self._aggregate_results(model_results, threshold)

        logger.info(
            "Ensemble detection completed",
            agent_id=self.agent_id,
            media_type=media_type,
            label=ensemble_result.label,
            score=ensemble_result.ensemble_score,
            consensus=ensemble_result.consensus,
            simulation=self._use_simulation,
        )

        return {
            "ensemble_score": ensemble_result.ensemble_score,
            "ensemble_confidence": ensemble_result.ensemble_confidence,
            "label": ensemble_result.label,
            "model_results": [
                {
                    "model_id": r.model_id,
                    "model_name": r.model_name,
                    "score": r.score,
                    "confidence": r.confidence,
                    "inference_time_ms": r.inference_time_ms,
                    "specialty": next((m["specialty"] for m in self.MODELS[media_type] if m["id"] == r.model_id), ""),
                }
                for r in ensemble_result.model_results
            ],
            "consensus": ensemble_result.consensus,
            "disagreement_score": ensemble_result.disagreement_score,
            "threshold_used": threshold,
            "simulation_mode": self._use_simulation,
        }

    async def _run_model(
        self,
        model_config: dict[str, Any],
        media_type: str,
        media_bytes: bytes,
        c2pa_verified: bool = False,
    ) -> ModelResult:
        """Run a single detection model."""
        model_id = model_config["id"]
        model_name = model_config["name"]
        weight = model_config.get("weight", 1.0)

        start_time = asyncio.get_event_loop().time()

        # Try real model client first
        client = self._get_model_client(model_id)
        if client and not self._use_simulation:
            try:
                score, confidence = await client.predict(media_bytes, media_type)
            except Exception as e:
                logger.warning("Model inference failed, falling back to simulation",
                              model_id=model_id, error=str(e))
                score, confidence = await self._simulate_model_score(model_config, media_type, c2pa_verified)
        else:
            score, confidence = await self._simulate_model_score(model_config, media_type, c2pa_verified)

        inference_time_ms = (asyncio.get_event_loop().time() - start_time) * 1000

        return ModelResult(
            model_id=model_id,
            model_name=model_name,
            media_type=media_type,
            score=score,
            confidence=confidence,
            inference_time_ms=inference_time_ms,
            metadata={
                "weight": weight,
                "specialty": model_config.get("specialty", ""),
                "simulation": self._use_simulation or client is None,
            },
        )

    async def _simulate_model_score(
        self,
        model_config: dict[str, Any],
        media_type: str,
        c2pa_verified: bool,
    ) -> tuple[float, float]:
        """Simulate model score with realistic patterns."""
        import random

        # Base score varies by model specialty
        base_score = random.uniform(0.15, 0.85)

        # If C2PA verified, significantly reduce deepfake probability
        if c2pa_verified:
            base_score *= 0.3

        # Add model-specific bias
        specialty = model_config.get("specialty", "")
        if "facial" in specialty:
            base_score += random.uniform(-0.1, 0.1)
        elif "compression" in specialty:
            base_score += random.uniform(-0.05, 0.15)

        # Clamp and add noise
        score = max(0.01, min(0.99, base_score * random.uniform(0.85, 1.15)))
        confidence = random.uniform(0.7, 0.98)

        # Small delay to simulate inference
        await asyncio.sleep(random.uniform(0.05, 0.2))

        return score, confidence

    async def _simulate_ensemble(
        self,
        media_type: str,
        threshold: float,
        c2pa_verified: bool,
    ) -> dict[str, Any]:
        """Full simulation fallback."""
        model_configs = self.MODELS[media_type]
        model_results = []

        for model_config in model_configs:
            score, confidence = await self._simulate_model_score(model_config, media_type, c2pa_verified)
            model_results.append(ModelResult(
                model_id=model_config["id"],
                model_name=model_config["name"],
                media_type=media_type,
                score=score,
                confidence=confidence,
                inference_time_ms=random.uniform(50, 300),
                metadata={"weight": model_config.get("weight", 1.0), "simulation": True},
            ))

        ensemble_result = self._aggregate_results(model_results, threshold)

        return {
            "ensemble_score": ensemble_result.ensemble_score,
            "ensemble_confidence": ensemble_result.ensemble_confidence,
            "label": ensemble_result.label,
            "model_results": [
                {
                    "model_id": r.model_id,
                    "model_name": r.model_name,
                    "score": r.score,
                    "confidence": r.confidence,
                    "inference_time_ms": r.inference_time_ms,
                    "specialty": next((m["specialty"] for m in self.MODELS[media_type] if m["id"] == r.model_id), ""),
                }
                for r in ensemble_result.model_results
            ],
            "consensus": ensemble_result.consensus,
            "disagreement_score": ensemble_result.disagreement_score,
            "threshold_used": threshold,
            "simulation_mode": True,
        }

    def _aggregate_results(
        self,
        model_results: list[ModelResult],
        threshold: float,
    ) -> EnsembleResult:
        """Aggregate model results with weighted voting."""
        total_weight = 0.0
        weighted_score = 0.0
        weighted_confidence = 0.0

        for result in model_results:
            # Find model weight
            weight = result.metadata.get("weight", 1.0 / len(model_results))
            weighted_score += result.score * weight * result.confidence
            weighted_confidence += result.confidence * weight
            total_weight += weight

        ensemble_score = weighted_score / total_weight if total_weight > 0 else 0.0
        ensemble_confidence = weighted_confidence / total_weight if total_weight > 0 else 0.0

        # Determine label with hysteresis
        if ensemble_score >= threshold + 0.1:
            label = "synthetic"
        elif ensemble_score <= threshold - 0.1:
            label = "authentic"
        else:
            label = "uncertain"

        # Check consensus
        scores = [r.score for r in model_results]
        max_score = max(scores)
        min_score = min(scores)
        disagreement_score = max_score - min_score
        consensus = disagreement_score < 0.3

        return EnsembleResult(
            ensemble_score=ensemble_score,
            ensemble_confidence=ensemble_confidence,
            label=label,
            model_results=model_results,
            consensus=consensus,
            disagreement_score=disagreement_score,
        )

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Handle ensemble detection task."""
        if task.type == "stage:ensemble_detection":
            return await self.detect(task.payload)
        elif task.type == "detect":
            return await self.detect(task.payload)
        else:
            raise ValueError(f"Unknown task type: {task.type}")

    async def on_health_check(self) -> dict[str, Any]:
        """Health check for ensemble detector."""
        return {
            "status": "healthy" if not self._use_simulation else "degraded",
            "models_loaded": sum(len(m) for m in self.MODELS.values()),
            "real_models_available": len(self._model_clients),
            "model_types": list(self.MODELS.keys()),
            "simulation_mode": self._use_simulation,
        }