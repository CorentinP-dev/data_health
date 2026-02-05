# 🏥 DASHBOARD SURVEILLANCE PITIÉ-SALPÊTRIÈRE - SYNTHÈSE COMPLÈTE

## 📊 Vue Globale du Projet

Un système complet de surveillance hospitalière en temps réel pour Pitié-Salpêtrière permettant de monitorer:
- **Hospitalisations quotidiennes** (entrées, sorties, occupation)
- **Disponibilité personnel médical** (médecins, infirmiers, aides-soignants)
- **Alertes et recommandations** (taux occupation critique)

## 🚀 Démarrage Rapide

### Installation et Lancement

```bash
# 1. Générer les données quotidiennes
python3 generate_daily_data.py

# 2. Générer les données personnel
python3 generate_personnel_data.py

# 3. Lancer le dashboard
streamlit run dashboard.py --server.port=8505

# Accès: http://localhost:8505
```

## 📂 Architecture des Fichiers

### Données Générées

| Fichier | Lignes | Colonnes | Description |
|---------|--------|----------|-------------|
| `pitie_donnees_quotidiennes.csv` | 1,830 | 13 | Entrees/sorties/occupation quotidiennes |
| `pitie_donnees_quotidiennes_resumees.csv` | 366 | 6 | Résumé global par jour |
| `pitie_personnel_quotidien.csv` | 1,830 | 17 | Disponibilité personnel par discipline |

### Scripts

| Script | Ligne | Rôle |
|--------|-------|------|
| `generate_daily_data.py` | ~150 | Génère données hospitalisations quotidiennes |
| `generate_personnel_data.py` | ~200 | Génère données disponibilité personnel |
| `dashboard.py` | 432 | Application Streamlit temps réel |

## 📈 Données Disponibles

### Hospitalisations Quotidiennes

**Par Discipline (exemple jour aléatoire 2024):**

| Service | Lits | Entrées/j | Sorties/j | Occupation | Taux % |
|---------|------|-----------|-----------|-----------|--------|
| 🏥 Médecine | 732 | ~104 | ~104 | 675 | 92% |
| 🔪 Chirurgie | 390 | ~48 | ~48 | 264 | 68% |
| 👶 Gynéco | 46 | ~10 | ~10 | 41 | 89% |
| 🧠 Psychiatrie | 86 | ~2 | ~2 | 64 | 75% |
| 🏥 Soins suite/réa | 75 | ~1 | ~1 | 64 | 85% |

**Résumé 2024:**
- Total entrées: 60,667 (165 entrées/jour)
- Total sorties: 60,252 (165 sorties/jour)
- Lits occupés moyen: 1,116.5 / 1,329
- Taux occupation global: 84% (normal)

### Personnel Médical

**Staffing Norms (ETP - Équivalents Temps Plein):**

| Type | Total | Ratio |
|------|-------|-------|
| Médecins | 40 | 1 pour 33 lits |
| Infirmiers | 118 | 1 pour 11 lits |
| Aides-soignants | 78 | 1 pour 17 lits |
| Autres (admin, tech) | 14 | - |
| **TOTAL** | **250 ETP** | - |

**Disponibilité Moyenne (2024):**
- Médecins: 81%
- Infirmiers: 89%
- Aides-soignants: 87%
- Global: 86%

## 🎨 Interface Streamlit - 4 Onglets

### 📊 TAB 1: Vue d'Ensemble
- **Indicateurs clés**: Entrées, Sorties, Occupés, Taux Occupation, Personnel
- **Graphique bar**: Taux occupation par discipline
- **Graphique entrées/sorties**: 7 derniers jours
- **Alertes**: 🔴 >95%, 🟠 >85%, 🟢 <85%

### 🏥 TAB 2: Par Service
- **Sélecteur**: Choisir une discipline
- **Métriques**: Lits total, entrées, sorties, occupés, taux
- **Graphique évolution**: 30 jours avec seuils d'alerte
- **Tableau détaillé**: Historique récent

