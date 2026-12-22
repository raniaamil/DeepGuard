---
title: DeepGuard API
sdk: docker
pinned: false
---

#  DeepGuard — AI Deepfake Detection

<p align="center">
  <strong>Détection de deepfakes par intelligence artificielle avec carte d'attention Grad-CAM</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Model-ConvNeXt--Base-blueviolet" alt="Model">
  <img src="https://img.shields.io/badge/Parameters-89M-blue" alt="Parameters">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  <img src="https://img.shields.io/badge/Python-3.11-yellow" alt="Python">
</p>

---

##  Présentation

DeepGuard est une application complète de détection de deepfakes combinant un modèle ConvNeXt-Base entraîné sur 28 772 visages recadrés, répartis entre entraînement, validation et test, avec une API FastAPI et une interface web moderne. La carte d'attention Grad-CAM montre les zones qui ont le plus pesé dans la décision du modèle.

> **Analyse d'image** : l'image est redressée (rotation EXIF) puis passe par le même détecteur de visages que la vidéo (MTCNN). Seul le plus grand visage est recadré et analysé ; les autres ne sont ni analysés ni renvoyés, et la réponse indique le nombre de visages détectés et le cadre du visage analysé. Sans visage détecté, DeepGuard s'abstient : aucun verdict ni score. La fiabilité n'est pas évaluée sur des photos indépendantes des données d'entraînement.

** Démo live :** [deepguard.netlify.app](https://deep-guard.netlify.app)

---

##  Fonctionnalités

- **Analyse d'images** — Recadrage du visage (le plus grand si plusieurs), détection deepfake avec heatmap Grad-CAM sur ce visage, score de confiance et mise en avant de régions ; abstention si aucun visage
- **Analyse vidéo** — Analyse frame par frame avec timeline interactive, extraction des frames suspectes et analyse temporelle
- **Explicabilité** — Grad-CAM Visualization, interprétation de confiance et points clés
- **Multilingue** — Interface disponible en anglais, français et espagnol
- **API REST** — Endpoints documentés via Swagger pour intégration dans d'autres applications

---

##  Performances annoncées (non reproduites)

| Métrique   | Score annoncé |
|------------|---------------|
| Accuracy   | 98.05%   |
| Precision  | 98.21%   |
| Recall     | 98.84%   |
| F1 Score   | 98.52%   |
| AUC-ROC    | 0.9928   |

Ces chiffres ne sont pas reproduits : le jeu de test, le protocole et le script d'évaluation ne sont pas disponibles.

**Bases d'entraînement :** FaceForensics++ (vidéos originales YouTube et quatre méthodes de manipulation : Deepfakes, Face2Face, FaceSwap, NeuralTextures) et Celeb-DF v2.

Exploration initiale (notebook retiré, encore présent dans l'historique) : base Real and Fake Face Detection, CIPLAB, Yonsei University (Kaggle), licence CC BY-NC-SA 4.0. Non utilisée pour le modèle final.

---

##  Architecture technique

```
DeepGuard/
├── src/
│   ├── api/                    # Backend FastAPI
│   │   ├── main.py             # Endpoints API (image, vidéo, santé, métriques)
│   │   ├── inference_v3.py     # Modèle ConvNeXt-Base + prédiction
│   │   ├── gradcam.py          # Module Grad-CAM pour l'explicabilité
│   │   ├── utils.py            # Validation des fichiers
│   │   └── logger.py           # Configuration logging
│   └── video/
│       └── analyzer.py         # Analyseur vidéo avec MTCNN + timeline
├── frontend/                   # Interface web
│   ├── index.html              # Landing page
│   ├── app.html                # Application d'analyse
│   ├── css/style.css           # Styles (thème violet/noir)
│   └── js/
│       ├── api.js              # Client API
│       ├── upload.js           # Gestion uploads + barre de progression
│       ├── results.js          # Affichage résultats traduits
│       ├── i18n.js             # Traductions EN/FR/ES
│       ├── icons.js            # Icônes SVG professionnelles
│       ├── security.js         # Protection XSS, validation
│       └── main.js             # Initialisation app
├── Dockerfile                  # Image Docker pour le backend
├── requirements.txt            # Dépendances Python
├── app.py                      # Entry point Hugging Face Spaces
└── docs/
    └── architecture.md         # Documentation technique détaillée
```

> Pour une documentation détaillée de l'architecture, voir [`docs/architecture.md`](docs/architecture.md).

---

##  Installation et lancement

### Prérequis

- Python 3.11
- Les poids du modèle ConvNeXt-Base (fichier de poids seuls, environ 352 Mo, chargé avec `weights_only=True` à une révision figée) sont dans un dépôt Hugging Face privé : un jeton autorisé (`HF_TOKEN`) est nécessaire pour les télécharger

### Backend (API)

```bash
# Cloner le dépôt
git clone https://github.com/raniaamil/DeepGuard.git
cd DeepGuard

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Installer les dépendances
pip install -r requirements.txt

# Jeton Hugging Face ayant accès au dépôt privé des poids
export HF_TOKEN=your_token  # Linux/Mac
# $env:HF_TOKEN="your_token"  # Windows (PowerShell)

# Lancer l'API
python -m uvicorn src.api.main:app --port 7860
```

L'API sera accessible sur `http://localhost:7860`.

### Frontend

Le frontend est un site statique. Ouvrez `frontend/index.html` dans un navigateur, ou déployez le dossier `frontend/` sur Netlify, Vercel, ou tout hébergeur statique.

### Docker

```bash
docker build -t deepguard-api .
docker run -p 7860:7860 -e HF_TOKEN=your_token deepguard-api
```

---

##  Endpoints API

| Méthode | Endpoint              | Description                           |
|---------|-----------------------|---------------------------------------|
| GET     | `/health`             | État de santé de l'API                |
| GET     | `/info`               | Informations sur le modèle            |
| GET     | `/metrics`            | Statistiques d'utilisation            |
| POST    | `/predict`            | Analyser une image (+ Grad-CAM)       |
| POST    | `/predict/video`      | Analyser une vidéo (upload)           |
| POST    | `/predict/video/url`  | Analyser une vidéo depuis une URL     |
| GET     | `/video/info`         | Infos sur l'analyse vidéo             |

**Documentation interactive :** `/docs` (Swagger UI)

---

##  Stack technique

**Backend :** Python, FastAPI, PyTorch, timm (ConvNeXt-Base), OpenCV, facenet-pytorch (MTCNN), albumentations

**Frontend :** HTML5, CSS3 (custom design system), JavaScript vanilla, i18n maison

**Déploiement :** Hugging Face Spaces (backend Docker), Netlify (frontend statique)

**CI/CD :** GitHub Actions (déploiement automatique vers HF Spaces à chaque push sur main)

---

##  Licence

Code sous licence MIT. Le modèle entraîné est proposé uniquement pour un usage non lucratif ; les droits de réutilisation des poids ne sont pas établis.

DeepGuard ne doit pas être transformé en système d'IA à haut risque. En particulier, son utilisation pour évaluer la fiabilité d'une preuve dans une enquête ou des poursuites pénales, pour le compte d'une autorité répressive, est exclue.

Voir le fichier [LICENSE](LICENSE) pour la licence du code.

---

##  Auteure

**Rania AMIL** — Conceptrice Développeuse d'Applications · Aspirante Ingénieure ML

- GitHub : [github.com/raniaamil](https://github.com/raniaamil)
- LinkedIn : [linkedin.com/in/rania-amil](https://linkedin.com/in/rania-amil)
