/**
 * DeepGuard - Internationalization (i18n) 
 * Supported languages: EN, FR, ES
 */

const translations = {
    en: {
        // Navigation
        nav_features: "Features",
        nav_about: "About",
        nav_contact: "Contact",
        nav_try_now: "Try Now →",
        nav_back_home: "← Back to Home",

        // Hero Section
        hero_title_1: "Detect",
        hero_title_2: "Deepfakes",
        hero_title_3: "with AI",
        hero_subtitle: "Advanced ConvNeXt-Base model. Analyze images and videos: the Grad-CAM attention map shows the areas that weighed most in the model's decision.",
        hero_stat_training: "Training Images",
        hero_btn_try: "Try DeepGuard",
        hero_btn_learn: "Learn More",
        hero_badge_authentic: "NO SIGN DETECTED",
        hero_badge_manipulated: "POSSIBLE SIGNS",
        hero_bar_authenticity: "Authenticity",
        hero_bar_manipulation: "Manipulation",
        hero_demo_notice: "Sample display (made-up values)",
        usage_intended: "Intended use: DeepGuard is a free, non-profit verification tool for the general public. It helps spot possible signs of face manipulation in an image or video.",
        usage_forbidden: "Unauthorized uses: investigations (police, judicial or private), evidence before a court or an administration, any commercial or paid use.",
        usage_high_risk: "DeepGuard must not be turned into a high-risk AI system. In particular, using it to evaluate the reliability of evidence in a criminal investigation or prosecution, for or on behalf of a law enforcement authority, is excluded.",

        // Features Section
        features_title: "Cutting-Edge Technology",
        feature_convnext_title: "ConvNeXt-Base",
        feature_convnext_desc: "89M parameter state-of-the-art model trained on FaceForensics++ and Celeb-DF datasets",
        feature_gradcam_title: "Grad-CAM Heatmaps",
        feature_gradcam_desc: "The attention map shows the areas that weighed most in the model's decision",
        feature_video_title: "Video Timeline",
        feature_video_desc: "Frame-by-frame analysis with interactive timeline visualization",
        feature_region_title: "Region Detection",
        feature_region_desc: "Highlighting of the regions that weighed most in the model's decision",
        feature_confidence_title: "Confidence Scoring",
        feature_confidence_desc: "Detailed probability distributions with interpretable confidence levels",

        // About Section
        about_title: "About DeepGuard",
        about_p1: "DeepGuard is a cutting-edge deepfake detection system built with modern AI techniques. It uses a ConvNeXt-Base architecture trained on 28,772 face crops split between training, validation and test from FaceForensics++ and Celeb-DF datasets.",
        about_p2: "With Grad-CAM, the attention map shows the areas that weighed most in the model's decision. For videos, the frame-by-frame timeline shows the frames the model flagged.",
        about_role: "Aspiring ML Engineer",
        about_education: "MsC Computer Science & Data Science",

        // Contact Section
        contact_title: "Get in Touch",
        contact_subtitle: "Have feedback, found a bug, or want to suggest a feature? I'd love to hear from you!",
        contact_report_link: "Report a detection error",
        contact_report_subject: "DeepGuard – detection error",
        contact_report_note: "Describe the problem without attaching any personal photo or video.",
        privacy_title: "Privacy",
        privacy_media: "Images you send are analyzed and then not kept: the largest ones go through a temporary file, deleted after the analysis. Videos are written to a temporary folder, deleted after the analysis. If you provide a URL, the server downloads the media to analyze it.",
        privacy_logs: "The application's technical logs only record the media type, its size and the outcome of the operation, without any file name or URL. This change applies to new logs; how long the host keeps older logs is not known.",
        privacy_hosting: "The analysis is hosted by Hugging Face, on servers located in the United States; the website is hosted by Netlify; fonts are loaded from Google Fonts. These providers may keep their own technical logs (including your IP address), under their own terms.",
        privacy_cookies: "No cookies or audience measurement: only the chosen language is saved in your browser. Global usage counters, without personal data, are publicly visible.",
        privacy_contact_label: "Contact:",

        // Footer
        footer_copyright: "© 2025 DeepGuard. Created by Rania AMIL.",
        footer_license: "Code under the MIT license. The trained model is offered for non-profit use only; the rights to reuse the weights are not established.",
        footer_privacy: "Privacy",

        // App Page
        app_title: "AI Deepfake Detection",
        app_subtitle: "Upload an image or video to look for possible signs of deepfake manipulation, with an attention map",
        tab_image: "Image Analysis",
        tab_video: "Video Analysis",

        // Upload Section
        upload_image_title: "Drop an image here or click to browse",
        upload_image_formats: "Supported: JPG, PNG, WebP, BMP • Max 10MB",
        upload_video_title: "Drop a video here or click to browse",
        upload_video_formats: "Supported: MP4, AVI, MOV, WebM, MKV • Max 50MB",
        upload_btn_image: "Choose Image",
        upload_btn_video: "Choose Video",
        upload_or: "OR",
        upload_url_image: "Paste image URL here...",
        upload_url_video: "Paste direct video URL (.mp4, .webm)...",
        upload_load_url: "Load URL",

        // Results
        result_uploaded_image: "Uploaded Image",
        result_uploaded_video: "Uploaded Video",
        result_analysis: "Analysis Result",
        result_reset: "Reset",
        result_analyze_image: "ANALYZE IMAGE",
        result_analyze_video: "ANALYZE VIDEO",
        result_placeholder: "Click \"Analyze\" to start detection",
        result_preview_after_analysis: "Preview available after analysis",
        result_image_from_url: "Image from URL",
        result_real: "The model did not detect signs of manipulation",
        result_fake: "The model detected possible signs of manipulation",
        result_warning: "The model can be wrong. This result is not enough to establish the authenticity of the media.",
        result_image_limit: "Reliability not evaluated on photos independent of the training data.",
        result_no_face: "No face detected: DeepGuard does not give a verdict.",
        result_faces_multiple: "Face analysed: the largest of {n} detected faces. The others were not analysed.",
        result_face_box_label: "Analysed face",

        // Explainability
        explain_confidence: "Confidence Level",
        explain_probability: "Probability Distribution",
        explain_heatmap: "Attention Heatmap (Grad-CAM)",
        explain_heatmap_face: "This heatmap covers only the analysed face.",
        explain_regions: "Highlighted Regions",
        explain_findings: "Key Findings",
        explain_recommendation: "Recommendation",
        explain_low_attention: "Low attention",
        explain_high_attention: "High attention",
        explain_prob_real: "No sign detected",
        explain_prob_fake: "Possible signs",
        explain_position: "Position",
        explain_intensity: "Intensity",

        // Video Timeline
        timeline_title: "Frame-by-Frame Analysis",
        timeline_real: "No sign detected",
        timeline_fake: "Possible signs",
        timeline_no_face: "No face",
        timeline_frames: "Frames Analyzed",
        timeline_faces: "Faces Detected",
        timeline_fake_pct: "Frames with possible signs",
        timeline_time: "Processing Time",
        suspicious_title: "Most Suspicious Frames",

        // How It Works
        how_title: "How DeepGuard Works",
        how_convnext_title: "ConvNeXt-Base Model",
        how_convnext_desc: "89M parameter deep neural network trained on 28,772 face crops split between training, validation and test from FaceForensics++ and Celeb-DF datasets.",
        how_gradcam_title: "Grad-CAM Visualization",
        how_gradcam_desc: "The attention map shows the areas that weighed most in the model's decision.",
        how_multi_title: "Multi-Method Detection",
        how_multi_desc: "Trained to detect Deepfakes, Face2Face, FaceSwap, NeuralTextures, and Celeb-DF manipulation methods.",
        how_confidence_title: "Confidence Scoring",
        how_confidence_desc: "Get the probability distribution and the model's confidence level for each prediction. This level does not guarantee that the result is correct.",
        how_video_title: "Video Analysis Process",
        how_frame_title: "Frame Extraction",
        how_frame_desc: "Up to 30 frames are sampled from the video to ensure comprehensive coverage while maintaining speed.",
        how_face_title: "Face Detection",
        how_face_desc: "MTCNN detects and extracts faces from each frame for individual analysis.",
        how_timeline_title: "Timeline Analysis",
        how_timeline_desc: "See frame-by-frame predictions visualized on an interactive timeline.",
        how_suspicious_title: "Suspicious Frame Detection",
        how_suspicious_desc: "The most suspicious frames are highlighted for closer inspection.",

        // Limitations
        limitations_title: "Limitations",
        limitation_1: "Works best on frontal faces",
        limitation_2: "May be less accurate on heavily compressed images",
        limitation_3: "Optimized for face manipulation detection",
        limitation_4: "New manipulation techniques may not be detected",

        // Loading
        loading_analyzing: "Analyzing...",
        loading_wait: "This may take a few moments",
        loading_image: "Generating Grad-CAM heatmap and predictions",
        loading_video: "Extracting frames and detecting faces",
        loading_url: "Loading from URL...",
        loading_step_upload: "Uploading file...",
        loading_step_extracting: "Extracting frames...",
        loading_step_faces: "Detecting faces...",
        loading_step_analyzing: "Analyzing frames...",
        loading_step_processing: "Processing image...",
        loading_step_gradcam: "Generating Grad-CAM...",
        loading_step_generating: "Generating results...",
        loading_step_done: "Done!",
        loading_dont_leave: "Please don't close this page",
        loading_almost_there: "Almost there, hang tight...",
        loading_final_steps: "Final steps, just a moment...",

        // Video Info
        video_info: "Video Information",
        video_duration: "Duration",
        video_fps: "FPS",
        video_resolution: "Resolution",

        // Error messages
        error_no_image: "No image selected.",
        error_no_video: "No video selected.",
        error_invalid_url: "Invalid URL format.",
        error_load_image: "Error loading image from URL.",
        error_load_video: "Error loading video from URL.",
        error_analysis_image: "Image analysis error.",
        error_analysis_video: "Video analysis error.",

        // Recommendations - Real
        rec_real_high: "The model did not detect signs of manipulation.",
        rec_real_medium: "The model did not detect clear signs of manipulation, with moderate confidence.",
        rec_real_low: "The model leans toward authenticity but with limited confidence. Manual review recommended.",
        
        // Recommendations - Fake
        rec_fake_high: "The model detected possible signs of manipulation. Check this media by other means before treating it as authentic.",
        rec_fake_medium: "The model detected possible signs of manipulation. Additional verification is advised.",
        rec_fake_low: "The model detected possible signs of manipulation, with limited confidence. A professional analysis may be needed.",

        // Confidence interpretation (dynamic results)
        conf_very_high: "Very high confidence.",
        conf_high: "High confidence",
        conf_moderate: "Moderate confidence",
        conf_low: "Low confidence.",
        conf_uncertain: "Very uncertain.",
        conf_desc_very_high: "The model is very confident in its prediction.",
        conf_desc_high: "The model is confident in its prediction.",
        conf_desc_moderate: "The model leans toward this prediction but with some uncertainty.",
        conf_desc_low: "The model is uncertain; the result should be interpreted with caution.",
        conf_desc_uncertain: "The model cannot make a reliable determination.",

        // Explanation key points
        kp_attention_map: "Areas the model looked at: see the attention map.",
        kp_attention_wide: "The attention map covers a large area of the image.",
        kp_regions_count: "Regions highlighted by the attention map:",

        // Video interpretation key points
        vi_fake_entire: "The model detected possible signs of manipulation throughout the entire video.",
        vi_fake_majority: "The model detected possible signs of manipulation in the majority of analyzed frames.",
        vi_fake_partial: "The model detected possible signs of manipulation in certain portions of the video.",
        vi_fake_segments: "Suspicious segments identified:",
        vi_real_clean: "The model did not detect signs of manipulation.",
        vi_real_ambiguous: "The model did not detect clear signs of manipulation, although some frames were flagged.",

        // Video confidence levels
        vi_conf_very_high: "Very high confidence",
        vi_conf_high: "High confidence",
        vi_conf_moderate: "Moderate confidence",
        vi_conf_low: "Low confidence",

        // Video recommendations
        vi_rec_fake_high: "The model detected possible signs of manipulation in this video. Check it by other means before treating it as authentic.",
        vi_rec_fake_medium: "The model detected possible signs of manipulation. A thorough manual review is recommended.",
        vi_rec_fake_low: "The model detected possible signs of manipulation, with limited confidence. An expert review is recommended.",
        vi_rec_real_high: "The model did not detect signs of manipulation.",
        vi_rec_real_medium: "The model did not detect clear signs of manipulation, with moderate confidence.",
        vi_rec_real_low: "The model leans toward authenticity but with limited confidence. Further analysis may be helpful.",

        // Misc dynamic
        no_thumbnail: "No thumbnail",
        deepfake_detected: "Possible signs of manipulation",
        authentic_image: "No sign of manipulation detected in the image",
        authentic_video: "No sign of manipulation detected in the video"
    },

    fr: {
        // Navigation
        nav_features: "Fonctionnalités",
        nav_about: "À propos",
        nav_contact: "Contact",
        nav_try_now: "Essayer →",
        nav_back_home: "← Retour à l'accueil",

        // Hero Section
        hero_title_1: "Détectez les",
        hero_title_2: "Deepfakes",
        hero_title_3: "avec l'IA",
        hero_subtitle: "Modèle ConvNeXt-Base avancé. Analysez images et vidéos : la carte d'attention Grad-CAM montre les zones qui ont le plus pesé dans la décision du modèle.",
        hero_stat_training: "Images d'entraînement",
        hero_btn_try: "Essayer DeepGuard",
        hero_btn_learn: "En savoir plus",
        hero_badge_authentic: "AUCUN SIGNE DÉTECTÉ",
        hero_badge_manipulated: "SIGNES POSSIBLES",
        hero_bar_authenticity: "Authenticité",
        hero_bar_manipulation: "Manipulation",
        hero_demo_notice: "Exemple d'affichage (valeurs fictives)",
        usage_intended: "Usage prévu : DeepGuard est un outil gratuit et non lucratif de vérification, destiné au grand public. Il aide à repérer des signes possibles de manipulation d'un visage dans une image ou une vidéo.",
        usage_forbidden: "Usages non autorisés : enquête (policière, judiciaire ou privée), preuve devant un tribunal ou une administration, tout usage commercial ou rémunéré.",
        usage_high_risk: "DeepGuard ne doit pas être transformé en système d'IA à haut risque. En particulier, son utilisation pour évaluer la fiabilité d'une preuve dans une enquête ou des poursuites pénales, pour le compte d'une autorité répressive, est exclue.",

        // Features Section
        features_title: "Technologie de Pointe",
        feature_convnext_title: "ConvNeXt-Base",
        feature_convnext_desc: "Modèle état de l'art de 89M paramètres entraîné sur FaceForensics++ et Celeb-DF",
        feature_gradcam_title: "Heatmaps Grad-CAM",
        feature_gradcam_desc: "La carte d'attention montre les zones qui ont le plus pesé dans la décision du modèle",
        feature_video_title: "Timeline Vidéo",
        feature_video_desc: "Analyse image par image avec visualisation interactive de la timeline",
        feature_region_title: "Détection de Régions",
        feature_region_desc: "Mise en avant des régions qui ont le plus pesé dans la décision du modèle",
        feature_confidence_title: "Score de Confiance",
        feature_confidence_desc: "Distributions de probabilités détaillées avec niveaux de confiance interprétables",

        // About Section
        about_title: "À propos de DeepGuard",
        about_p1: "DeepGuard est un système de détection de deepfakes de pointe construit avec des techniques d'IA modernes. Il utilise une architecture ConvNeXt-Base entraînée sur 28 772 visages recadrés répartis entre entraînement, validation et test de FaceForensics++ et Celeb-DF.",
        about_p2: "Avec Grad-CAM, la carte d'attention montre les zones qui ont le plus pesé dans la décision du modèle. Pour les vidéos, la timeline image par image montre les images que le modèle a signalées.",
        about_role: "Aspirante Ingénieure ML",
        about_education: "Master Informatique & Data Science",

        // Contact Section
        contact_title: "Me Contacter",
        contact_subtitle: "Un retour, un bug trouvé, ou une suggestion de fonctionnalité ? J'adorerais vous entendre !",
        contact_report_link: "Signaler une erreur de détection",
        contact_report_subject: "DeepGuard – erreur de détection",
        contact_report_note: "Décrivez le problème sans joindre de photo ni de vidéo personnelle.",
        privacy_title: "Confidentialité",
        privacy_media: "Les images envoyées sont analysées puis ne sont pas conservées : les plus lourdes passent par un fichier temporaire, supprimé après l'analyse. Les vidéos sont écrites dans un dossier temporaire, supprimé après l'analyse. Si vous donnez une URL, le serveur télécharge le média pour l'analyser.",
        privacy_logs: "Les journaux techniques de l'application n'enregistrent que le type de média, sa taille et le résultat de l'opération, sans nom de fichier ni URL. Ce changement concerne les nouveaux journaux ; la durée de conservation des anciens journaux chez l'hébergeur n'est pas connue.",
        privacy_hosting: "L'analyse est hébergée par Hugging Face, sur des serveurs situés aux États-Unis ; le site est hébergé par Netlify ; les polices sont chargées depuis Google Fonts. Ces prestataires peuvent tenir leurs propres journaux techniques (dont l'adresse IP), selon leurs conditions.",
        privacy_cookies: "Aucun cookie ni mesure d'audience : seule la langue choisie est enregistrée dans votre navigateur. Des compteurs globaux d'utilisation, sans donnée personnelle, sont visibles publiquement.",
        privacy_contact_label: "Contact :",

        // Footer
        footer_copyright: "© 2025 DeepGuard. Créé par Rania AMIL.",
        footer_license: "Code sous licence MIT. Le modèle entraîné est proposé uniquement pour un usage non lucratif ; les droits de réutilisation des poids ne sont pas établis.",
        footer_privacy: "Confidentialité",

        // App Page
        app_title: "Détection de Deepfakes par IA",
        app_subtitle: "Téléchargez une image ou vidéo pour rechercher des signes possibles de manipulation deepfake, avec une carte d'attention",
        tab_image: "Analyse d'Image",
        tab_video: "Analyse Vidéo",

        // Upload Section
        upload_image_title: "Déposez une image ici ou cliquez pour parcourir",
        upload_image_formats: "Formats : JPG, PNG, WebP, BMP • Max 10Mo",
        upload_video_title: "Déposez une vidéo ici ou cliquez pour parcourir",
        upload_video_formats: "Formats : MP4, AVI, MOV, WebM, MKV • Max 50Mo",
        upload_btn_image: "Choisir une image",
        upload_btn_video: "Choisir une vidéo",
        upload_or: "OU",
        upload_url_image: "Collez l'URL de l'image ici...",
        upload_url_video: "Collez l'URL directe de la vidéo (.mp4, .webm)...",
        upload_load_url: "Charger l'URL",

        // Results
        result_uploaded_image: "Image téléchargée",
        result_uploaded_video: "Vidéo téléchargée",
        result_analysis: "Résultat de l'analyse",
        result_reset: "Réinitialiser",
        result_analyze_image: "ANALYSER L'IMAGE",
        result_analyze_video: "ANALYSER LA VIDÉO",
        result_placeholder: "Cliquez sur \"Analyser\" pour lancer la détection",
        result_preview_after_analysis: "Aperçu disponible après l'analyse",
        result_image_from_url: "Image depuis URL",
        result_real: "Le modèle n'a pas détecté de signe de manipulation",
        result_fake: "Le modèle a détecté des signes possibles de manipulation",
        result_warning: "Le modèle peut se tromper. Ce résultat ne suffit pas à établir l'authenticité du média.",
        result_image_limit: "Fiabilité non évaluée sur des photos indépendantes des données d'entraînement.",
        result_no_face: "Aucun visage détecté : DeepGuard ne rend pas de verdict.",
        result_faces_multiple: "Visage analysé : le plus grand parmi {n} visages détectés. Les autres n'ont pas été analysés.",
        result_face_box_label: "Visage analysé",

        // Explainability
        explain_confidence: "Niveau de Confiance",
        explain_probability: "Distribution des Probabilités",
        explain_heatmap: "Carte de Chaleur (Grad-CAM)",
        explain_heatmap_face: "Cette carte de chaleur concerne uniquement le visage analysé.",
        explain_regions: "Régions mises en avant",
        explain_findings: "Points Clés",
        explain_recommendation: "Recommandation",
        explain_low_attention: "Faible attention",
        explain_high_attention: "Forte attention",
        explain_prob_real: "Aucun signe détecté",
        explain_prob_fake: "Signes possibles",
        explain_position: "Position",
        explain_intensity: "Intensité",

        // Video Timeline
        timeline_title: "Analyse Image par Image",
        timeline_real: "Aucun signe détecté",
        timeline_fake: "Signes possibles",
        timeline_no_face: "Pas de visage",
        timeline_frames: "Images analysées",
        timeline_faces: "Visages détectés",
        timeline_fake_pct: "Images avec signes possibles",
        timeline_time: "Temps de traitement",
        suspicious_title: "Images les Plus Suspectes",

        // How It Works
        how_title: "Comment fonctionne DeepGuard",
        how_convnext_title: "Modèle ConvNeXt-Base",
        how_convnext_desc: "Réseau de neurones profond de 89M paramètres entraîné sur 28 772 visages recadrés répartis entre entraînement, validation et test de FaceForensics++ et Celeb-DF.",
        how_gradcam_title: "Visualisation Grad-CAM",
        how_gradcam_desc: "La carte d'attention montre les zones qui ont le plus pesé dans la décision du modèle.",
        how_multi_title: "Détection Multi-Méthodes",
        how_multi_desc: "Entraîné pour détecter Deepfakes, Face2Face, FaceSwap, NeuralTextures et les méthodes de manipulation Celeb-DF.",
        how_confidence_title: "Score de Confiance",
        how_confidence_desc: "Obtenez la distribution des probabilités et le niveau de confiance du modèle pour chaque prédiction. Ce niveau ne garantit pas que le résultat est juste.",
        how_video_title: "Processus d'Analyse Vidéo",
        how_frame_title: "Extraction d'Images",
        how_frame_desc: "Jusqu'à 30 images sont échantillonnées de la vidéo pour assurer une couverture complète tout en maintenant la vitesse.",
        how_face_title: "Détection de Visages",
        how_face_desc: "MTCNN détecte et extrait les visages de chaque image pour une analyse individuelle.",
        how_timeline_title: "Analyse de la Timeline",
        how_timeline_desc: "Visualisez les prédictions image par image sur une timeline interactive.",
        how_suspicious_title: "Détection d'Images Suspectes",
        how_suspicious_desc: "Les images les plus suspectes sont mises en évidence pour une inspection approfondie.",

        // Limitations
        limitations_title: "Limitations",
        limitation_1: "Fonctionne mieux sur les visages de face",
        limitation_2: "Peut être moins précis sur les images fortement compressées",
        limitation_3: "Optimisé pour la détection de manipulation faciale",
        limitation_4: "Les nouvelles techniques de manipulation peuvent ne pas être détectées",

        // Loading
        loading_analyzing: "Analyse en cours...",
        loading_wait: "Cela peut prendre quelques instants",
        loading_image: "Génération de la heatmap Grad-CAM et des prédictions",
        loading_video: "Extraction des images et détection des visages",
        loading_url: "Chargement depuis l'URL...",
        loading_step_upload: "Envoi du fichier...",
        loading_step_extracting: "Extraction des images...",
        loading_step_faces: "Détection des visages...",
        loading_step_analyzing: "Analyse des images...",
        loading_step_processing: "Traitement de l'image...",
        loading_step_gradcam: "Génération du Grad-CAM...",
        loading_step_generating: "Génération des résultats...",
        loading_step_done: "Terminé !",
        loading_dont_leave: "Merci de ne pas fermer cette page",
        loading_almost_there: "Presque terminé, patientez...",
        loading_final_steps: "Dernières étapes, un instant...",

        // Video Info
        video_info: "Informations Vidéo",
        video_duration: "Durée",
        video_fps: "IPS",
        video_resolution: "Résolution",

        // Error messages
        error_no_image: "Aucune image sélectionnée.",
        error_no_video: "Aucune vidéo sélectionnée.",
        error_invalid_url: "Format d'URL invalide.",
        error_load_image: "Erreur lors du chargement de l'image depuis l'URL.",
        error_load_video: "Erreur lors du chargement de la vidéo depuis l'URL.",
        error_analysis_image: "Erreur d'analyse de l'image.",
        error_analysis_video: "Erreur d'analyse de la vidéo.",

        // Recommendations - Real
        rec_real_high: "Le modèle n'a pas détecté de signe de manipulation.",
        rec_real_medium: "Le modèle n'a pas détecté de signe net de manipulation, avec une confiance modérée.",
        rec_real_low: "Le modèle penche vers l'authenticité mais avec une confiance limitée. Une vérification manuelle est recommandée.",
        
        // Recommendations - Fake
        rec_fake_high: "Le modèle a détecté des signes possibles de manipulation. Vérifiez ce média par d'autres moyens avant de le considérer comme authentique.",
        rec_fake_medium: "Le modèle a détecté des signes possibles de manipulation. Une vérification supplémentaire est conseillée.",
        rec_fake_low: "Le modèle a détecté des signes possibles de manipulation, avec une confiance limitée. Une analyse professionnelle peut être nécessaire.",

        // Confidence interpretation (dynamic results)
        conf_very_high: "Confiance très élevée.",
        conf_high: "Confiance élevée",
        conf_moderate: "Confiance modérée",
        conf_low: "Confiance faible.",
        conf_uncertain: "Très incertain.",
        conf_desc_very_high: "Le modèle est très confiant dans sa prédiction.",
        conf_desc_high: "Le modèle est confiant dans sa prédiction.",
        conf_desc_moderate: "Le modèle penche vers cette prédiction mais avec une certaine incertitude.",
        conf_desc_low: "Le modèle est incertain ; le résultat doit être interprété avec prudence.",
        conf_desc_uncertain: "Le modèle ne peut pas faire de détermination fiable.",

        // Explanation key points
        kp_attention_map: "Zones regardées par le modèle : voir la carte d'attention.",
        kp_attention_wide: "La carte d'attention couvre une zone étendue de l'image.",
        kp_regions_count: "Régions mises en avant par la carte d'attention :",

        // Video interpretation key points
        vi_fake_entire: "Le modèle a détecté des signes possibles de manipulation tout au long de la vidéo.",
        vi_fake_majority: "Le modèle a détecté des signes possibles de manipulation dans la majorité des images analysées.",
        vi_fake_partial: "Le modèle a détecté des signes possibles de manipulation dans certaines portions de la vidéo.",
        vi_fake_segments: "Segments suspects identifiés :",
        vi_real_clean: "Le modèle n'a pas détecté de signe de manipulation.",
        vi_real_ambiguous: "Le modèle n'a pas détecté de signe net de manipulation, même si certaines images ont été signalées.",

        // Video confidence levels
        vi_conf_very_high: "Confiance très élevée",
        vi_conf_high: "Confiance élevée",
        vi_conf_moderate: "Confiance modérée",
        vi_conf_low: "Confiance faible",

        // Video recommendations
        vi_rec_fake_high: "Le modèle a détecté des signes possibles de manipulation dans cette vidéo. Vérifiez-la par d'autres moyens avant de la considérer comme authentique.",
        vi_rec_fake_medium: "Le modèle a détecté des signes possibles de manipulation. Un examen manuel approfondi est recommandé.",
        vi_rec_fake_low: "Le modèle a détecté des signes possibles de manipulation, avec une confiance limitée. Un examen par un expert est recommandé.",
        vi_rec_real_high: "Le modèle n'a pas détecté de signe de manipulation.",
        vi_rec_real_medium: "Le modèle n'a pas détecté de signe net de manipulation, avec une confiance modérée.",
        vi_rec_real_low: "Le modèle penche vers l'authenticité mais avec une confiance limitée. Une analyse complémentaire peut être utile.",

        // Misc dynamic
        no_thumbnail: "Pas de miniature",
        deepfake_detected: "Signes possibles de manipulation",
        authentic_image: "Aucun signe de manipulation détecté dans l'image",
        authentic_video: "Aucun signe de manipulation détecté dans la vidéo"
    },

    es: {
        // Navigation
        nav_features: "Características",
        nav_about: "Acerca de",
        nav_contact: "Contacto",
        nav_try_now: "Probar →",
        nav_back_home: "← Volver al inicio",

        // Hero Section
        hero_title_1: "Detecta",
        hero_title_2: "Deepfakes",
        hero_title_3: "con IA",
        hero_subtitle: "Modelo ConvNeXt-Base avanzado. Analiza imágenes y videos: el mapa de atención Grad-CAM muestra las zonas que más pesaron en la decisión del modelo.",
        hero_stat_training: "Imágenes de entrenamiento",
        hero_btn_try: "Probar DeepGuard",
        hero_btn_learn: "Saber más",
        hero_badge_authentic: "SIN INDICIOS DETECTADOS",
        hero_badge_manipulated: "POSIBLES INDICIOS",
        hero_bar_authenticity: "Autenticidad",
        hero_bar_manipulation: "Manipulación",
        hero_demo_notice: "Ejemplo de visualización (valores ficticios)",
        usage_intended: "Uso previsto: DeepGuard es una herramienta de verificación gratuita y sin ánimo de lucro, destinada al público en general. Ayuda a detectar posibles indicios de manipulación de un rostro en una imagen o un video.",
        usage_forbidden: "Usos no autorizados: investigación (policial, judicial o privada), prueba ante un tribunal o una administración, cualquier uso comercial o remunerado.",
        usage_high_risk: "DeepGuard no debe convertirse en un sistema de IA de alto riesgo. En particular, queda excluido su uso para evaluar la fiabilidad de las pruebas durante la investigación o el enjuiciamiento de delitos, por cuenta o en nombre de una autoridad garante del cumplimiento del Derecho.",

        // Features Section
        features_title: "Tecnología de Vanguardia",
        feature_convnext_title: "ConvNeXt-Base",
        feature_convnext_desc: "Modelo de última generación con 89M de parámetros entrenado en FaceForensics++ y Celeb-DF",
        feature_gradcam_title: "Mapas de calor Grad-CAM",
        feature_gradcam_desc: "El mapa de atención muestra las zonas que más pesaron en la decisión del modelo",
        feature_video_title: "Línea de tiempo de video",
        feature_video_desc: "Análisis cuadro por cuadro con visualización interactiva de línea de tiempo",
        feature_region_title: "Detección de regiones",
        feature_region_desc: "Resaltado de las regiones que más pesaron en la decisión del modelo",
        feature_confidence_title: "Puntuación de confianza",
        feature_confidence_desc: "Distribuciones de probabilidad detalladas con niveles de confianza interpretables",

        // About Section
        about_title: "Acerca de DeepGuard",
        about_p1: "DeepGuard es un sistema de detección de deepfakes de vanguardia construido con técnicas modernas de IA. Utiliza una arquitectura ConvNeXt-Base entrenada en 28 772 recortes de rostros repartidos entre entrenamiento, validación y prueba de FaceForensics++ y Celeb-DF.",
        about_p2: "Con Grad-CAM, el mapa de atención muestra las zonas que más pesaron en la decisión del modelo. Para videos, la línea de tiempo cuadro por cuadro muestra los cuadros que el modelo ha señalado.",
        about_role: "Aspirante a Ingeniera ML",
        about_education: "Máster en Informática y Ciencia de Datos",

        // Contact Section
        contact_title: "Contáctame",
        contact_subtitle: "¿Tienes comentarios, encontraste un error o quieres sugerir una función? ¡Me encantaría saber de ti!",
        contact_report_link: "Señalar un error de detección",
        contact_report_subject: "DeepGuard – error de detección",
        contact_report_note: "Describe el problema sin adjuntar ninguna foto ni video personal.",
        privacy_title: "Privacidad",
        privacy_media: "Las imágenes enviadas se analizan y después no se conservan: las más pesadas pasan por un archivo temporal, que se elimina tras el análisis. Los videos se escriben en una carpeta temporal, que se elimina tras el análisis. Si proporcionas una URL, el servidor descarga el medio para analizarlo.",
        privacy_logs: "Los registros técnicos de la aplicación solo anotan el tipo de medio, su tamaño y el resultado de la operación, sin nombre de archivo ni URL. Este cambio se aplica a los nuevos registros; no se conoce el plazo de conservación de los registros anteriores en el proveedor de alojamiento.",
        privacy_hosting: "El análisis está alojado por Hugging Face, en servidores situados en Estados Unidos; el sitio está alojado por Netlify; las fuentes se cargan desde Google Fonts. Estos proveedores pueden mantener sus propios registros técnicos (incluida la dirección IP), según sus condiciones.",
        privacy_cookies: "Sin cookies ni medición de audiencia: solo se guarda en tu navegador el idioma elegido. Los contadores globales de uso, sin datos personales, son visibles públicamente.",
        privacy_contact_label: "Contacto:",

        // Footer
        footer_copyright: "© 2025 DeepGuard. Creado por Rania AMIL.",
        footer_license: "Código bajo licencia MIT. El modelo entrenado se ofrece únicamente para un uso sin ánimo de lucro; los derechos de reutilización de los pesos no están establecidos.",
        footer_privacy: "Privacidad",

        // App Page
        app_title: "Detección de Deepfakes con IA",
        app_subtitle: "Sube una imagen o video para buscar posibles indicios de manipulación deepfake, con un mapa de atención",
        tab_image: "Análisis de Imagen",
        tab_video: "Análisis de Video",

        // Upload Section
        upload_image_title: "Arrastra una imagen aquí o haz clic para explorar",
        upload_image_formats: "Formatos: JPG, PNG, WebP, BMP • Máx 10MB",
        upload_video_title: "Arrastra un video aquí o haz clic para explorar",
        upload_video_formats: "Formatos: MP4, AVI, MOV, WebM, MKV • Máx 50MB",
        upload_btn_image: "Elegir imagen",
        upload_btn_video: "Elegir video",
        upload_or: "O",
        upload_url_image: "Pega la URL de la imagen aquí...",
        upload_url_video: "Pega la URL directa del video (.mp4, .webm)...",
        upload_load_url: "Cargar URL",

        // Results
        result_uploaded_image: "Imagen subida",
        result_uploaded_video: "Video subido",
        result_analysis: "Resultado del análisis",
        result_reset: "Reiniciar",
        result_analyze_image: "ANALIZAR IMAGEN",
        result_analyze_video: "ANALIZAR VIDEO",
        result_placeholder: "Haz clic en \"Analizar\" para iniciar la detección",
        result_preview_after_analysis: "Vista previa disponible tras el análisis",
        result_image_from_url: "Imagen desde URL",
        result_real: "El modelo no ha detectado indicios de manipulación",
        result_fake: "El modelo ha detectado posibles indicios de manipulación",
        result_warning: "El modelo puede equivocarse. Este resultado no basta para establecer la autenticidad del medio.",
        result_image_limit: "Fiabilidad no evaluada en fotos independientes de los datos de entrenamiento.",
        result_no_face: "No se detectó ningún rostro: DeepGuard no emite un veredicto.",
        result_faces_multiple: "Rostro analizado: el más grande de {n} rostros detectados. Los demás no se analizaron.",
        result_face_box_label: "Rostro analizado",

        // Explainability
        explain_confidence: "Nivel de Confianza",
        explain_probability: "Distribución de Probabilidades",
        explain_heatmap: "Mapa de Calor (Grad-CAM)",
        explain_heatmap_face: "Este mapa de calor se refiere solo al rostro analizado.",
        explain_regions: "Regiones destacadas",
        explain_findings: "Hallazgos Clave",
        explain_recommendation: "Recomendación",
        explain_low_attention: "Baja atención",
        explain_high_attention: "Alta atención",
        explain_prob_real: "Sin indicios",
        explain_prob_fake: "Posibles indicios",
        explain_position: "Posición",
        explain_intensity: "Intensidad",

        // Video Timeline
        timeline_title: "Análisis Cuadro por Cuadro",
        timeline_real: "Sin indicios",
        timeline_fake: "Posibles indicios",
        timeline_no_face: "Sin rostro",
        timeline_frames: "Cuadros analizados",
        timeline_faces: "Rostros detectados",
        timeline_fake_pct: "Cuadros con posibles indicios",
        timeline_time: "Tiempo de procesamiento",
        suspicious_title: "Cuadros Más Sospechosos",

        // How It Works
        how_title: "Cómo funciona DeepGuard",
        how_convnext_title: "Modelo ConvNeXt-Base",
        how_convnext_desc: "Red neuronal profunda de 89M parámetros entrenada en 28 772 recortes de rostros repartidos entre entrenamiento, validación y prueba de FaceForensics++ y Celeb-DF.",
        how_gradcam_title: "Visualización Grad-CAM",
        how_gradcam_desc: "El mapa de atención muestra las zonas que más pesaron en la decisión del modelo.",
        how_multi_title: "Detección Multi-Método",
        how_multi_desc: "Entrenado para detectar Deepfakes, Face2Face, FaceSwap, NeuralTextures y métodos de manipulación Celeb-DF.",
        how_confidence_title: "Puntuación de Confianza",
        how_confidence_desc: "Obtén la distribución de probabilidades y el nivel de confianza del modelo para cada predicción. Este nivel no garantiza que el resultado sea correcto.",
        how_video_title: "Proceso de Análisis de Video",
        how_frame_title: "Extracción de Cuadros",
        how_frame_desc: "Se muestrean hasta 30 cuadros del video para asegurar una cobertura completa manteniendo la velocidad.",
        how_face_title: "Detección de Rostros",
        how_face_desc: "MTCNN detecta y extrae rostros de cada cuadro para análisis individual.",
        how_timeline_title: "Análisis de Línea de Tiempo",
        how_timeline_desc: "Ve las predicciones cuadro por cuadro visualizadas en una línea de tiempo interactiva.",
        how_suspicious_title: "Detección de Cuadros Sospechosos",
        how_suspicious_desc: "Los cuadros más sospechosos se resaltan para una inspección más detallada.",

        // Limitations
        limitations_title: "Limitaciones",
        limitation_1: "Funciona mejor en rostros frontales",
        limitation_2: "Puede ser menos preciso en imágenes muy comprimidas",
        limitation_3: "Optimizado para detección de manipulación facial",
        limitation_4: "Las nuevas técnicas de manipulación pueden no ser detectadas",

        // Loading
        loading_analyzing: "Analizando...",
        loading_wait: "Esto puede tomar unos momentos",
        loading_image: "Generando mapa de calor Grad-CAM y predicciones",
        loading_video: "Extrayendo cuadros y detectando rostros",
        loading_url: "Cargando desde URL...",
        loading_step_upload: "Subiendo archivo...",
        loading_step_extracting: "Extrayendo cuadros...",
        loading_step_faces: "Detectando rostros...",
        loading_step_analyzing: "Analizando cuadros...",
        loading_step_processing: "Procesando imagen...",
        loading_step_gradcam: "Generando Grad-CAM...",
        loading_step_generating: "Generando resultados...",
        loading_step_done: "¡Listo!",
        loading_dont_leave: "Por favor no cierre esta página",
        loading_almost_there: "Casi listo, espere un momento...",
        loading_final_steps: "Pasos finales, un momento...",

        // Video Info
        video_info: "Información del Video",
        video_duration: "Duración",
        video_fps: "FPS",
        video_resolution: "Resolución",

        // Error messages
        error_no_image: "Ninguna imagen seleccionada.",
        error_no_video: "Ningún video seleccionado.",
        error_invalid_url: "Formato de URL inválido.",
        error_load_image: "Error al cargar la imagen desde la URL.",
        error_load_video: "Error al cargar el video desde la URL.",
        error_analysis_image: "Error de análisis de imagen.",
        error_analysis_video: "Error de análisis de video.",

        // Recommendations - Real
        rec_real_high: "El modelo no ha detectado indicios de manipulación.",
        rec_real_medium: "El modelo no ha detectado indicios claros de manipulación, con una confianza moderada.",
        rec_real_low: "El modelo se inclina hacia la autenticidad pero con confianza limitada. Se recomienda revisión manual.",
        
        // Recommendations - Fake
        rec_fake_high: "El modelo ha detectado posibles indicios de manipulación. Verifique este medio por otras vías antes de considerarlo auténtico.",
        rec_fake_medium: "El modelo ha detectado posibles indicios de manipulación. Se aconseja una verificación adicional.",
        rec_fake_low: "El modelo ha detectado posibles indicios de manipulación, con confianza limitada. Puede ser necesario un análisis profesional.",

        // Confidence interpretation (dynamic results)
        conf_very_high: "Confianza muy alta.",
        conf_high: "Confianza alta",
        conf_moderate: "Confianza moderada",
        conf_low: "Confianza baja.",
        conf_uncertain: "Muy incierto.",
        conf_desc_very_high: "El modelo tiene mucha confianza en su predicción.",
        conf_desc_high: "El modelo tiene confianza en su predicción.",
        conf_desc_moderate: "El modelo se inclina hacia esta predicción pero con cierta incertidumbre.",
        conf_desc_low: "El modelo es incierto; el resultado debe interpretarse con precaución.",
        conf_desc_uncertain: "El modelo no puede hacer una determinación fiable.",

        // Explanation key points
        kp_attention_map: "Zonas observadas por el modelo: ver el mapa de atención.",
        kp_attention_wide: "El mapa de atención cubre una zona amplia de la imagen.",
        kp_regions_count: "Regiones destacadas por el mapa de atención:",

        // Video interpretation key points
        vi_fake_entire: "El modelo ha detectado posibles indicios de manipulación a lo largo de todo el video.",
        vi_fake_majority: "El modelo ha detectado posibles indicios de manipulación en la mayoría de los cuadros analizados.",
        vi_fake_partial: "El modelo ha detectado posibles indicios de manipulación en ciertas porciones del video.",
        vi_fake_segments: "Segmentos sospechosos identificados:",
        vi_real_clean: "El modelo no ha detectado indicios de manipulación.",
        vi_real_ambiguous: "El modelo no ha detectado indicios claros de manipulación, aunque algunos cuadros han sido señalados.",

        // Video confidence levels
        vi_conf_very_high: "Confianza muy alta",
        vi_conf_high: "Confianza alta",
        vi_conf_moderate: "Confianza moderada",
        vi_conf_low: "Confianza baja",

        // Video recommendations
        vi_rec_fake_high: "El modelo ha detectado posibles indicios de manipulación en este video. Verifíquelo por otras vías antes de considerarlo auténtico.",
        vi_rec_fake_medium: "El modelo ha detectado posibles indicios de manipulación. Se recomienda una revisión manual exhaustiva.",
        vi_rec_fake_low: "El modelo ha detectado posibles indicios de manipulación, con confianza limitada. Se recomienda una revisión por un experto.",
        vi_rec_real_high: "El modelo no ha detectado indicios de manipulación.",
        vi_rec_real_medium: "El modelo no ha detectado indicios claros de manipulación, con una confianza moderada.",
        vi_rec_real_low: "El modelo se inclina hacia la autenticidad pero con confianza limitada. Un análisis adicional puede ser útil.",

        // Misc dynamic
        no_thumbnail: "Sin miniatura",
        deepfake_detected: "Posibles indicios de manipulación",
        authentic_image: "Sin indicios de manipulación detectados en la imagen",
        authentic_video: "Sin indicios de manipulación detectados en el video"
    }
};