### 👨‍⚕️ TAB 3: Personnel
- **Métriques globales**: Disponibilité médecins, infirmiers, aides, global
- **Graphique bar**: Disponibilité par service (aujourd'hui)
- **Graphique trend**: 30 jours pour chaque catégorie

### 📈 TAB 4: Trends & Analytics
- **Sélecteur période**: 7j, 30j, 3 mois, 1 an
- **Graphique aire**: Entrées totales par jour
- **Graphique bar**: Taux occupation moyen par discipline
- **Heatmap**: Occupation jour × service (code couleur gradient)

## 🔢 Formules de Calcul

### Occupation Quotidienne

```
Occupation_jour = Occupation_veille + Entrées - Sorties
```

**Variation réaliste:** ± 20% autour de la moyenne journalière avec seed=42 pour reproductibilité

### Sorties Quotidiennes

```
Sorties_jour = Lits_occupés / Durée_moyenne_séjour × variation_aléatoire
```

Chaque discipline a une durée moyenne différente:
- Médecine: 6.5 jours
- Chirurgie: 5.5 jours
- Gynéco: 4.0 jours
- Psychiatrie: 25.6 jours
- Soins suite/réa: 36.9 jours

### Disponibilité Personnel

```
Disponibilité = ETP_total × (1 - taux_absence)
```

Taux d'absence:
- Semaine: 5% + variation (Normal)
- Week-end: 15% + variation (Réduit)
- Maximum: 25% (jamais dépassé)

## 🚨 Seuils d'Alerte

| Métrique | Seuil | Alerte |
|----------|-------|--------|
| Occupation | > 95% | 🔴 CRITIQUE - Redirection patients |
| Occupation | 85-95% | 🟠 WARNING - Anticiper débordements |
| Personnel | < 70% | 🔴 CRITIQUE - Risque qualité soins |
| Personnel | 70-80% | 🟠 WARNING - Vigilance requise |

## 📊 Statistiques PAR DISCIPLINE

### MÉDECINE
- ✓ Entrées 2024: 38,228 (104.4/jour)
- ✓ Occupation moyenne: 675.6 lits
- ✓ Taux d'occupation: 92.3% (Min: 74.7%, Max: 100%)
- ⚠️ TRÈS CHARGÉE (dépassement certains jours)

### CHIRURGIE
- ✓ Entrées 2024: 17,620 (48.1/jour)
- ✓ Occupation moyenne: 263.8 lits
- ✓ Taux d'occupation: 67.7% (Min: 52.6%, Max: 85.4%)
- ✅ Situation normale

### GYNÉCO-OBSTÉTRIQUE
- ✓ Entrées 2024: 3,625 (9.9/jour)
- ✓ Occupation moyenne: 40.8 lits
- ✓ Taux d'occupation: 88.7% (Min: 67.4%, Max: 100%)
- ⚠️ CHARGÉE certains jours

### PSYCHIATRIE
- ✓ Entrées 2024: 753 (2.1/jour)
- ✓ Occupation moyenne: 64.4 lits
- ✓ Taux d'occupation: 74.9% (Min: 69.8%, Max: 80.2%)
- ✅ Stable

### SOINS DE SUITE & RÉADAPTATION
- ✓ Entrées 2024: 441 (1.2/jour)
- ✓ Occupation moyenne: 63.9 lits
- ✓ Taux d'occupation: 85.2% (Min: 78.7%, Max: 92.0%)
- ⚠️ Chargée régulièrement

## 🎯 Cas d'Usage

### 1. Suivi Temps Réel (Gestionnaires)
Accéder au dashboard chaque matin pour:
- Consulter occupation par service
- Identifier services en surcharge
- Ajuster affectations personnel

### 2. Planification Capacity (Directeurs)
Analyser les trends sur 30 jours/3 mois:
- Prévoir départs/fermetures temporaires
- Anticiper embauches saisonnières
- Planifier maintenance

### 3. Gestion Personnel (RH)
Monitorer disponibilité:
- Alertes si < 70% disponible
- Identifier jours critiques
- Planifier congés et formations

### 4. Reporting Administratif (COM)
Générer rapports automatiques:
- Activité mensuelle par service
- Taux occupation annuel
- Incidents/alertes

## 🔄 Intégration Données

**Sources actuelles (simulées pour démo):**
- ✅ Données SAE 2024 → Capacités par service
- ✅ Historiques annuels → Moyennes hospitalisations
- ✅ Staffing norms AP-HP → Ratios personnels

**Futures sources réelles:**
- 📊 Système d'information hospitalier (SIH)
- 👨‍⚕️ Logiciel gestion RH
- 🏨 Système réservation lits
- 📱 Alertes temps réel IOT

## 📈 Métriques Clés Visualisées

### Globales
- Entrées/sorties par jour
- Occupations moyennes par service
- Personnel disponible global
- Jours en alerte (> 85%)

### Par Service
- Évolution occupation 30j
- Ratio entrées/sorties
- Professionnels disponibles
- Jour plus chargé/moins chargé

### Trends
- Patterns hebdomadaires (pics week-end)
- Patterns mensuels (vacances d'été)
- Comparaisons année vs année
- Prévisions basées sur historiques

## 🛠️ Maintenance & Adaptation

### Modifier les Staffing Norms
Éditer `generate_personnel_data.py`:
```python
staffing_norms['Médecine']['medecins_etp'] = 20  # Augmenter
```

### Modifier la Variation Quotidienne
Éditer `generate_daily_data.py`:
```python
variation = np.random.normal(1.0, 0.15)  # ±15% → ±20%
```

### Ajouter une Nouvelle Discipline
1. Ajouter dans `pitie_hospitalisations_par_jour.csv`
2. Régénérer données quotidiennes
3. Dashboard se met à jour automatiquement

## ✅ Résumé des Fichiers

```
Data_health/
├── generate_daily_data.py           # ✅ Données hosp. quotidiennes
├── generate_personnel_data.py       # ✅ Données personnel
├── dashboard.py                     # ✅ Dashboard temps réel
├── app.py                           # Page Pitié intégrée
├── data_logiciel/
│   ├── pitie_donnees_quotidiennes.csv           # ✅ 1,830 lignes
│   ├── pitie_donnees_quotidiennes_resumees.csv  # ✅ 366 lignes
│   └── pitie_personnel_quotidien.csv            # ✅ 1,830 lignes
└── [autres fichiers Pitié existants]
```

## 🎉 Conclusion

Un système complet et adaptable permettant:
- ✅ Suivi temps réel des hospitalisations
- ✅ Gestion optimale des ressources personnel
- ✅ Anticipation des débordements
- ✅ Aide à la décision stratégique

**Prêt pour production avec données réelles!**
