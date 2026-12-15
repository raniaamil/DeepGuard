"""
FastAPI API for DeepGuard - ENHANCED VERSION
With Grad-CAM, detailed metrics, and video timeline
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Query, Body
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from PIL import Image
import base64
import io
import logging
import time
from pathlib import Path
from typing import List, Optional
import psutil
import os
import shutil
import tempfile
import numpy as np
from huggingface_hub import hf_hub_download
from pathlib import Path

from .inference_v3 import get_predictor
from .utils import (
    MAX_FILE_SIZE,
    read_upload_limited,
    validate_image_file,
    validate_image_content,
    validate_image_dimensions,
    validate_video_content,
)
from .url_guard import (
    BlockedURLError,
    MAX_REDIRECTS,
    validate_public_url,
    validate_redirect_target,
)
from .logger import logger

# Import enhanced video module
from src.video.analyzer import (
    create_enhanced_video_analyzer,
    extract_largest_face,
    prepare_image_for_face_detection,
)

import httpx


# Révision figée pour savoir quelle version des poids est chargée.
# À mettre à jour volontairement après un réentraînement.
MODEL_REVISION = "2a311723666d8cee3731b41b4120ceb17c63d01f"


# Journaux : seuls le type de média, la taille et le statut sont écrits,
# jamais de nom de fichier ni d'URL. Le journal d'accès d'uvicorn (adresse IP,
# route) est coupé ; httpx et httpcore, qui écrivent l'URL ou l'hôte aux
# niveaux INFO et DEBUG, sont limités aux avertissements.
logging.getLogger("uvicorn.access").disabled = True
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

MEDIA_ROUTES = {
    "/predict": "image",
    "/predict/video": "video",
    "/predict/image/url": "url-image",
    "/predict/video/url": "url-video",
}

# Analyse d'image suspendue le 15/12/2026 (E28 : le modèle est entraîné sur des
# visages découpés), réactivée avec le recadrage du visage : l'image passe par
# le même MTCNN que la vidéo et seul le plus grand visage est analysé (voir
# _analyze_image). Interrupteur de retour arrière : à False, les routes
# d'analyse d'image répondent 503, avant toute lecture du fichier ou de l'URL
# envoyés. La vidéo, /health, /info et /metrics ne dépendent pas de cette valeur.
IMAGE_ANALYSIS_ENABLED = True

# Routes qui analysent une image (fichier envoyé, puis URL). Le Grad-CAM n'a pas
# de route propre : il est rendu par ces deux routes.
IMAGE_ANALYSIS_ROUTES = ("/predict", "/predict/image/url")


# Pydantic Models
class URLPayload(BaseModel):
    url: str


# Create FastAPI app
app = FastAPI(
    title="DeepGuard API",
    description="Deepfake detection API with explainability",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Rate limiting par IP.
# Les endpoints de prédiction sont coûteux (MTCNN + jusqu'à 60 inférences
# ConvNeXt sur CPU) : sans limite, quelques requêtes concurrentes saturent
# l'instance. La limite s'applique par adresse IP cliente.
PREDICT_RATE_LIMIT = "10/minute"

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.middleware("http")
async def suspend_image_analysis(request: Request, call_next):
    """Répond 503 aux routes d'image quand l'analyse d'image est suspendue.

    Placé ici, avant l'ajout du CORS, ce garde est à l'intérieur de celui-ci : la
    réponse 503 garde ses en-têtes CORS et le navigateur peut la lire. Il
    s'exécute avant la route : rien n'est lu ni téléchargé.
    """
    if (
        not IMAGE_ANALYSIS_ENABLED
        and request.method == "POST"
        and request.url.path in IMAGE_ANALYSIS_ROUTES
    ):
        return JSONResponse(
            status_code=503,
            content={"detail": "Image analysis is temporarily unavailable."},
        )
    return await call_next(request)


# CORS
# Origines autorisées explicitement : le frontend de production et les
# origines de développement local. allow_credentials=False car l'API est
# sans authentification, sans cookie et sans session : aucun credential
# n'est transmis, et "*" combiné à allow_credentials=True est de toute
# façon rejeté par les navigateurs.
ALLOWED_ORIGINS = [
    "https://deep-guard.netlify.app",
    "http://localhost:3000",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Accept", "Content-Type"],
)


class APIStats:
    def __init__(self):
        self.total_predictions = 0
        self.total_errors = 0
        self.total_real = 0
        self.total_fake = 0
        self.total_images = 0
        self.total_videos = 0
        self.avg_confidence = []
        self.start_time = time.time()

    def record_prediction(self, is_fake: bool, confidence: float, media_type: str = 'image'):
        self.total_predictions += 1
        self.avg_confidence.append(confidence)
        if is_fake:
            self.total_fake += 1
        else:
            self.total_real += 1
        if media_type == 'image':
            self.total_images += 1
        else:
            self.total_videos += 1

    def record_error(self):
        self.total_errors += 1

    def get_stats(self) -> dict:
        uptime = time.time() - self.start_time
        avg_conf = np.mean(self.avg_confidence) if self.avg_confidence else 0
        return {
            "total_predictions": self.total_predictions,
            "total_images": self.total_images,
            "total_videos": self.total_videos,
            "total_real": self.total_real,
            "total_fake": self.total_fake,
            "total_errors": self.total_errors,
            "average_confidence": round(avg_conf, 3),
            "uptime_seconds": round(uptime, 2),
            "uptime_hours": round(uptime / 3600, 2)
        }

stats = APIStats()


@app.middleware("http")
async def log_requests(request: Request, call_next):
    response = await call_next(request)
    media = MEDIA_ROUTES.get(request.url.path)
    if media and request.method == "POST":
        failed = response.status_code >= 400 or getattr(request.state, "analysis_failed", False)
        size = getattr(request.state, "size_bytes", None)
        size_kb = f"{size / 1024:.1f}" if size is not None else "unknown"
        logger.info(f"media={media} size_kb={size_kb} status={'error' if failed else 'success'}")
    return response


@app.on_event("startup")
async def startup_event():
    logger.info("Starting DeepGuard API v2 Enhanced...")

    token = os.getenv("HF_TOKEN")

    if not token:
        logger.warning("HF_TOKEN not found in environment variables")

    model_path = hf_hub_download(
        repo_id="raniaamil/deepguard-convnext",
        filename="poids-propres/best_convnext_deepguard_v3_statedict.pth",
        revision=MODEL_REVISION,
        token=token
    )

    model_path = Path(model_path)

    if not model_path.is_file():
        logger.error("Model not found")
        raise FileNotFoundError(f"ConvNeXt model not found: {model_path}")

    logger.info("Loading ConvNeXt-Base Enhanced")
    get_predictor(model_path=str(model_path), device="cpu")

    logger.info("DeepGuard API v2 Enhanced ready!")

# ═══════════════════════════════════════════════════════════════════
# HEALTH & INFO ENDPOINTS
# ═══════════════════════════════════════════════════════════════════

@app.get("/")
async def root():
    return {
        "name": "DeepGuard API",
        "version": "2.0.0",
        "description": "Deepfake detection with explainability",
        "features": [
            "Image analysis with Grad-CAM",
            "Video analysis with timeline",
            "Confidence interpretation",
            "Suspicious region detection"
        ]
    }


@app.get("/health")
async def health_check():
    from .inference_v3 import _predictor

    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()

    return {
        "status": "healthy",
        "model_loaded": _predictor is not None,
        "features": {
            "gradcam_enabled": _predictor.gradcam is not None if _predictor else False,
            "video_analysis": True,
            "explainability": True
        },
        "system": {
            "memory_mb": round(memory_info.rss / 1024 / 1024, 2),
            "cpu_percent": psutil.cpu_percent(interval=0.1)
        },
        "timestamp": time.time()
    }


@app.get("/info")
async def model_info():
    return {
        "model": {
            "name": "DeepGuard ConvNeXt-Base",
            "version": "3.0",
            "architecture": "ConvNeXt-Base (89M parameters)",
            "input_size": "224x224",
            "training_data": {
                "datasets": [
                    "FaceForensics++ (vidéos originales YouTube et quatre méthodes : Deepfakes, Face2Face, FaceSwap, NeuralTextures)",
                    "Celeb-DF v2"
                ],
                "total_images": "28,772 face crops",
                "methods": ["Deepfakes", "Face2Face", "FaceSwap", "NeuralTextures", "Celeb-DF"]
            }
        },
        "capabilities": {
            "image_analysis": {
                "formats": ["JPEG", "PNG", "WebP", "BMP"],
                "max_size_mb": 10,
                "features": ["Prediction", "Grad-CAM", "Confidence interpretation", "Region detection"]
            },
            "video_analysis": {
                "formats": ["MP4", "AVI", "MOV", "WebM", "MKV"],
                "max_size_mb": 50,
                "features": ["Frame-by-frame analysis", "Timeline", "Suspicious frames", "Temporal analysis"]
            }
        }
    }


@app.get("/metrics")
async def get_metrics():
    return {
        "statistics": stats.get_stats(),
        "model": {
            "version": "ConvNeXt-Base v3"
        }
    }


# ═══════════════════════════════════════════════════════════════════
# IMAGE PREDICTION ENDPOINT
# ═══════════════════════════════════════════════════════════════════

# Règle de choix quand plusieurs visages sont détectés : la même qu'en vidéo
# (MTCNN keep_all=False, plus grand visage).
FACE_SELECTION_RULE = "largest_face"


def _get_face_detector(predictor):
    """MTCNN de l'analyseur vidéo : mêmes réglages, créé comme pour la vidéo."""
    return create_enhanced_video_analyzer(predictor, device='cpu').face_detector


