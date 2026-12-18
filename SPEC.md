Cahier des Charges Technique (SPEC.md v2.1) — Système d'Irrigation Intelligente & Jumeau Numérique Sahélien (AgriTwin-Irrigation)


1. Contexte, Enjeux Climatiques et Objectifs

• Problème métier : En zone sahélienne (ex. Sindia, les Niayes, vallée du fleuve Sénégal), le climat alterne 8 à 9 mois de saison sèche (forte évapotranspiration, vent chaud/Harmattan, zéro pluie) et 3 à 4 mois d'hivernage. L'arrosage programmé à heures fixes entraîne une perte massive d'eau par évaporation diurne, un gaspillage avant les pluies d'hivernage et une mauvaise adaptation aux variations thermiques.
• Solution proposée : Développer un moteur logiciel complet, standardisé et conteneurisé (jumeau numérique de parcelle) qui pilote l'irrigation en croisant les mesures de capteurs IoT, les prévisions météo horaires (évapotranspiration ET₀, vent, pluie) et un modèle d'IA compressé (ONNX), accompagné d'une interface web interactive (React / TypeScript). Le logiciel est conçu pour être immédiatement intégrable par une entreprise AgriTech (via API sécurisée ou déploiement Docker) ou exploité avec du matériel terrain (ESP32).
• Objectifs mesurables (MVP) :
	1. Réduire la consommation d'eau simulée de 25 % à 35 % par rapport à un arrosage fixe sur un cycle de 30 jours (en saison sèche comme en hivernage) sans stress hydrique critique.
	2. Garantir une latence d'inférence et de décision < 100 ms grâce à la compression du modèle IA au format ONNX.
	3. Livrer un dépôt GitHub 100 % paramétrable (.env, sans configuration codée en dur), sécurisé par clé API (X-API-Key), conteneurisé (Docker Compose) et validé par 10 tests automatisés Backend & Frontend (Pytest + Vitest + GitHub Actions).

2. Périmètre Fonctionnel (Inclus / Exclu)


Inclus dans la v1 (MVP Entreprise & Portfolio)

• Gestion spatiale & QGIS (PostGIS) : Import/export de parcelles agricoles au format standard GeoJSON (dessinées par exemple sous QGIS et importées via l'API ou l'UI), stockées dans PostgreSQL / PostGIS avec calcul automatique de surface (ST_Area).
• Ingestion IoT agnostique (Adaptateurs) : Réception des données capteurs via MQTT (Mosquitto) ou HTTP POST, avec un dossier adapters/ permettant de convertir facilement le format de n'importe quel capteur externe (ESP32, LoRaWAN, Sigfox) vers le schéma standard du moteur.
• Intelligence climatique sahélienne (Saison sèche & Hivernage) :
	• Saison sèche : Calcul du bilan hydrique dynamique (\(ET_c = ET_0 \times K_c\)), prise en compte de l'effet desséchant du vent (Harmattan) et planification aux heures fraîches (aube / crépuscule) pour limiter l'évaporation directe.
	• Hivernage : Blocage préventif automatique si une pluie significative est prévue dans les prochaines heures.
