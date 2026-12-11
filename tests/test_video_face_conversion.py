"""
Tests de la conversion du visage MTCNN dans l'analyseur vidéo

Objectif : vérifier que l'image remise au classifieur est bien le visage de la
vidéo, et non une image déformée. MTCNN avec post_process=True renvoie des
valeurs d'environ -1 à 1 ; les convertir comme du 0-1 en octets déformait les
couleurs. Le test passe par le vrai MTCNN et le vrai analyseur, avec un
classifieur factice : aucun poids n'est chargé. La détection est remplacée par
une boîte fixe, car seule la conversion est testée.
"""

import sys
from pathlib import Path

import cv2
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.video.analyzer import EnhancedVideoAnalyzer  # noqa: E402


# Couleur unie (RGB) : le visage reçu doit garder cette couleur.
COLOR_RGB = (40, 80, 160)


class RecordingPredictor:
    """Classifieur factice : garde les images reçues, renvoie un résultat fixe."""

    def __init__(self):
        self.received = []

    def predict(self, image, include_gradcam=False):
        self.received.append(np.array(image))
        return {
            'is_deepfake': False,
            'prediction': 'REAL',
            'confidence': 0.9,
            'probabilities': {'real': 0.9, 'fake': 0.1},
        }


def _make_video(path: Path, n_frames: int = 12) -> None:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'MJPG'), 10, (320, 240))
    assert writer.isOpened()
    frame_bgr = np.zeros((240, 320, 3), dtype=np.uint8)
    frame_bgr[:, :] = COLOR_RGB[::-1]
    for _ in range(n_frames):
        writer.write(frame_bgr)
    writer.release()


def test_visage_remis_au_classifieur_garde_ses_couleurs(tmp_path):
    video = tmp_path / "unie.avi"
    _make_video(video)

    predictor = RecordingPredictor()
    analyzer = EnhancedVideoAnalyzer(predictor, device='cpu')

    # Détection remplacée par une boîte fixe ; l'extraction du visage
    # (recadrage et post_process) reste celle de MTCNN.
    box = np.array([[60.0, 40.0, 260.0, 200.0]])
    points = np.zeros((1, 5, 2))
    analyzer.face_detector.detect = lambda img, landmarks=False: (
        box, np.array([0.99]), points
    )

    result = analyzer.analyze_video_enhanced(
        str(video), max_frames=5, sample_rate=1, include_thumbnails=False
    )

    assert result['success'] is True
    assert predictor.received, "le classifieur n'a reçu aucune image"

    expected = np.array(COLOR_RGB, dtype=float)
    for face in predictor.received:
        assert face.shape == (224, 224, 3)
        mean_color = face.reshape(-1, 3).mean(axis=0)
        # Tolérance pour la compression de la vidéo de test
        assert np.abs(mean_color - expected).max() < 10, (
            f"couleur du visage déformée : {mean_color} au lieu de {expected}"
        )