/**
 * i18n Manager Class
 */
class I18nManager {
    constructor() {
        this.currentLang = this.getStoredLanguage() || 'en';
        this.translations = translations;
    }

    getStoredLanguage() {
        try {
            return localStorage.getItem('deepguard_lang');
        } catch {
            return null;
        }
    }

    setLanguage(lang) {
        if (!this.translations[lang]) {
            console.warn(`Language ${lang} not supported`);
            return;
        }
        this.currentLang = lang;
        try {
            localStorage.setItem('deepguard_lang', lang);
        } catch {}
        this.updatePage();
        this.updateLanguageButtons();
    }

    t(key) {
        return this.translations[this.currentLang]?.[key] || 
               this.translations['en']?.[key] || 
               key;
    }

    updatePage() {
        // Update all elements with data-i18n attribute
        document.querySelectorAll('[data-i18n]').forEach(el => {
            const key = el.getAttribute('data-i18n');
            const translation = this.t(key);
            if (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA') {
                if (el.placeholder) el.placeholder = translation;
            } else if (el.tagName === 'OPTION') {
                el.textContent = translation;
            } else {
                el.textContent = translation;
            }
        });
        
        // Update all elements with data-i18n-placeholder attribute
        document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
            const key = el.getAttribute('data-i18n-placeholder');
            el.placeholder = this.t(key);
        });
        
        // Pre-filled subject of mailto links
        document.querySelectorAll('[data-i18n-subject]').forEach(el => {
            const address = el.getAttribute('href').split('?')[0];
            const subject = encodeURIComponent(this.t(el.getAttribute('data-i18n-subject')));
            el.setAttribute('href', `${address}?subject=${subject}`);
        });

        this.updatePageTitle();

        // Re-translate any dynamically generated results currently on screen
        this.retranslateDynamicResults();
    }

    updatePageTitle() {
        const path = window.location.pathname;
        if (path.includes('app.html')) {
            document.title = `DeepGuard - ${this.t('app_title')}`;
        }
    }

    updateLanguageButtons() {
        document.querySelectorAll('.lang-btn').forEach(btn => {
            const lang = btn.getAttribute('data-lang');
            btn.classList.toggle('active', lang === this.currentLang);
        });
    }

    /**
     * Re-translate dynamically generated result sections when language changes.
     * Uses stored result data to regenerate translated HTML.
     */
    retranslateDynamicResults() {
        // Re-translate image results if they are currently displayed
        if (window.resultsDisplay && window.resultsDisplay._lastImageResult) {
            const imageResultsSection = document.getElementById('imageResults');
            if (imageResultsSection && imageResultsSection.style.display !== 'none') {
                window.resultsDisplay.displayImageResults(window.resultsDisplay._lastImageResult);
            }
        }

        // Re-translate video results if they are currently displayed
        if (window.resultsDisplay && window.resultsDisplay._lastVideoResult) {
            const videoResultsSection = document.getElementById('videoResults');
            if (videoResultsSection && videoResultsSection.style.display !== 'none') {
                window.resultsDisplay.displayVideoResults(window.resultsDisplay._lastVideoResult);
            }
        }
    }

    init() {
        this.updatePage();
        this.updateLanguageButtons();
    }
}

window.i18n = new I18nManager();
document.addEventListener('DOMContentLoaded', () => window.i18n.init());