• IA prédictive compressée (LightGBM → ONNX) : Prévision de l'humidité du sol à H+24 avec modèle quantifié/compressé en ONNX (Float16/INT8) pour tourner sur serveur léger ou passerelle locale hors-ligne.
• Interface Utilisateur & Jumeau Numérique (React + TypeScript) :
	• Authentification par clé API (X-API-Key configurable via variable d'environnement ou formulaire de session).
	• Sélecteur multi-parcelles avec chargement dynamique des contours GeoJSON et import/export de parcelle.
	• Panneau « Décision & Explicabilité IA » affichant l'action recommandée (ARROSER, REPORTE_HEURE_FRAICHE, BLOQUE_PLUIE, OPTIMAL), la prévision d'humidité à H+24 et la justification agronomique en langage clair.
	• Compteur comparatif du Jumeau Numérique (litres consommés vs scénario témoin fixe) et gestion propre des états dégradés (hors-ligne, vide, erreurs API).

Exclu de la v1

• Traitement d'images satellites Sentinel-2 (traité dans les projets suivants).
• Apprentissage fédéré multi-exploitations.

3. Architecture Technique & Stack Standardisée

Afficher le code
Télécharger le diagramme au format SVG
• Backend & API : Python 3.11+, FastAPI, Pydantic v2 (validation stricte), SQLAlchemy + GeoAlchemy2.
• Base de données spatiale : PostgreSQL 16 + PostGIS 3.4 (compatible visualisation directe dans QGIS).
• Messaging IoT : Eclipse Mosquitto (MQTT).
• IA & Compression : Scikit-learn, LightGBM (entraînement), conversion et compression via onnxmltools / onnxruntime (inférence légère sans dépendances lourdes).
• Frontend & UX : React 18+, TypeScript (contrats alignés sur Pydantic), Leaflet (carte GeoJSON interactive), Recharts (courbes météo, humidité et économies d'eau), Vitest (tests UI).
• DevOps & Livrabilité Entreprise : Docker & Docker Compose, fichier .env.example, authentification X-API-Key, Pytest et CI GitHub Actions.

4. Spécifications Fonctionnelles Détaillées


Module A : Gestion Spatiale & Compatibilité QGIS (PostGIS)

• F1 (Import/Export GeoJSON) : Endpoints POST /api/v1/parcelles/import-geojson et GET /api/v1/parcelles/{id}/geojson permettant d'importer ou exporter une parcelle compatible QGIS (ex. polygone à Sindia ou dans les Niayes) avec ses attributs (nom, culture, type_sol, debit_pompe_l_min).
• F2 (Contrôle spatial) : Vérification automatique par PostGIS que chaque capteur enregistré se situe bien dans les limites de sa parcelle (ST_Within).

Module B : Moteur de Décision Climatique & IA (H+24)

À chaque nouvelle mesure capteur ou appel API, le moteur exécute cette séquence :
1. Contrôle d'intégrité (Pydantic) : Rejet des valeurs impossibles (humidité < 0% ou > 100%) et passage en mode sécurité si le capteur est muet depuis plus de 30 minutes.
2. Prédiction IA (ONNX Runtime) : Le modèle modele_humidite.onnx prédit l'humidité du sol à H+24 selon l'humidité actuelle, le type de sol et les prévisions Open-Meteo (et0_fao_evapotranspiration, température, vent, humidité de l'air).
3. Arbitrage Climatique (Saison sèche & Hivernage) :
	• Règle 1 — Blocage pluie (Hivernage) : Si pluie_prevue_12h >= 5.0 mm (probabilité >= 60 %) → Action = BLOQUE_PLUIE.
	• Règle 2 — Fenêtre thermique (Saison sèche) : Si le sol approche du seuil critique entre 11h00 et 16h00 avec forte chaleur (> 32°C) ou vent fort (> 20 km/h) et sans urgence vitale → Action = REPORTE_HEURE_FRAICHE (programmation automatique à 18h30 ou 06h00 pour éviter jusqu'à 40 % de perte par évaporation).
	• Règle 3 — Calcul de dose & Hystérésis : Si humidité_actuelle < seuil_critique (ou humidité_prévue_24h < seuil_critique_absolu) en fenêtre favorable → Action = ARROSER avec calcul exact de durée selon la surface ST_Area et le déficit hydrique, plafonné par MAX_DURATION_SEC (sécurité matérielle). Arrêt dès que humidité >= seuil_confort_haut.

Module C : Livrabilité Entreprise & Intégration Tierce

• F3 (Configuration externalisée) : Zéro valeur en dur dans le code ; tout se règle via variables d'environnement (.env pour le backend, VITE_API_URL / session pour le frontend).
• F4 (Authentification API) : Toutes les routes protégées exigent l'en-tête HTTP X-API-Key pour un déploiement multi-clients ou SaaS.
• F5 (Adaptateurs capteurs) : Fourniture d'un module adapters/generic_webhook.py documenté permettant à une entreprise de brancher ses propres capteurs sans modifier le cœur du logiciel.

Module D : Interface Utilisateur & Expérience Frontend (React + TypeScript)

• F6 (Carte & Gestion GeoJSON) : Affichage interactif des parcelles et marqueurs capteurs via Leaflet, avec bouton d'import .geojson (depuis QGIS) et bouton d'export .geojson de la parcelle active.
• F7 (Rafraîchissement temps réel & Statut capteur) : Actualisation automatique des mesures et décisions toutes les 10 secondes (polling configurable) avec badge d'état du capteur (En ligne en vert / Hors-ligne > 30 min en orange).
• F8 (Explicabilité & Jumeau Numérique) : Affichage proéminent de la décision courante, de sa justification agronomique en français clair et du graphique comparatif (Recharts) : Eau consommée AgriTwin vs Arrosage fixe témoin.
• F9 (Gestion des états dégradés) :
	• État vide : écran d'accueil guidant l'utilisateur pour charger sa première parcelle GeoJSON.
	• Erreur 401 (Clé API invalide/manquante) : affichage d'un formulaire de saisie de la clé X-API-Key sans crash.
	• Erreur 422 (Donnée capteur aberrante) : bandeau d'alerte capteur défaillant tout en conservant l'historique valide visible.

5. Arborescence Standard du Dépôt GitHub

Afficher le code
Télécharger le diagramme au format SVG

6. Plan de Tests & Critères d'Acceptation (Pytest & Vitest)

Le projet est validé lorsque 100 % des 10 tests automatisés passent au vert dans la CI GitHub Actions :

ID	Couche	Scénario testé	Conditions d'entrée	Résultat attendu
T01	Backend	Saison sèche (heure fraîche)	Sol sec (22%), 07h00, ET₀ = 5.8 mm, pluie = 0 mm	ARROSER, durée calculée selon surface PostGIS + justification claire.
T02	Backend	Saison sèche (pic de chaleur)	Sol à 26% (proche seuil 28%), 13h00, 36°C, vent 25 km/h	REPORTE_HEURE_FRAICHE (reporté à 18h30 pour éviter l'évaporation).
T03	Backend	Hivernage (pluie imminente)	Sol sec (22%), pluie prévue = 15 mm (probabilité 85%)	BLOQUE_PLUIE, durée = 0s, eau économisée comptabilisée.
T04	Backend	Hystérésis	Humidité = 34% (entre seuil bas 28% et haut 42%)	OPTIMAL (aucun déclenchement inutile).
T05	Backend	Sécurité anti-débordement	Déficit extrême demandant 900s	Durée strictement plafonnée à MAX_DURATION_SEC.
T06	Backend	Contrôle spatial PostGIS	Capteur avec coordonnées GPS hors du polygone GeoJSON	Rejet explicite (HTTP 400 : Capteur hors parcelle).
T07	Backend	Sécurité API & Données	Appel sans X-API-Key ou humidité = -10%	Rejet HTTP 401 (clé invalide) ou HTTP 422 (donnée aberrante).
T08	Frontend	Rendu carte & GeoJSON	Chargement d'une parcelle valide depuis l'API	Le polygone et le marqueur capteur s'affichent sans erreur sur Leaflet.
T09	Frontend	État vide	Base PostGIS sans aucune parcelle enregistrée	Affichage propre du message d'accueil et du bouton « Importer un GeoJSON ».
T10	Frontend	Gestion erreur 401 / 422	Réponse API 401 ou mesure capteur invalide 422	Affichage d'une alerte explicite à l'écran sans crash de l'application React.


