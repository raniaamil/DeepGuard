"""
Tests de l'interrupteur de l'analyse d'image (E28)

L'analyse d'image est réactivée avec le recadrage du visage
(IMAGE_ANALYSIS_ENABLED vaut True dans le code livré). La constante reste un
interrupteur de retour arrière : à False, les deux routes qui analysent une
image (/predict et /predict/image/url) répondent 503 avec un message générique,
avant de lire le fichier ou de résoudre l'URL envoyés. Les routes vidéo,
/health, /info et /metrics ne sont pas concernées. Aucun poids n'est chargé.
"""

import io
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

MESSAGE = "Image analysis is temporarily unavailable."


def _png_bytes():
    buf = io.BytesIO()
    Image.new("RGB", (256, 256), (120, 130, 140)).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture(scope="module")
def main_module():
    with patch("huggingface_hub.hf_hub_download"):
        import src.api.main as main

        yield main


@pytest.fixture
def client(main_module):
    from fastapi.testclient import TestClient

    try:
        main_module.limiter.reset()
    except Exception:
        pass
    return TestClient(main_module.app, raise_server_exceptions=False)


def _fake_predictor():
    predictor = MagicMock()
    predictor.predict.return_value = {
        "is_deepfake": False,
        "prediction": "REAL",
        "confidence": 0.9,
        "probabilities": {"real": 0.9, "fake": 0.1},
    }
    return predictor


def test_constant_is_true_after_reactivation(main_module):
    """L'analyse d'image est réactivée dans le code livré (E28, recadrage du visage)."""
    assert main_module.IMAGE_ANALYSIS_ENABLED is True


def test_upload_route_returns_503_when_suspended(client, main_module, monkeypatch):
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    r = client.post("/predict", files={"file": ("a.png", _png_bytes(), "image/png")})
    assert r.status_code == 503
    assert r.json() == {"detail": MESSAGE}


def test_url_route_returns_503_when_suspended(client, main_module, monkeypatch):
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    r = client.post("/predict/image/url", json={"url": "https://example.com/a.jpg"})
    assert r.status_code == 503
    assert r.json() == {"detail": MESSAGE}


def test_503_even_with_invalid_input(client, main_module, monkeypatch):
    """Le 503 ne dépend pas du contenu envoyé (pas de 400/422 avant)."""
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    r1 = client.post("/predict", files={"file": ("a.txt", b"pas une image", "text/plain")})
    r2 = client.post("/predict/image/url", json={"url": "http://127.0.0.1/a.jpg"})
    r3 = client.post("/predict/image/url", json={})
    assert (r1.status_code, r2.status_code, r3.status_code) == (503, 503, 503)


def test_nothing_is_read_or_downloaded_when_suspended(client, main_module, monkeypatch):
    """Ni lecture du fichier, ni validation/téléchargement d'URL, ni modèle."""
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    boom = MagicMock(side_effect=AssertionError("ne doit pas être appelé"))
    monkeypatch.setattr(main_module, "read_upload_limited", boom)
    monkeypatch.setattr(main_module, "validate_public_url", boom)
    monkeypatch.setattr(main_module, "get_predictor", boom)
    r1 = client.post("/predict", files={"file": ("a.png", _png_bytes(), "image/png")})
    r2 = client.post("/predict/image/url", json={"url": "https://example.com/a.jpg"})
    assert r1.status_code == 503 and r2.status_code == 503
    assert boom.call_count == 0


def test_503_response_has_no_other_detail(client, main_module, monkeypatch):
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    r = client.post("/predict", files={"file": ("a.png", _png_bytes(), "image/png")})
    assert set(r.json().keys()) == {"detail"}


def test_503_keeps_cors_headers(client, main_module, monkeypatch):
    """Le navigateur du site doit pouvoir lire le 503 pour afficher le message."""
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    r = client.post(
        "/predict",
        files={"file": ("a.png", _png_bytes(), "image/png")},
        headers={"Origin": "https://deep-guard.netlify.app"},
    )
    assert r.status_code == 503
    assert r.headers.get("access-control-allow-origin") == "https://deep-guard.netlify.app"


def test_upload_route_works_when_enabled(client, main_module, monkeypatch):
    """Activée, la route lit l'image et passe par la détection de visage.

    L'image unie ne contient aucun visage : réponse 200 sans verdict, et le
    modèle n'est pas appelé (la réponse avec visage est testée dans
    test_image_face_crop.py).
    """
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", True)
    predictor = _fake_predictor()
    monkeypatch.setattr(main_module, "get_predictor", lambda: predictor)
    r = client.post("/predict", files={"file": ("a.png", _png_bytes(), "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "no_face"
    assert "prediction" not in body
    assert body["image_size"] == [256, 256]
    predictor.predict.assert_not_called()


def test_url_route_works_as_before_when_enabled(client, main_module, monkeypatch):
    """Activée, la route d'URL applique de nouveau sa garde SSRF (400, pas 503)."""
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", True)
    r = client.post("/predict/image/url", json={"url": "http://127.0.0.1/a.jpg"})
    assert r.status_code == 400
    assert r.json()["detail"] == "The provided URL is not allowed."


def test_video_routes_not_affected(client, main_module, monkeypatch):
    """Suspendue ou non, les routes vidéo ne répondent jamais 503 pour ce motif."""
    for flag in (False, True):
        monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", flag)
        r1 = client.post("/predict/video", files={"file": ("a.txt", b"x", "text/plain")})
        r2 = client.post("/predict/video/url", json={"url": "http://127.0.0.1/a.mp4"})
        assert r1.status_code == 400, flag
        assert r2.status_code == 400, flag
        assert MESSAGE not in r1.text and MESSAGE not in r2.text


def test_other_routes_not_affected(client, main_module, monkeypatch):
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", False)
    for path in ("/health", "/info", "/metrics"):
        assert client.get(path).status_code == 200, path
