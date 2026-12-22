"""
Tests de l'analyse d'image avec recadrage du visage (E28)

L'image passe par la rotation EXIF et la conversion RGB, puis par le MTCNN de
l'analyseur vidéo (mêmes réglages) ; seul le plus grand visage est découpé,
converti par training_face_to_uint8 et envoyé au modèle. Sans visage :
abstention (status "no_face"), sans verdict, score ni Grad-CAM.

Uniquement des images SYNTHÉTIQUES (dégradés, bruit, aplats) : aucune image de
personne. Quand un visage est nécessaire, la détection de MTCNN est remplacée
par des boîtes fixes ; le découpage, la sélection et la conversion restent
ceux de facenet-pytorch et de DeepGuard. Aucun poids du modèle n'est chargé.
"""

import io
import logging
import re
import sys
import threading
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.video.analyzer import (  # noqa: E402
    EnhancedVideoAnalyzer,
    extract_largest_face,
    prepare_image_for_face_detection,
    training_face_to_uint8,
)

VERDICT_KEYS = {"is_deepfake", "prediction", "confidence", "probabilities", "explainability"}

# Trois boîtes de tailles différentes, volontairement dans le désordre :
# la plus grande est la deuxième (150 x 190 pixels).
BOXES = np.array(
    [[20.0, 30.0, 80.0, 100.0], [150.4, 40.6, 300.2, 230.9], [320.0, 200.0, 390.0, 290.0]]
)
LARGEST = [150, 40, 301, 231]


# ── Images synthétiques ─────────────────────────────────────────────────────

def gradient(width=400, height=300):
    x = np.linspace(0, 255, width, dtype=np.float32)[None, :]
    y = np.linspace(0, 255, height, dtype=np.float32)[:, None]
    arr = np.stack(
        [np.broadcast_to(x, (height, width)), np.broadcast_to(y, (height, width)),
         np.full((height, width), 128, np.float32)],
        axis=-1,
    ).astype(np.uint8)
    return Image.fromarray(arr, "RGB")


def noise(width=400, height=300, seed=0):
    rng = np.random.default_rng(seed)
    return Image.fromarray(rng.integers(0, 256, (height, width, 3), dtype=np.uint8), "RGB")


def to_bytes(image, fmt="PNG", **kwargs):
    buf = io.BytesIO()
    image.save(buf, format=fmt, **kwargs)
    return buf.getvalue()


def exif_rotated_jpeg(width=300, height=200, orientation=6):
    """JPEG stocké en paysage, avec une balise EXIF qui demande une rotation."""
    image = gradient(width, height)
    exif = Image.Exif()
    exif[0x0112] = orientation
    return to_bytes(image, "JPEG", exif=exif, quality=95)


# ── Détecteur et prédicteur de test ─────────────────────────────────────────

def video_detector():
    """Le MTCNN de l'analyseur vidéo, construit comme en production."""
    return EnhancedVideoAnalyzer(MagicMock(), device="cpu").face_detector


def detector_with_boxes(boxes):
    """MTCNN réel dont seule l'étape de détection rend des boîtes fixes."""
    detector = video_detector()
    boxes = np.asarray(boxes, dtype=np.float64)
    probs = np.full(len(boxes), 0.99)
    points = np.zeros((len(boxes), 5, 2))

    def fake_detect(img, landmarks=False):
        if landmarks:
            return boxes.copy(), probs.copy(), points.copy()
        return boxes.copy(), probs.copy()

    detector.detect = fake_detect
    return detector


def fake_predictor():
    predictor = MagicMock()
    predictor.predict.return_value = {
        "is_deepfake": False,
        "prediction": "REAL",
        "confidence": 0.9,
        "probabilities": {"real": 0.9, "fake": 0.1},
        "model_version": "ConvNeXt-Base v3",
        "explainability": {"heatmap_overlay_base64": "AAAA"},
    }
    return predictor