def _analyze_image(image: Image.Image, include_gradcam: bool) -> dict:
    """Analyse une image comme une trame vidéo : seul le plus grand visage est jugé.

    1. Rotation EXIF puis RGB, avant toute détection.
    2. MTCNN de la vidéo ; aucun visage : abstention (status "no_face"), sans
       verdict, sans score, sans Grad-CAM.
    3. Sinon, le plus grand visage est découpé sur l'image pleine résolution et
       converti comme à l'entraînement, puis envoyé au modèle ; le Grad-CAM
       porte donc sur ce visage. Les autres visages ne sont ni analysés ni
       renvoyés.
    image_size et analysed_face_box sont en pixels de l'image redressée.
    """
    rgb_image = prepare_image_for_face_detection(image)
    predictor = get_predictor()
    face_detector = _get_face_detector(predictor)

    start_time = time.time()
    extraction = extract_largest_face(face_detector, rgb_image)

    if extraction['faces_detected'] == 0:
        result = {'status': 'no_face', 'faces_detected': 0}
    else:
        result = predictor.predict(extraction['face'], include_gradcam=include_gradcam)
        result['status'] = 'ok'
        result['faces_detected'] = extraction['faces_detected']
        result['analysed_face_box'] = extraction['box']
        result['selection_rule'] = FACE_SELECTION_RULE

    result['processing_time_ms'] = round((time.time() - start_time) * 1000, 2)
    result['image_size'] = list(rgb_image.size)
    return result


