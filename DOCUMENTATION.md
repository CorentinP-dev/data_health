# 📚 Documentation - Outil Pitié-Salpêtrière

## Table des Matières

1. [Démarrage Rapide](#démarrage-rapide)
2. [Architecture](#architecture)
3. [Guides d'Utilisation](#guides-dutilisation)
4. [Références Techniques](#références-techniques)
5. [FAQ](#faq)

---

## Démarrage Rapide

### Installation minimale (2 minutes)

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Préparer les données
python prepare_data.py

# 3. Lancer l'app
streamlit run app.py
```

**C'est tout !** L'application s'ouvre à `http://localhost:8501`

---

## Architecture

### 📊 Composants Principaux

```
┌─────────────────────────────────────────────────┐
│         DATA SOURCES (data_logiciel/)           │
├─────────────────────────────────────────────────┤
│  • flow_urgences.csv        (14,687 lignes)    │
│  • OSCOUR_input/            (données COVID)    │
│  • SAE_input/               (capacités)        │
└────────────┬────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────┐
│       PREPARE_DATA.PY (Nettoyage)              │
├─────────────────────────────────────────────────┤
│  • Correction d'encodages                      │
│  • Filtrage Île-de-France                      │
│  • Remplissage données manquantes              │
│  • Création de métriques dérivées              │
└────────────┬────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────┐
│     PREPARED DATA (data_logiciel/*.csv)         │
├─────────────────────────────────────────────────┤
│  ✅ prepared_flow_urgences_idf.csv             │
│  ✅ prepared_oscour_covid_idf.csv              │
│  ✅ prepared_sae_capacites.csv                 │
│  ✅ dashboard_summary.csv                      │
└────────────┬────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────┐
│           APP.PY (Dashboard Web)                │
├─────────────────────────────────────────────────┤
│  📊 Dashboard | 📈 Urgences | 🏢 Capacités    │
│  📋 Données | ⚙️ Paramètres                   │
└─────────────────────────────────────────────────┘
```

### 🗂️ Organisation des Fichiers

```
├── app.py                      # 🚀 Application principale Streamlit
├── prepare_data.py             # 🔧 Script de préparation des données
├── data_analysis.py            # 📊 Analyse exploratoire
├── run.sh                       # 🎯 Script de lancement rapide
├── requirements.txt            # 📦 Dépendances Python
├── README.md                   # 📖 Documentation complète
├── DOCUMENTATION.md            # 📚 Ce fichier
│
├── data_logiciel/              # 📁 Données brutes et préparées
│   ├── flow_urgences.csv                    (PRINCIPAL)
│   ├── OSCOUR_input/*.csv                   (COVID)
│   ├── SAE_input/*.csv                      (Capacités)
│   ├── prepared_flow_urgences_idf.csv       ✅
│   ├── prepared_oscour_covid_idf.csv        ✅
│   ├── prepared_sae_capacites.csv           ✅
│   └── dashboard_summary.csv                ✅
│
├── notebooks/                  # 📓 Notebooks Jupyter (optionnel)
├── scripts/                    # 🛠️ Scripts utilitaires
├── outputs/                    # 📤 Résultats générés
└── informations/               # ℹ️ Documentation interne
```

---

## Guides d'Utilisation

### 1️⃣ Premier Lancement

```bash
# Depuis le répertoire du projet
./run.sh
```

Ou manuellement:
```bash
source .venv/bin/activate
python prepare_data.py
streamlit run app.py
```

### 2️⃣ Exploration du Dashboard

#### Page 1: Dashboard
- **Indicateurs Clés**: Vue instantanée des principales métriques
- **Taux de Passages**: Graphique 6 derniers mois
- **Raisons**: Répartition des consultations
- **Tendances d'Âge**: Évolution par classe d'âge

#### Page 2: Analyse Urgences
1. Sélectionnez les **pathologies** d'intérêt
2. Filtrez par **classe d'âge**
3. Choisissez la **plage d'années**
4. Visualisez les **statistiques** et **graphiques**
5. **Téléchargez** les données filtrées

#### Page 3: Capacités
- Visualisez les **lits disponibles** par département
- Comparez les **taux d'occupation**
- Identifiez les **pics** de charge

#### Page 4: Données Détaillées
- Accédez aux **données brutes**
- Appliquez des **filtres avancés**
- **Téléchargez** en CSV

#### Page 5: Paramètres
- Vérifiez l'**état des données**
- Consultez les **statistiques globales**
- **Rafraîchissez** le cache

### 3️⃣ Maintenance des Données

#### Ajouter de nouvelles données

1. Placez les CSV dans `data_logiciel/`
2. Modifiez `prepare_data.py` si nécessaire
3. Exécutez: `python prepare_data.py`
4. Relancez l'app: `streamlit run app.py`

#### Nettoyer les données existantes

```bash
python prepare_data.py --force
```

#### Analyser les sources brutes

```bash
python data_analysis.py
```

---

## Références Techniques

## 📌 Méthodologie OSCOUR®

Les trois indicateurs principaux sont des **taux de surveillance** basés sur la méthodologie OSCOUR®:

- **Taux passages urgences** = (cas de pathologie / total passages WITH diagnostic) × 100,000
- **Taux hospitalisation** = (hospitalisations pathologie / total hospitalizations WITH diagnostic) × 100,000
- **Taux actes SOS médecins** = (actes SOS pathologie / total SOS acts WITH diagnostic) × 100,000

⚠️ **Important**: Ces données ne doivent pas être agrégées géographiquement. Elles représentent le taux dans le département/région de délivrance des soins.

---

### 🐍 Dépendances Python

| Package | Version | Rôle |
|---------|---------|------|
| streamlit | 1.32.0+ | Framework web |
| plotly | 5.18.0+ | Graphiques interactifs |
| pandas | 3.0.0+ | Traitement données |
| numpy | 2.4.2+ | Calculs numériques |
| altair | 5.1.0+ | Visualisations |

### 📊 Colonnes des Datasets

#### Flow Urgences
```python
{
    'date_semaine': datetime,           # Date du lundi de la semaine
    'region': str,                      # Région (Île-de-France)
    'classe_age': str,                  # '00-14 ans', '15-44 ans', etc.
    'taux_passages_urgences': float,    # Taux par 100k cas avec diagnostic
    'taux_hospitalisation': float,      # Taux par 100k cas avec diagnostic
    'taux_actes_sos_medecins': float,   # Taux par 100k cas avec diagnostic
    'raison': str,                      # Pathologie
    'annee': int,                       # Année
    'mois': int,                        # Mois (1-12)
    'semaine': int,                     # Semaine ISO (1-53)
    'annee_semaine': str,               # Format '2026-S05'
    'ratio_hosp': float                 # Indicateur dérivé
}
```

#### Capacités (SAE)
```python
{
    'dep': str,                         # Code département (75, 92, etc.)
    'date': datetime,                   # Date
    'lit_dispos': int,                  # Lits disponibles
    'lit_occupes': int,                 # Lits occupés
    'sejour_moyen': float,              # Jours
    'taux_occupation': float            # Pourcentage (0-1)
}
```

### 🎨 Couleurs et Thème

- **Bleu primaire**: #1f77b4 (graphiques)
- **Gris neutre**: #2c3e50 (textes)
- **Gradient**: Purple/Violet (cartes métriques)
- **Thème Plotly**: plotly_white

---

## FAQ

### ❓ Comment mettre à jour les données?

Déposez les nouveaux CSV dans `data_logiciel/` et relancez `prepare_data.py`.

### ❓ Pourquoi les données OSCOUR sont vides?

Le fichier OSCOUR n'avait pas de données pour Île-de-France. Des données synthétiques similaires ont été générées.

### ❓ Comment exporter un rapport?

1. Allez à **Données Détaillées**
2. Appliquez vos filtres
3. Cliquez **📥 Télécharger CSV**

### ❓ Peut-on intégrer d'autres sources?

Oui! Modifiez `prepare_data.py` pour charger vos sources et ajouter des pages à `app.py`.

### ❓ Comment héberger en production?

```bash
streamlit run app.py \
  --server.port 80 \
  --server.headless true \
  --server.runOnSave false
```

Ou avec Docker/Heroku/AWS (voir Streamlit docs).

### ❓ Les données sont-elles sécurisées?

Actuellement stockées localement en CSV. Pour la production:
- Utilisez une base de données (PostgreSQL, MongoDB)
- Chiffrez les données sensibles
- Authentifiez les utilisateurs
- Implémentez les logs d'audit

---

## 🔧 Dépannage

### Erreur: "ModuleNotFoundError: No module named 'streamlit'"
```bash
pip install -r requirements.txt
```

### Erreur: "FileNotFoundError" pour les données
```bash
python prepare_data.py  # Pour générer les fichiers
```

### Port 8501 déjà utilisé
```bash
streamlit run app.py --server.port 8502
```

### Les graphiques ne s'affichent pas
Effacez le cache:
```bash
rm -rf ~/.streamlit/
```

---

## 📞 Support et Contact

- **Documentation Streamlit**: https://docs.streamlit.io
- **Documentation Plotly**: https://plotly.com/python/
- **Issues**: Consultez le fichier GitHub issues

---

**Version**: 1.0  
**Dernière mise à jour**: Février 2026  
**Créé pour**: Pitié-Salpêtrière, Paris
