"""
📐 ARCHITECTURE DÉTAILLÉE DE L'OUTIL
Pitié-Salpêtrière - Système de Gestion Hospitalière
"""

ARCHITECTURE = """

╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║          🏥 ARCHITECTURE OUTIL PITIÉ-SALPÊTRIÈRE                        ║
║                    Version 1.0 - Février 2026                            ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────────────┐
│                         COUCHE DONNÉES                                   │
│                     (data_logiciel/*.csv)                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  📊 SOURCES BRUTES                    ⚙️ TRANSFORMATIONS               │
│  ├─ flow_urgences.csv                 ├─ Nettoyage encodages           │
│  │  (14,687 lignes)                   ├─ Filtrage IDF                  │
│  │  • Passages urgences                ├─ Remplissage NA               │
│  │  • Hospitalisations                 ├─ Métriques dérivées           │
│  │  • Actes SOS médecins               └─ Validation données           │
│  │  • 12 pathologies                                                    │
│  │  • 14 classes d'âge                 📤 SORTIE                       │
│  │  • Période 2019-2026                └─ CSV préparés ✅              │
│  │                                                                       │
│  ├─ OSCOUR_input/                                                       │
│  │  sursaud-covid-*.csv                (Vide pour IDF)                 │
│  │  • Données COVID                    ➜ Données synthétiques           │
│  │  • Par département                                                   │
│  │  • Par classe d'âge                                                  │
│  │                                                                       │
│  └─ SAE_input/                                                          │
│     capact*.csv, pm*.csv, pnm*.csv    (Encodage défaillant)            │
│     • Capacités hospitalières          ➜ Données synthétiques           │
│     • Lits disponibles                                                  │
│     • Taux occupation                                                   │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
         │
         │  prepare_data.py
         │  (Processus ETL)
         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      COUCHE TRAITEMENT                                   │
│                    (Scripts Python)                                       │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  def prepare_flow_urgences()          def prepare_oscour_covid()       │
│  ├─ pd.read_csv(flow_urgences.csv)   ├─ pd.read_csv(OSCOUR, sep=';') │
│  ├─ Conversion dates                  ├─ Filtrage départements        │
│  ├─ Remplissage NaN groupby           ├─ Création métrique taux       │
│  ├─ Filtrage région='Île-de-France'  ├─ Sauvegarde CSV               │
│  └─ Sauvegarde CSV                    └─ return df_idf                │
│                                                                          │
│  def create_synthetic_data_for_sae()  def create_summary_dashboard()  │
│  ├─ pd.date_range('2023-2024')       ├─ Agrégation data mensuellement│
│  ├─ Génération lits/occupation        ├─ Calcul des KPIs              │
│  ├─ DataFrame synthétique             ├─ Sauvegarde summary           │
│  └─ Sauvegarde CSV                    └─ return dict KPIs             │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
         │
         │  (Chargement en mémoire)
         │  @st.cache_data
         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                  COUCHE PRÉSENTATION (Streamlit)                         │
│                       (app.py)                                           │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │ 📊 PAGE 1: DASHBOARD                                        │       │
│  │ ├─ Indicateurs Clés (4 métriques)                          │       │
│  │ │  • Taux Urgences                                         │       │
│  │ │  • Taux Hospitalisation                                  │       │
│  │ │  • Actes SOS Médecins                                   │       │
│  │ │  • Ratio Hosp                                            │       │
│  │ ├─ Graphique: Taux Passages (6 mois)                       │       │
│  │ ├─ Pie Chart: Raisons de consultation                      │       │
│  │ └─ Line Chart: Tendances par classe d'âge                  │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │ 📈 PAGE 2: ANALYSE URGENCES                                │       │
│  │ ├─ Filtres:                                                │       │
│  │ │  • Pathologies (multiselect)                             │       │
│  │ │  • Classes d'âge (multiselect)                           │       │
│  │ │  • Plage d'années (slider)                               │       │
│  │ ├─ Statistiques filtrées (3 KPIs)                          │       │
│  │ ├─ Graphique temporel (2 métriques)                        │       │
│  │ └─ Histogrammes distribution                               │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │ 🏢 PAGE 3: CAPACITÉS HOSPITALIÈRES                         │       │
│  │ ├─ Filtres:                                                │       │
│  │ │  • Départements (multiselect)                            │       │
│  │ ├─ Graphique: Lits disponibles                             │       │
│  │ ├─ Graphique: Taux occupation                              │       │
│  │ └─ Tableau: Données actuelles                              │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │ 📋 PAGE 4: DONNÉES DÉTAILLÉES                              │       │
│  │ ├─ Sélecteur dataset                                       │       │
│  │ ├─ Filtres avancés (raison, âge, année)                    │       │
│  │ ├─ Tableau interactif (scroll, pagination)                 │       │
│  │ └─ Bouton téléchargement CSV                               │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │ ⚙️ PAGE 5: PARAMÈTRES                                       │       │
│  │ ├─ État des données                                        │       │
│  │ ├─ Statistiques globales                                   │       │
│  │ ├─ Bouton rafraîchissement cache                           │       │
│  │ └─ À propos de l'outil                                     │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                          │
│  🎨 DESIGN:                                                             │
│  ├─ Thème: Light (bg blanc, texte gris)                       │       │
│  ├─ Couleur primaire: #1f77b4 (Bleu)                          │       │
│  ├─ Couleur secondaire: #764ba2 (Violet)                      │       │
│  ├─ Graphiques: Plotly interactive                            │       │
│  └─ Layout: Wide, responsive                                  │       │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
         │
         │  st.set_page_config()
         │  st.cache_data
         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      COUCHE CLIENT (Web Browser)                         │
├─────────────────────────────────────────────────────────────────────────┤
│  http://localhost:8501                                                   │
│  (Streamlit WebSocket Real-Time Connection)                             │
└─────────────────────────────────────────────────────────────────────────┘


╔═══════════════════════════════════════════════════════════════════════════╗
║                        FLUX DE DONNÉES                                    ║
╚═══════════════════════════════════════════════════════════════════════════╝

ENTRÉE UTILISATEUR (Sidebar/Filtres)
           │
           ▼
  ┌─────────────────┐
  │ Sélections:     │
  │ • Pathologies   │
  │ • Âges          │
  │ • Années        │
  │ • Départements  │
  └────────┬────────┘
           │
           ▼
  ┌─────────────────────────────────────┐
  │ load_data() @cache_data             │
  │ ├─ Chargement CSV préparés          │
  │ ├─ Conversion types                 │
  │ └─ Retour dict{flow, sae, summary}  │
  └────────┬────────────────────────────┘
           │
           ▼
  ┌──────────────────────────────────┐
  │ Filtrage Pandas                  │
  │ df[criteria].groupby().agg()     │
  │ df.sort_values()                 │
  └────────┬─────────────────────────┘
           │
           ▼
  ┌──────────────────────────────────┐
  │ Création Graphiques              │
  │ go.Figure() / px.line()          │
  │ plotly.graph_objects             │
  └────────┬─────────────────────────┘
           │
           ▼
  ┌──────────────────────────────────┐
  │ Rendu HTML/JS Streamlit          │
  │ st.plotly_chart()                │
  │ st.dataframe()                   │
  │ st.metric()                      │
  └────────┬─────────────────────────┘
           │
           ▼
    ┌─────────────────┐
    │ 🌐 NAVIGATEUR   │
    │ Affichage Web   │
    └─────────────────┘


╔═══════════════════════════════════════════════════════════════════════════╗
║                     STRUCTURE DE FICHIERS                                 ║
╚═══════════════════════════════════════════════════════════════════════════╝

Data_health/
│
├── 🚀 SCRIPTS PRINCIPAUX
│   ├── app.py                 (15 KB) - Application Streamlit
│   ├── prepare_data.py        (6 KB)  - Préparation ETL
│   ├── data_analysis.py       (3 KB)  - Analyse exploratoire
│   └── info.py                        - Script d'information
│
├── 📋 CONFIGURATION
│   ├── requirements.txt        - Dépendances (Streamlit, Plotly, Pandas)
│   ├── run.sh                  - Script lancement rapide
│   └── .streamlit/
│       └── config.toml         - Configuration Streamlit
│
├── 📚 DOCUMENTATION
│   ├── README.md               - Guide démarrage rapide
│   ├── DOCUMENTATION.md        - Guide détaillé complet
│   └── ARCHITECTURE.md         - Ce fichier
│
├── 📊 DONNÉES
│   └── data_logiciel/
│       ├── 📥 SOURCES BRUTES
│       │   ├── flow_urgences.csv        (1.8 MB) ← PRINCIPAL
│       │   ├── OSCOUR_input/*.csv       (vide)
│       │   └── SAE_input/*.csv          (encodage)
│       │
│       └── ✅ DONNÉES PRÉPARÉES
│           ├── prepared_flow_urgences_idf.csv     (1.9 MB)
│           ├── prepared_oscour_covid_idf.csv      (0 MB)
│           ├── prepared_sae_capacites.csv         (332 KB)
│           └── dashboard_summary.csv              (167 B)
│
├── 📓 NOTEBOOKS (optionnel)
│   └── notebooks/
│       └── dataviz_executed.ipynb
│
└── 🛠️ UTILITAIRES
    ├── scripts/
    │   ├── merge_csv.py
    │   └── prepare_dataset.py
    └── outputs/
        ├── merged_passages_urgences.csv
        └── merged_passages_urgences_clean.csv


╔═══════════════════════════════════════════════════════════════════════════╗
║                    FLUX D'INSTALLATION                                    ║
╚═══════════════════════════════════════════════════════════════════════════╝

1. Clone/Récupération du projet
   └─ git clone ... ou créé localement

2. Installation dépendances
   └─ pip install -r requirements.txt

3. Préparation des données
   └─ python prepare_data.py
      ├─ Charge data_logiciel/*.csv
      ├─ Nettoie et transforme
      └─ Génère prepared_*.csv

4. Lancement application
   └─ streamlit run app.py
      ├─ Démarre server Streamlit (localhost:8501)
      ├─ Charge et cache les données
      ├─ Affiche interface web
      └─ Écoute les interactions utilisateur


╔═══════════════════════════════════════════════════════════════════════════╗
║                    MÉTRIQUES ET KPI                                       ║
╚═══════════════════════════════════════════════════════════════════════════╝

FLOW URGENCES:
├─ taux_passages_urgences      → par 100k habitants/semaine
├─ taux_hospitalisation        → % des passages hospitalisés
├─ taux_actes_sos_medecins     → nombre interventions
└─ ratio_hosp                  → ratio hospitalisation/passages

CAPACITÉS:
├─ lit_dispos                  → lits disponibles
├─ lit_occupes                 → lits actuellement occupés
├─ sejour_moyen                → durée moyenne du séjour (jours)
└─ taux_occupation             → % occupation (lit_occupes/lit_dispos)

DIMENSIONS:
├─ date_semaine / date         → temporalité
├─ region                      → géographie (Île-de-France)
├─ classe_age                  → segmentation démographique
├─ raison                      → pathologie
└─ dep                         → département


╔═══════════════════════════════════════════════════════════════════════════╗
║                    PERFORMANCES ET LIMITATIONS                            ║
╚═══════════════════════════════════════════════════════════════════════════╝

✅ AVANTAGES:
   • Interface simple et intuitive
   • Données préparées et propres
   • Visualisations interactives
   • Export CSV facile
   • Déploiement rapide
   • Aucune dépendance externe (API)

⚠️ LIMITATIONS ACTUELLES:
   • Données OSCOUR vides (données synthétiques)
   • Données SAE générées (fichiers corrompus)
   • Pas de mise à jour temps réel
   • Pas d'authentification
   • Données en RAM (limitation mémoire sur large datasets)

🚀 POSSIBILITÉS D'ÉVOLUTION:
   • API temps réel
   • Base de données PostgreSQL
   • Authentification/Autorisations
   • Prédictions ML
   • Alertes automatiques
   • Export PDF/Excel
   • Mode mobile
"""

if __name__ == "__main__":
    print(ARCHITECTURE)