@app.post("/predict")
@limiter.limit(PREDICT_RATE_LIMIT)
async def predict_deepfake(
    request: Request,
    file: UploadFile = File(...),
    include_gradcam: bool = Query(True, description="Include Grad-CAM explainability")
):
    """
    Analyze an image for deepfake detection
    
    - **file**: Image file (JPEG, PNG, WebP, BMP)
    - **include_gradcam**: Include Grad-CAM heatmap and explainability (default: True)
    """

    try:
        validate_image_file(file.filename, file.content_type)
        contents = await read_upload_limited(file, MAX_FILE_SIZE)
        request.state.size_bytes = len(contents)
        image = validate_image_content(contents)
        validate_image_dimensions(image)

        result = _analyze_image(image, include_gradcam)

        # Enrichir le résultat
        result['filename'] = file.filename
        result['file_size_kb'] = round(len(contents) / 1024, 2)

        if result['status'] == 'ok':
            stats.record_prediction(result['is_deepfake'], result['confidence'], 'image')
        return JSONResponse(content=result)

    except HTTPException as e:
        stats.record_error()
        raise e
    except Exception as e:
        stats.record_error()
        logger.error(f"media=image error_type={type(e).__name__}")
        raise HTTPException(status_code=500, detail="Image analysis failed.")


