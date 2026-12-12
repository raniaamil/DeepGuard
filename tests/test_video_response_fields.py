"""
Test des champs renvoyés par l'analyse vidéo

Objectif : le chemin du fichier temporaire du serveur ne doit apparaître nulle
part dans la réponse (succès comme échec), et le verdict doit toujours être
renvoyé. Classifieur factice : aucun poids n'est chargé.
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.video.analyzer import EnhancedVideoAnalyzer  # noqa: E402


class FixedPredictor:
    def predict(self, image, include_gradcam=False):
        return {
            'is_deepfake': False,
            'prediction': 'REAL',
            'confidence': 0.9,
            'probabilities': {'real': 0.9, 'fake': 0.1},
        }


def _analyzer():
    analyzer = EnhancedVideoAnalyzer(FixedPredictor(), device='cpu')
    box = np.array([[60.0, 40.0, 260.0, 200.0]])
    analyzer.face_detector.detect = lambda img, landmarks=False: (
        box, np.array([0.99]), np.zeros((1, 5, 2))
    )
    return analyzer


def test_resultat_video_sans_chemin_et_avec_verdict(tmp_path):
    video = tmp_path / "dossier_temporaire_confidentiel" / "v.avi"
    video.parent.mkdir()
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*'MJPG'), 10, (320, 240))
    frame = np.full((240, 320, 3), 100, dtype=np.uint8)
    for _ in range(12):
        writer.write(frame)
    writer.release()

    result = _analyzer().analyze_video_enhanced(str(video), max_frames=5, sample_rate=1)

    assert result['success'] is True
    assert result['prediction'] in ('REAL', 'FAKE')
    assert 'confidence' in result
    assert 'video_path' not in result
    assert 'dossier_temporaire_confidentiel' not in json.dumps(result, default=str)


def test_echec_video_sans_chemin(tmp_path):
    missing = tmp_path / "dossier_temporaire_confidentiel" / "absente.avi"

    result = _analyzer().analyze_video_enhanced(str(missing))

    assert result['success'] is False
    assert 'video_path' not in result
    assert 'dossier_temporaire_confidentiel' not in json.dumps(result, default=str)
