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
    assert appels["filename"] == "best_convnext_deepguard_v3.pth"