@app.post("/predict/image/url")
@limiter.limit(PREDICT_RATE_LIMIT)
async def predict_image_from_url(
    request: Request,
    payload: URLPayload,
    include_gradcam: bool = Query(True, description="Include Grad-CAM explainability")
):
    """
    Analyze an image from URL for deepfake detection

    Le téléchargement est fait côté serveur : le navigateur n'a donc pas à
    requêter le site tiers, ce qui contourne les restrictions CORS des sites
    sources (qui n'exposent pas Access-Control-Allow-Origin).

    L'image téléchargée est renvoyée en base64 pour que le frontend puisse
    l'afficher sans refaire de requête vers l'origine.

    Body: { "url": "https://....jpg" }
    """
    url = payload.url
    if not url or not isinstance(url, str):
        raise HTTPException(status_code=400, detail="Missing or invalid 'url' field.")

    # Protection SSRF : schéma + IP résolue validés AVANT toute connexion.
    # Même garde que /predict/video/url.
    try:
        url = validate_public_url(url)
    except BlockedURLError as e:
        logger.warning(f"media=url-image error_type={type(e).__name__}")
        raise HTTPException(status_code=400, detail="The provided URL is not allowed.")

    max_size_bytes = MAX_FILE_SIZE
    limit_mb = max_size_bytes / (1024 * 1024)
    timeout = httpx.Timeout(connect=15.0, read=60.0, write=60.0, pool=15.0)

    try:
        # follow_redirects=False : chaque saut est revalidé manuellement pour
        # empêcher qu'un domaine public ne redirige vers une adresse interne.
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
            current_url = url
            contents = None

            for _ in range(MAX_REDIRECTS + 1):
                async with client.stream(
                    "GET", current_url, headers={"User-Agent": "DeepGuard/2.0"}
                ) as resp:
                    if resp.is_redirect:
                        location = resp.headers.get("location")
                        if not location:
                            raise HTTPException(
                                status_code=400, detail="Unable to download image."
                            )

                        next_url = str(httpx.URL(current_url).join(location))
                        try:
                            current_url = validate_redirect_target(next_url)
                        except BlockedURLError as e:
                            logger.warning(f"media=url-image error_type={type(e).__name__}")
                            raise HTTPException(
                                status_code=400,
                                detail="The provided URL is not allowed.",
                            )
                        continue

                    if resp.status_code >= 400:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Unable to download image (HTTP {resp.status_code}).",
                        )

                    # Rejet en amont si le serveur annonce une taille excessive
                    declared_length = resp.headers.get("content-length")
                    if declared_length and declared_length.isdigit() and int(declared_length) > max_size_bytes:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Image too large (>{limit_mb:.0f}MB).",
                        )

                    # Lecture bornée : on s'arrête dès le dépassement plutôt
                    # que d'absorber tout le corps en mémoire.
                    buffer = bytearray()
                    async for chunk in resp.aiter_bytes(chunk_size=256 * 1024):
                        if not chunk:
                            continue
                        buffer.extend(chunk)
                        if len(buffer) > max_size_bytes:
                            raise HTTPException(
                                status_code=400,
                                detail=f"Image too large (>{limit_mb:.0f}MB).",
                            )

                    contents = bytes(buffer)
                    break
            else:
                raise HTTPException(status_code=400, detail="Too many redirects.")

        if not contents:
            raise HTTPException(status_code=400, detail="Downloaded image is empty.")
        request.state.size_bytes = len(contents)

        # Validation du contenu réel (le Content-Type annoncé n'est pas fiable)
        image = validate_image_content(contents)
        validate_image_dimensions(image)

        result = _analyze_image(image, include_gradcam)

        result['filename'] = Path(url.split('?')[0]).name or "image_from_url"
        result['source_url'] = url
        result['file_size_kb'] = round(len(contents) / 1024, 2)

        # Image renvoyée en base64 : permet l'aperçu côté frontend sans
        # requête directe vers le site source (bloquée par CORS).
        mime = Image.MIME.get(image.format or '', 'image/jpeg')
        result['image_base64'] = base64.b64encode(contents).decode('ascii')
        result['image_mime'] = mime

        if result['status'] == 'ok':
            stats.record_prediction(result['is_deepfake'], result['confidence'], 'image')
        return JSONResponse(content=result)

    except HTTPException:
        stats.record_error()
        raise
    except Exception as e:
        stats.record_error()
        logger.error(f"media=url-image error_type={type(e).__name__}")
        raise HTTPException(status_code=500, detail="Image analysis failed.")


# ═══════════════════════════════════════════════════════════════════
# VIDEO PREDICTION ENDPOINTS
# ═══════════════════════════════════════════════════════════════════

