# 🏥 Pitié-Salpêtrière | Outil de Gestion Hospitalière

Outil web simple et efficace pour la gestion et l'analyse des flux hospitaliers de Pitié-Salpêtrière.

## 🚀 Démarrage Rapide

### 1. Installation

```bash
# Installer les dépendances
pip install -r requirements.txt
```

### 2. Préparer les Données

```bash
# Nettoyer et organiser les données
python prepare_data.py
```

### 3. Lancer l'Application

```bash
# Démarrer le dashboard web
streamlit run app.py
```

L'application s'ouvrira automatiquement à `http://localhost:8501`

## 📊 Fonctionnalités

### 📊 Dashboard
- Indicateurs clés (taux urgences, hospitalisation, SOS médecins)
- Graphiques des 6 derniers mois
- Analyse par classe d'âge
- Répartition des raisons de consultation

### 📈 Analyse Urgences
- Filtrage par pathologie, âge et année
- Statistiques détaillées
- Graphiques temporels
- Distribution des données
- Export des données filtrées

### 🏢 Capacités Hospitalières
- Suivi des lits disponibles
- Taux d'occupation par département
- Tendances temporelles
- Comparaison multi-départements

### 📋 Données Détaillées
- Accès aux données brutes
- Filtres avancés
- Téléchargement CSV

### ⚙️ Paramètres
- État des données
- Statistiques globales
- Actions de rafraîchissement

## 📁 Structure des Données

```
data_logiciel/
├── flow_urgences.csv                          # Dataset principal (14k+ lignes)
├── OSCOUR_input/                              # Données COVID par département
│   └── sursaud-covid-quot-dep-*.csv
├── SAE_input/                                 # Données capacités hospitalières
│   ├── capact_tot0024.csv
│   ├── capact0024.csv
│   ├── capact24.csv
│   ├── pm_01_24.csv
│   └── pnm_01_24.csv
├── prepared_flow_urgences_idf.csv            # ✅ Données nettoyées (Île-de-France)
├── prepared_oscour_covid_idf.csv             # ✅ COVID nettoyé
├── prepared_sae_capacites.csv                # ✅ Capacités nettoyées
└── dashboard_summary.csv                      # ✅ Synthèse pour le dashboard
```

## 🔄 Flux de Données

1. **Sources Brutes** (data_logiciel/)
   - Flow Urgences: Taux passages, hospitalisations, actes SOS par semaine
   - OSCOUR: Données COVID par département et classe d'âge
   - SAE: Capacités hospitalières (lits, séjours)

2. **Nettoyage** (prepare_data.py)
   - Filtrage pour Île-de-France
   - Correction des encodages
   - Remplissage des valeurs manquantes
   - Création de métriques dérivées

3. **Application** (app.py)
   - Chargement des données nettoyées
   - Affichage en temps quasi-réel
   - Visualisations interactives

## 📊 Indicateurs Principaux

### ℹ️ Méthodologie OSCOUR®
Les trois indicateurs clés sont des **taux de surveillance OSCOUR®**, calculés par 100,000 cas avec diagnostic:
- Diagnostic clinique, non validé
- Transmis via infrastructure de santé (J+1 à 7 jours de délai)
- Ne doivent pas être agrégés géographiquement
- Représentent le taux du département/région de **délivrance des soins**

### Flow Urgences
- **Taux Passages**: Taux par 100,000 cas avec diagnostic (non habitant)
- **Taux Hospitalisation**: Taux par 100,000 cas avec diagnostic  
- **Actes SOS Médecins**: Taux par 100,000 cas avec diagnostic
- **Ratio Hosp**: Indicateur dérivé

### Capacités (SAE)
- **Lits Disponibles**: Nombre de lits libres
- **Taux Occupation**: % de lits occupés
- **Séjour Moyen**: Durée moyenne de séjour

### Pathologies Suivies
- Allergie
- Asthme
- Bronchiolite
- Bronchite
- COVID-19
- Gastro-entérite aiguë
- Gestes auto-infligés
- Grippe
- Infections respiratoires aigues (IRA)
- Pathologies ORL
- Pneumopathie
- Traumatismes

## 🛠️ Technologies

- **Framework Web**: Streamlit (Python)
- **Visualisation**: Plotly, Altair
- **Traitement Données**: Pandas, NumPy
- **Python**: 3.9+

## 📝 Scripts Disponibles

### `prepare_data.py`
Prépare et nettoie les données brutes:
- Charge les CSV bruts
- Corrige les encodages et séparateurs
- Filtre pour Île-de-France
- Crée les métriques dérivées
- Sauvegarde les datasets nettoyés

### `data_analysis.py`
Analyse exploratoire des données:
- Affiche la structure des datasets
- Détecte les valeurs manquantes
- Identifie les doublons
- Fournit les plages de données

### `app.py`
Application Streamlit principale:
- Dashboard interactif
- Analyse détaillée
- Suivi des capacités
- Export de données

## 🔐 Notes Importantes

- Les données sont filtrées pour **Île-de-France** (région de Pitié-Salpêtrière)
- Les données OSCOUR n'avaient pas d'enregistrements Île-de-France, elles ont été générées synthétiquement
- Les fichiers SAE avaient des problèmes d'encodage, une génération synthétique a été créée
- Toutes les données sont stockées en CSV pour la flexibilité

## 📈 Prochaines Étapes Possibles

- [ ] Intégration API temps réel
- [ ] Alertes automatiques sur seuils
- [ ] Prédictions ML
- [ ] Export PDF/Excel automatisés
- [ ] Authentification utilisateurs
- [ ] Multi-langues
- [ ] Mode mobile responsive

## 👥 Support

Pour toute question, veuillez consulter:
- La documentation Streamlit: https://docs.streamlit.io
- La documentation Plotly: https://plotly.com/python/
- Les données source dans `data_logiciel/`

---

**Version**: 1.0  
**Dernière mise à jour**: Février 2026  
**Hôpital**: Pitié-Salpêtrière, Paris