@pytest.fixture(scope="module")
def main_module():
    with patch("huggingface_hub.hf_hub_download"):
        import src.api.main as main

        yield main


@pytest.fixture
def client(main_module, monkeypatch):
    from fastapi.testclient import TestClient

    try:
        main_module.limiter.reset()
    except Exception:
        pass
    monkeypatch.setattr(main_module, "IMAGE_ANALYSIS_ENABLED", True)
    return TestClient(main_module.app, raise_server_exceptions=False)


@pytest.fixture
def predictor(main_module, monkeypatch):
    p = fake_predictor()
    monkeypatch.setattr(main_module, "get_predictor", lambda: p)
    return p


def post_image(client, data, name="image.png", mime="image/png"):
    return client.post("/predict", files={"file": (name, data, mime)})


# ── Même MTCNN que la vidéo ─────────────────────────────────────────────────

def test_detector_has_video_settings_and_keeps_largest_face():
    d = video_detector()
    assert (d.image_size, d.margin, d.min_face_size) == (224, 20, 40)
    assert list(d.thresholds) == [0.6, 0.7, 0.7]
    assert d.factor == 0.709
    assert d.post_process is True
    assert d.keep_all is False
    assert d.selection_method == "largest"


def test_image_route_uses_the_video_analyzer_detector(main_module):
    """L'image ne crée pas son propre MTCNN : elle prend celui de l'analyseur vidéo."""
    sentinel = object()
    fake_analyzer = MagicMock(face_detector=sentinel)
    with patch.object(main_module, "create_enhanced_video_analyzer", return_value=fake_analyzer) as f:
        assert main_module._get_face_detector("p") is sentinel
    f.assert_called_once_with("p", device="cpu")


def test_detector_refuses_other_selection():
    d = video_detector()
    d.keep_all = True
    with pytest.raises(ValueError):
        extract_largest_face(d, gradient())


# ── Rotation EXIF et conversion RGB avant la détection ──────────────────────

def test_rgba_is_composited_on_white():
    image = Image.new("RGBA", (100, 80), (10, 20, 30, 0))
    image.paste((200, 0, 0, 255), (0, 0, 50, 80))
    out = prepare_image_for_face_detection(image)
    assert out.mode == "RGB" and out.size == (100, 80)
    assert out.getpixel((10, 10)) == (200, 0, 0)
    assert out.getpixel((90, 10)) == (255, 255, 255)


@pytest.mark.parametrize("mode", ["L", "P", "CMYK", "LA", "I;16", "1"])
def test_other_modes_become_rgb(mode):
    out = prepare_image_for_face_detection(gradient(120, 90).convert(mode))
    assert out.mode == "RGB" and out.size == (120, 90)


def test_palette_with_transparency_becomes_rgb():
    image = gradient(120, 90).convert("P")
    image.info["transparency"] = 0
    out = prepare_image_for_face_detection(image)
    assert out.mode == "RGB" and out.size == (120, 90)


def test_exif_rotation_is_applied():
    image = Image.open(io.BytesIO(exif_rotated_jpeg(300, 200, orientation=6)))
    assert image.size == (300, 200)
    out = prepare_image_for_face_detection(image)
    assert out.size == (200, 300)
    assert out.mode == "RGB"


def test_rgb_without_exif_is_unchanged():
    image = gradient(120, 90)
    out = prepare_image_for_face_detection(image)
    assert np.array_equal(np.asarray(out), np.asarray(image))


# ── Découpage du plus grand visage ──────────────────────────────────────────

def test_largest_face_is_cut_like_mtcnn_forward():
    """Les étapes appelées une par une donnent le même visage que detector(image)."""
    image = noise(400, 300, seed=3)
    detector = detector_with_boxes(BOXES)
    out = extract_largest_face(detector, image)

    expected = training_face_to_uint8(detector(image))
    assert np.array_equal(np.asarray(out["face"]), expected)
    assert out["face"].size == (224, 224) and out["face"].mode == "RGB"
    assert out["faces_detected"] == 3
    assert out["box"] == LARGEST


