"""
Tests des messages d'erreur génériques

Objectif : vérifier qu'une erreur interne ne renvoie jamais son texte brut au
client. Le texte d'une exception peut contenir un chemin de fichier ou une URL.
Les tests provoquent des erreurs dont le message contient un marqueur, puis
vérifient que ce marqueur n'apparaît nulle part dans la réponse. Aucun poids
n'est chargé.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api.inference_v3 import DeepfakeDetectorV3Enhanced  # noqa: E402
from src.api.utils import format_error_response  # noqa: E402
from src.video.analyzer import EnhancedVideoAnalyzer  # noqa: E402


MARKER = "/chemin/secret/fichier_prive.mp4"


class ExplodingPredictor:
    """Échoue à la première image, puis répond normalement."""

    def __init__(self, fail_always=True):
        self.fail_always = fail_always
        self.calls = 0

    def predict(self, image, include_gradcam=False):
        self.calls += 1
        if self.fail_always or self.calls == 1:
            raise RuntimeError(f"erreur interne {MARKER}")
        return {
            'is_deepfake': False,
            'prediction': 'REAL',
            'confidence': 0.9,
            'probabilities': {'real': 0.9, 'fake': 0.1},
        }


def _tiny_detector():
    """Détecteur minimal sans poids : petit réseau, Grad-CAM qui échoue."""
    from albumentations.pytorch import ToTensorV2
    import albumentations as A

    det = object.__new__(DeepfakeDetectorV3Enhanced)
    det.device = torch.device('cpu')
    det.model = torch.nn.Sequential(torch.nn.Flatten(), torch.nn.Linear(3 * 224 * 224, 2)).eval()
    det.transform = A.Compose([A.Resize(224, 224), A.Normalize(), ToTensorV2()])
    det.gradcam = object()

    def boom(*args, **kwargs):
        raise RuntimeError(f"échec Grad-CAM {MARKER}")

    det._generate_gradcam = boom
    return det


def test_gradcam_en_echec_ne_renvoie_pas_le_texte_brut():
    det = _tiny_detector()
    image = Image.fromarray(np.zeros((64, 64, 3), dtype=np.uint8))

    result = det.predict(image, include_gradcam=True)

    assert 'error' in result['explainability']
    assert MARKER not in json.dumps(result)


def test_video_illisible_ne_renvoie_pas_le_chemin(tmp_path):
    analyzer = EnhancedVideoAnalyzer(ExplodingPredictor(), device='cpu')
    missing = tmp_path / "inexistante_confidentielle.mp4"

    result = analyzer.analyze_video_enhanced(str(missing))

    assert result['success'] is False
    assert "inexistante_confidentielle" not in result['error']
    assert result['error'] == 'Video analysis failed.'


def test_erreur_sur_une_image_de_video_ne_renvoie_pas_le_texte_brut(tmp_path):
    import cv2

    video = tmp_path / "v.avi"
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*'MJPG'), 10, (320, 240))
    frame = np.full((240, 320, 3), 100, dtype=np.uint8)
    for _ in range(12):
        writer.write(frame)
    writer.release()

    analyzer = EnhancedVideoAnalyzer(ExplodingPredictor(fail_always=False), device='cpu')
    box = np.array([[60.0, 40.0, 260.0, 200.0]])
    analyzer.face_detector.detect = lambda img, landmarks=False: (
        box, np.array([0.99]), np.zeros((1, 5, 2))
    )

    result = analyzer.analyze_video_enhanced(str(video), max_frames=5, sample_rate=1)

    assert result['success'] is True
    errors = [t['error'] for t in result['timeline'] if 'error' in t]
    assert errors, "aucune erreur d'image enregistrée : le test ne vérifie rien"
    assert MARKER not in json.dumps(result, default=str)


def test_format_error_response_ne_renvoie_pas_le_message():
    out = format_error_response(ValueError(f"détail {MARKER}"))
    assert MARKER not in json.dumps(out)
