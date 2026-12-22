"""
Tests de la conversion du visage MTCNN dans l'analyseur vidéo (E01)

Le modèle a été entraîné sur des visages enregistrés avec MTCNN post_process=True
puis torchvision ToPILImage : valeurs d'environ -1 à 1, multipliées par 255 et
converties en octets, les négatives s'enroulant. L'analyseur doit reproduire
cette conversion exactement. Ces tests vérifient que training_face_to_uint8 donne
les mêmes octets que ToPILImage et que l'ancien code de l'analyseur (avant le
commit f2372d2), et qu'elle est déterministe. Aucun poids n'est chargé.
"""

import sys
from pathlib import Path

import numpy as np
import pytest
import torch
from torchvision import transforms

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.video import analyzer as analyzer_module  # noqa: E402
from src.video.analyzer import EnhancedVideoAnalyzer, training_face_to_uint8  # noqa: E402


def _to_pil_bytes(face_tensor):
    """Conversion de l'entraînement : torchvision ToPILImage sur le tenseur."""
    return np.array(transforms.ToPILImage()(face_tensor))


def _old_code_bytes(face_tensor):
    """Ancien code de l'analyseur (f2372d2^), opération reproduite telle quelle."""
    face_array = face_tensor.permute(1, 2, 0).cpu().numpy()
    return (face_array * 255).astype(np.uint8)


def _random_tensors():
    gen = torch.Generator().manual_seed(1234)
    out = []
    for _ in range(8):
        # valeurs standardisées de MTCNN : environ de -1 à 1 (négatives incluses)
        out.append(torch.rand(3, 224, 224, generator=gen) * 2.0 - 1.0)
    # plus large que la plage habituelle, pour couvrir les cas limites
    out.append(torch.rand(3, 64, 64, generator=gen) * 2.2 - 1.1)
    return out


def _fixed_tensor():
    base = torch.tensor([-1.0, -0.999, -0.5, -0.25, -0.0039, -0.0, 0.0, 0.0039,
                         0.25, 0.5, 0.999, 1.0])
    return base.repeat(3 * 4).reshape(3, 4, 12)


@pytest.mark.parametrize("face", _random_tensors())
def test_identique_a_toPILImage_sur_tenseurs_aleatoires(face):
    assert (face < 0).any()
    assert np.array_equal(training_face_to_uint8(face), _to_pil_bytes(face))


def test_identique_a_toPILImage_sur_tenseur_fixe():
    face = _fixed_tensor()
    assert np.array_equal(training_face_to_uint8(face), _to_pil_bytes(face))


@pytest.mark.parametrize("face", _random_tensors())
def test_identique_a_l_ancien_code_sur_tenseurs_aleatoires(face):
    assert np.array_equal(training_face_to_uint8(face), _old_code_bytes(face))


def test_identique_a_l_ancien_code_sur_tenseur_fixe():
    face = _fixed_tensor()
    assert np.array_equal(training_face_to_uint8(face), _old_code_bytes(face))


def test_negatives_s_enroulent_modulo_256():
    face = torch.tensor([-1.0, -0.5, 0.0, 0.5, 1.0]).reshape(1, 1, 5).repeat(3, 1, 1)
    out = training_face_to_uint8(face)[0, :, 0]
    # -255 -> 1 ; -127.5 -> -127 (troncature) -> 129 ; 0 -> 0 ; 127 ; 255
    assert out.tolist() == [1, 129, 0, 127, 255]


def test_deterministe():
    face = _random_tensors()[0]
    first = training_face_to_uint8(face)
    second = training_face_to_uint8(face)
    assert first.dtype == np.uint8 and first.shape == (224, 224, 3)
    assert np.array_equal(first, second)


class RecordingPredictor:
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


def test_analyseur_utilise_post_process_true_et_la_conversion_d_entrainement(tmp_path):
    import cv2

    video = tmp_path / "v.avi"
    writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*'MJPG'), 10, (320, 240))
    assert writer.isOpened()
    for _ in range(6):
        writer.write(np.full((240, 320, 3), 100, dtype=np.uint8))
    writer.release()

    predictor = RecordingPredictor()
    analyzer = EnhancedVideoAnalyzer(predictor, device='cpu')
    assert analyzer.face_detector.post_process is True

    face = _random_tensors()[0]
    analyzer.face_detector = lambda img: face  # détection remplacée : seule la conversion est testée

    result = analyzer.analyze_video_enhanced(
        str(video), max_frames=3, sample_rate=1, include_thumbnails=False
    )
    assert result['success'] is True
    assert predictor.received
    expected = _to_pil_bytes(face)
    for received in predictor.received:
        assert np.array_equal(received, expected)