def test_box_is_clipped_to_the_image():
    out = extract_largest_face(detector_with_boxes([[-5.5, -3.2, 60.4, 70.9]]), gradient(50, 60))
    assert out["box"] == [0, 0, 50, 60]
    assert all(isinstance(v, int) for v in out["box"])


@pytest.mark.parametrize("make", [gradient, noise], ids=["gradient", "noise"])
def test_real_mtcnn_finds_no_face_in_synthetic_images(make):
    out = extract_largest_face(video_detector(), make())
    assert out == {"faces_detected": 0, "face": None, "box": None}


# ── Route /predict : abstention sans visage ─────────────────────────────────

@pytest.mark.parametrize("make", [gradient, noise], ids=["gradient", "noise"])
def test_no_face_gives_no_verdict(client, predictor, make):
    r = post_image(client, to_bytes(make()))
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "no_face"
    assert body["faces_detected"] == 0
    assert set(body) == {"status", "faces_detected", "processing_time_ms",
                         "image_size", "filename", "file_size_kb"}
    assert not VERDICT_KEYS & set(body)
    predictor.predict.assert_not_called()


def test_no_face_is_not_counted_as_a_prediction(client, predictor, main_module):
    before = main_module.stats.total_predictions
    post_image(client, to_bytes(gradient()))
    assert main_module.stats.total_predictions == before


@pytest.mark.parametrize(
    "data,mime,size",
    [
        (to_bytes(Image.new("RGBA", (200, 150), (0, 0, 0, 0))), "image/png", [200, 150]),
        (to_bytes(gradient(200, 150).convert("L")), "image/png", [200, 150]),
        (to_bytes(gradient(200, 150).convert("P")), "image/png", [200, 150]),
        (to_bytes(gradient(200, 150).convert("CMYK"), "JPEG"), "image/jpeg", [200, 150]),
        (exif_rotated_jpeg(300, 200, 6), "image/jpeg", [200, 300]),
    ],
    ids=["rgba", "grayscale", "palette", "cmyk", "exif-rotation"],
)
def test_image_modes_go_through_detection(client, predictor, data, mime, size):
    r = post_image(client, data, name="image." + mime.split("/")[1], mime=mime)
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "no_face"
    assert body["image_size"] == size


def test_smallest_accepted_image(client, predictor):
    r = post_image(client, to_bytes(gradient(50, 50)))
    assert r.status_code == 200 and r.json()["status"] == "no_face"


def test_too_small_image_is_still_rejected(client, predictor):
    r = post_image(client, to_bytes(gradient(49, 49)))
    assert r.status_code == 400


def test_largest_allowed_image_time_and_memory(client, predictor):
    """4096 x 4096 : la requête aboutit ; temps et mémoire de pointe affichés (-s)."""
    psutil = pytest.importorskip("psutil")
    if psutil.virtual_memory().available < 1024 ** 3:
        pytest.skip("moins de 1,0 Go de mémoire libre : mesure non lancée")

    data = to_bytes(gradient(4096, 4096))
    assert len(data) <= 10 * 1024 * 1024
    process = psutil.Process()
    rss_start = process.memory_info().rss
    peak = [rss_start]
    done = threading.Event()

    def sample():
        while not done.is_set():
            peak[0] = max(peak[0], process.memory_info().rss)
            time.sleep(0.02)

    sampler = threading.Thread(target=sample)
    sampler.start()
    t0 = time.perf_counter()
    try:
        r = post_image(client, data)
    finally:
        elapsed = time.perf_counter() - t0
        done.set()
        sampler.join()

    assert r.status_code == 200
    assert r.json()["status"] == "no_face"
    assert r.json()["image_size"] == [4096, 4096]
    print(f"\n4096x4096: {elapsed:.2f} s, RSS {rss_start / 2**20:.0f} -> pic {peak[0] / 2**20:.0f} Mo")
    assert elapsed < 120