MAX_VIDEO_SIZE = 50 * 1024 * 1024  # 50 MB


def _ext_from_video_content_type(ct: str) -> str:
    ct = (ct or '').lower()
    mapping = {
        'video/mp4': '.mp4',
        'video/webm': '.webm',
        'video/ogg': '.ogg',
        'video/quicktime': '.mov',
        'video/x-msvideo': '.avi',
        'video/x-matroska': '.mkv'
    }
    return mapping.get(ct, '')


@app.post("/predict/video")
@limiter.limit(PREDICT_RATE_LIMIT)
async def predict_video(
    request: Request,
    file: UploadFile = File(...),
    max_frames: int = Query(30, ge=5, le=60, description="Maximum frames to analyze"),
    include_thumbnails: bool = Query(True, description="Include frame thumbnails")
):
    """
    Analyze a video for deepfake detection with timeline
    
    - **file**: Video file (MP4, AVI, MOV, WebM, MKV)
    - **max_frames**: Maximum number of frames to analyze (5-60)
    - **include_thumbnails**: Include base64 thumbnails of frames
    """
    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.ogg'}
    file_ext = Path(file.filename).suffix.lower()

    if file_ext not in video_extensions:
        guessed_ext = _ext_from_video_content_type(file.content_type)
        if guessed_ext and guessed_ext in video_extensions:
            file_ext = guessed_ext
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported video format: {file_ext or '(no extension)'}. "
                       f"Accepted: {', '.join(sorted(video_extensions))}"
            )

    content = await read_upload_limited(file, MAX_VIDEO_SIZE)
    request.state.size_bytes = len(content)
    file_size_mb = len(content) / (1024 * 1024)

    # Vérification des magic bytes : l'extension et le Content-Type sont
    # déclarés par le client et ne garantissent rien sur le contenu réel.
    container = validate_video_content(content)
    logger.info(f"Video container detected: {container}")

    temp_dir = tempfile.mkdtemp()
    temp_video_path = Path(temp_dir) / f"video_{int(time.time())}{file_ext}"

    try:
        with open(temp_video_path, 'wb') as f:
            f.write(content)

        predictor = get_predictor()
        video_analyzer = create_enhanced_video_analyzer(predictor, device='cpu')

        result = video_analyzer.analyze_video_enhanced(
            video_path=str(temp_video_path),
            max_frames=max_frames,
            sample_rate=15,
            include_thumbnails=include_thumbnails
        )

        result['filename'] = file.filename
        result['file_size_mb'] = round(file_size_mb, 2)

        if result.get('success', True):
            stats.record_prediction(result['is_deepfake'], result['confidence'], 'video')
        else:
            stats.record_error()
            request.state.analysis_failed = True

        return JSONResponse(content=result)

    except HTTPException:
        stats.record_error()
        raise

    except Exception as e:
        stats.record_error()
        logger.error(f"media=video error_type={type(e).__name__}")
        raise HTTPException(status_code=500, detail="Video analysis failed.")

    finally:
        # rmtree supprime le dossier et son contenu : os.rmdir échouait dès
        # qu'un fichier subsistait (écriture partielle, fichier annexe créé
        # par le décodeur), laissant s'accumuler des fichiers orphelins.
        shutil.rmtree(temp_dir, ignore_errors=True)


