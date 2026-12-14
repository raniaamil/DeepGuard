"""
Test de la révision figée des poids

Objectif : vérifier que le chargement des poids demande une révision précise
du dépôt Hugging Face (40 caractères hexadécimaux) et non la dernière version.
hf_hub_download et le chargement du modèle sont simulés : aucun réseau, aucun
poids.
"""

import asyncio
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api import main  # noqa: E402


def test_revision_est_un_sha_de_40_caracteres_hexadecimaux():
    assert re.fullmatch(r"[0-9a-f]{40}", main.MODEL_REVISION)


def test_revision_transmise_a_hf_hub_download(tmp_path, monkeypatch):
    fake_model = tmp_path / "poids.pth"
    fake_model.write_bytes(b"x")
    appels = {}

    def faux_telechargement(**kwargs):
        appels.update(kwargs)
        return str(fake_model)

    monkeypatch.setattr(main, "hf_hub_download", faux_telechargement)
    monkeypatch.setattr(main, "get_predictor", lambda **kwargs: None)

    asyncio.run(main.startup_event())

    assert appels["revision"] == main.MODEL_REVISION
    assert appels["repo_id"] == "raniaamil/deepguard-convnext"
    assert appels["filename"] == "poids-propres/best_convnext_deepguard_v3_statedict.pth"


def test_chargement_des_poids_en_weights_only(tmp_path, monkeypatch):
    """Les poids sont lus avec torch.load(weights_only=True)."""
    import torch
    from src.api import inference_v3

    appels = {}

    def faux_load(path, **kwargs):
        appels.update(kwargs)
        return {"model_state_dict": {}}

    class ModeleFactice(torch.nn.Module):
        def __init__(self, *args, **kwargs):
            super().__init__()

        def load_state_dict(self, state_dict, *args, **kwargs):
            return None

    monkeypatch.setattr(inference_v3.torch, "load", faux_load)
    monkeypatch.setattr(inference_v3, "ConvNeXtDeepfakeDetector", ModeleFactice)

    detecteur = object.__new__(inference_v3.DeepfakeDetectorV3Enhanced)
    detecteur.device = torch.device("cpu")
    detecteur._load_model(str(tmp_path / "poids.pth"))

    assert appels.get("weights_only") is True