# ── Route /predict : un ou plusieurs visages ────────────────────────────────

def test_several_faces_only_the_largest_is_analysed(client, predictor, main_module, monkeypatch):
    detector = detector_with_boxes(BOXES)
    monkeypatch.setattr(main_module, "_get_face_detector", lambda p: detector)
    image = noise(400, 300, seed=5)

    r = post_image(client, to_bytes(image))
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["faces_detected"] == 3
    assert body["analysed_face_box"] == LARGEST
    assert body["selection_rule"] == "largest_face"
    assert body["image_size"] == [400, 300]
    assert body["prediction"] == "REAL" and "confidence" in body

    # Un seul appel au modèle, sur le visage découpé (224 x 224), Grad-CAM compris.
    predictor.predict.assert_called_once()
    sent, kwargs = predictor.predict.call_args[0][0], predictor.predict.call_args[1]
    assert sent.size == (224, 224) and sent.mode == "RGB"
    assert kwargs == {"include_gradcam": True}
    expected = training_face_to_uint8(detector_with_boxes(BOXES)(image))
    assert np.array_equal(np.asarray(sent), expected)


def test_single_face(client, predictor, main_module, monkeypatch):
    detector = detector_with_boxes([[100.0, 50.0, 200.0, 180.0]])
    monkeypatch.setattr(main_module, "_get_face_detector", lambda p: detector)
    body = post_image(client, to_bytes(noise())).json()
    assert body["faces_detected"] == 1
    assert body["analysed_face_box"] == [100, 50, 200, 180]


def test_gradcam_flag_is_forwarded(client, predictor, main_module, monkeypatch):
    monkeypatch.setattr(main_module, "_get_face_detector", lambda p: detector_with_boxes(BOXES))
    client.post("/predict?include_gradcam=false",
                files={"file": ("image.png", to_bytes(noise()), "image/png")})
    assert predictor.predict.call_args[1] == {"include_gradcam": False}


def test_logs_never_contain_the_filename(client, predictor, main_module, monkeypatch, caplog):
    caplog.set_level(logging.DEBUG)
    name = "nom-confidentiel-e28.png"
    post_image(client, to_bytes(gradient()), name=name)
    monkeypatch.setattr(main_module, "_get_face_detector", lambda p: detector_with_boxes(BOXES))
    post_image(client, to_bytes(noise()), name=name)
    assert caplog.records, "aucun journal capturé"
    assert name not in caplog.text and "confidentiel" not in caplog.text


# ── Route /predict/image/url ────────────────────────────────────────────────

def _post_url(client, content):
    import httpx

    def handler(request):
        return httpx.Response(200, headers={"content-type": "image/png"}, content=content)

    real_client = httpx.AsyncClient

    def fake_client(*args, **kwargs):
        kwargs["transport"] = httpx.MockTransport(handler)
        return real_client(*args, **kwargs)

    with patch("src.api.main.validate_public_url", side_effect=lambda u: u):
        with patch("httpx.AsyncClient", fake_client):
            return client.post("/predict/image/url",
                               json={"url": "https://public.example.com/photo.png"})


def test_url_route_no_face(client, predictor):
    r = _post_url(client, to_bytes(gradient()))
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "no_face"
    assert not VERDICT_KEYS & set(body)
    assert body["image_base64"] and body["image_mime"] == "image/png"
    predictor.predict.assert_not_called()


def test_url_route_largest_face(client, predictor, main_module, monkeypatch):
    monkeypatch.setattr(main_module, "_get_face_detector", lambda p: detector_with_boxes(BOXES))
    body = _post_url(client, to_bytes(noise())).json()
    assert body["status"] == "ok"
    assert body["faces_detected"] == 3 and body["analysed_face_box"] == LARGEST
    assert body["selection_rule"] == "largest_face"
    predictor.predict.assert_called_once()