@app.post("/predict/video/url")
@limiter.limit(PREDICT_RATE_LIMIT)
async def predict_video_from_url(
    request: Request,
    payload: URLPayload,
    max_frames: int = Query(30, ge=5, le=60),
    include_thumbnails: bool = Query(True)
):
    """
    Analyze a video from URL for deepfake detection

    Body: { "url": "https://....mp4" }
    """
    url = payload.url
    if not url or not isinstance(url, str):
        raise HTTPException(status_code=400, detail="Missing or invalid 'url' field.")

    # Protection SSRF : schéma + IP résolue validés AVANT toute connexion
    try:
        url = validate_public_url(url)
    except BlockedURLError as e:
        logger.warning(f"media=url-video error_type={type(e).__name__}")
        raise HTTPException(status_code=400, detail="The provided URL is not allowed.")

    video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.ogg'}
    path_ext = Path(url.split('?')[0]).suffix.lower()

    max_size_bytes = MAX_VIDEO_SIZE
    timeout = httpx.Timeout(connect=15.0, read=60.0, write=60.0, pool=15.0)

    temp_dir = tempfile.mkdtemp()
    temp_video_path = None

    try:
        # follow_redirects=False : chaque saut est revalidé manuellement pour
        # empêcher qu'un domaine public ne redirige vers une adresse interne.
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
            current_url = url

            for _ in range(MAX_REDIRECTS + 1):
                async with client.stream(
                    "GET", current_url, headers={"User-Agent": "DeepGuard/2.0"}
                ) as resp:
                    if resp.is_redirect:
                        location = resp.headers.get("location")
                        if not location:
                            raise HTTPException(
                                status_code=400, detail="Unable to download video."
                            )

                        next_url = str(httpx.URL(current_url).join(location))
                        try:
                            current_url = validate_redirect_target(next_url)
                        except BlockedURLError as e:
                            logger.warning(f"media=url-video error_type={type(e).__name__}")
                            raise HTTPException(
                                status_code=400,
                                detail="The provided URL is not allowed.",
                            )
                        continue

                    if resp.status_code >= 400:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Unable to download video (HTTP {resp.status_code}).",
                        )

                    content_type = (resp.headers.get("content-type") or "").lower()
                    file_ext = path_ext if path_ext in video_extensions else _ext_from_video_content_type(content_type)

                    if file_ext not in video_extensions:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Unsupported URL format. Extension={path_ext or '(none)'}"
                        )

                    # Rejet en amont si le serveur annonce une taille excessive
                    declared_length = resp.headers.get("content-length")
                    if declared_length and declared_length.isdigit() and int(declared_length) > max_size_bytes:
                        raise HTTPException(status_code=400, detail="Video too large (>50MB).")

                    temp_video_path = Path(temp_dir) / f"video_url_{int(time.time())}{file_ext}"

                    size = 0
                    header = b""
                    header_checked = False

                    with open(temp_video_path, "wb") as f:
                        async for chunk in resp.aiter_bytes(chunk_size=1024 * 1024):
                            if not chunk:
                                continue
                            size += len(chunk)
                            if size > max_size_bytes:
                                raise HTTPException(status_code=400, detail="Video too large (>50MB).")

                            # Valide les magic bytes dès les premiers octets,
                            # avant de télécharger le reste du fichier.
                            if not header_checked:
                                header += chunk[:12]
                                if len(header) >= 12:
                                    validate_video_content(header)
                                    header_checked = True

                            f.write(chunk)

                    if not header_checked:
                        validate_video_content(header)
                    break
            else:
                raise HTTPException(status_code=400, detail="Too many redirects.")

        request.state.size_bytes = size
        file_size_mb = size / (1024 * 1024)

        predictor = get_predictor()
        video_analyzer = create_enhanced_video_analyzer(predictor, device='cpu')

        result = video_analyzer.analyze_video_enhanced(
            video_path=str(temp_video_path),
            max_frames=max_frames,
            sample_rate=15,
            include_thumbnails=include_thumbnails
        )

        result['filename'] = Path(url.split('?')[0]).name or "video_from_url"
        result['source_url'] = url
        result['file_size_mb'] = round(file_size_mb, 2)

        if result.get('success', True):
            stats.record_prediction(result['is_deepfake'], result['confidence'], 'video')
        else:
            stats.record_error()
            request.state.analysis_failed = True

        return JSONResponse(content=result)

    except HTTPException:
        stats.record_error()
        raise
    except Exception as e:
        stats.record_error()
        logger.error(f"media=url-video error_type={type(e).__name__}")
        raise HTTPException(status_code=500, detail="Video analysis failed.")
    finally:
        # Voir /predict/video : rmtree nettoie même si le téléchargement a
        # laissé un fichier partiel dans le dossier temporaire.
        shutil.rmtree(temp_dir, ignore_errors=True)


@app.get("/video/info")
async def video_info():
    return {
        "video_analysis": {
            "supported_formats": [".mp4", ".avi", ".mov", ".mkv", ".webm", ".ogg"],
            "max_file_size_mb": 50,
            "max_frames_analyzed": 60,
            "default_frames": 30,
            "sample_rate": "1 frame every 15 frames",
            "features": [
                "Frame-by-frame prediction",
                "Timeline visualization data",
                "Suspicious frames extraction",
                "Temporal consistency analysis",
                "Segment detection"
            ]
        }
    }