# ── Frontend : clés de traduction et fin de la suspension ──────────────────

FRONTEND = ROOT / "frontend"

NEW_KEYS = {
    "result_image_limit": {
        "en": "Reliability not evaluated on photos independent of the training data.",
        "fr": "Fiabilité non évaluée sur des photos indépendantes des données d'entraînement.",
        "es": "Fiabilidad no evaluada en fotos independientes de los datos de entrenamiento.",
    },
    "result_no_face": {
        "en": "No face detected: DeepGuard does not give a verdict.",
        "fr": "Aucun visage détecté : DeepGuard ne rend pas de verdict.",
        "es": "No se detectó ningún rostro: DeepGuard no emite un veredicto.",
    },
    "result_faces_multiple": {
        "en": "Face analysed: the largest of {n} detected faces. The others were not analysed.",
        "fr": "Visage analysé : le plus grand parmi {n} visages détectés. Les autres n'ont pas été analysés.",
        "es": "Rostro analizado: el más grande de {n} rostros detectados. Los demás no se analizaron.",
    },
    "result_face_box_label": None,
    "explain_heatmap_face": None,
}


def _translations():
    text = (FRONTEND / "js" / "i18n.js").read_text(encoding="utf-8")
    starts = {lang: text.index(f"\n    {lang}: {{") for lang in ("en", "fr", "es")}
    end = text.index("\n};")
    order = sorted(starts, key=starts.get)
    blocks = {}
    for i, lang in enumerate(order):
        stop = starts[order[i + 1]] if i + 1 < len(order) else end
        block = text[starts[lang]:stop]
        blocks[lang] = dict(re.findall(r'^\s{8}([a-z0-9_]+): "((?:[^"\\]|\\.)*)"', block, re.M))
    return blocks


def test_new_keys_exist_in_all_three_languages():
    blocks = _translations()
    for key, texts in NEW_KEYS.items():
        for lang in ("en", "fr", "es"):
            assert blocks[lang].get(key), f"{key} manquante en {lang}"
            if texts:
                assert blocks[lang][key] == texts[lang], f"{key} ({lang})"


def test_every_key_used_by_the_image_scripts_is_translated():
    blocks = _translations()
    used = set()
    for name in ("results.js", "upload.js"):
        used |= set(re.findall(r"this\.t\('([a-z0-9_]+)'\)",
                               (FRONTEND / "js" / name).read_text(encoding="utf-8")))
    assert NEW_KEYS.keys() <= used
    for lang in ("en", "fr", "es"):
        missing = sorted(used - blocks[lang].keys())
        assert not missing, f"clés absentes en {lang} : {missing}"


def test_suspension_is_removed_from_the_frontend():
    app = (FRONTEND / "app.html").read_text(encoding="utf-8")
    upload = (FRONTEND / "js" / "upload.js").read_text(encoding="utf-8")
    api = (FRONTEND / "js" / "api.js").read_text(encoding="utf-8")
    css = (FRONTEND / "css" / "style.css").read_text(encoding="utf-8")
    i18n = (FRONTEND / "js" / "i18n.js").read_text(encoding="utf-8")
    assert "imageSuspendedNotice" not in app and "upload-disabled" not in app
    for element_id in ("imageInput", "imageUrlInput", "loadImageUrl"):
        tag = re.search(rf'<[^>]*id="{element_id}"[^>]*>', app).group(0)
        assert " disabled" not in tag, element_id
    assert "IMAGE_ANALYSIS_SUSPENDED" not in upload
    assert "imageSuspendedError" not in api
    assert "image-suspended-notice" not in css and "upload-disabled" not in css
    assert "image_suspended" not in i18n
    assert 'id="analysedFaceBox"' in app and 'id="analysedFaceNote"' in app
