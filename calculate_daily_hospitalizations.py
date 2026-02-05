#!/usr/bin/env python3
"""
Script pour calculer les hospitalisations par jour par discipline
à partir des données SAE (Statistiques d'Activité et d'Équipement)
"""

import pandas as pd
import os
from datetime import datetime

print("\n" + "="*100)
print("📊 CALCUL DES HOSPITALISATIONS PAR JOUR PAR DISCIPLINE")
print("="*100)

# Charger les données
capacites_path = 'data_logiciel/pitie_capacites.csv'
if not os.path.exists(capacites_path):
    print(f"❌ Fichier non trouvé: {capacites_path}")
    exit(1)

capacites = pd.read_csv(capacites_path)

# Effectuer les calculs
print("\n🔧 Calculs en cours...")

# 1. Hospitalisations par jour
capacites['Hospitalisations_par_jour'] = capacites['Hospitalisations_Completes'] / 365

# 2. Durée moyenne de séjour
capacites['Duree_moyenne_sejour_jours'] = (
    capacites['Jours_Hospitalisation'] / capacites['Hospitalisations_Completes']
).round(1)

# 3. Lits occupés en moyenne par jour
capacites['Lits_occupes_par_jour'] = (capacites['Jours_Hospitalisation'] / 365).round(1)

# 4. Taux d'occupation calculé (pour vérification)
capacites['Taux_occupation_calcule_%'] = (
    (capacites['Lits_occupes_par_jour'] / capacites['Lits']) * 100
).round(1)

# Arrondir les nouvelles colonnes
capacites['Hospitalisations_par_jour'] = capacites['Hospitalisations_par_jour'].round(1)

# Sauvegarder
output_path = 'data_logiciel/pitie_hospitalisations_par_jour.csv'
capacites.to_csv(output_path, index=False, encoding='utf-8')

print(f"✅ Fichier sauvegardé: {output_path}")

# Afficher un aperçu
print("\n" + "="*100)
print("📈 RÉSUMÉ DES HOSPITALISATIONS PAR JOUR")
print("="*100)

display_cols = [
    'Discipline', 
    'Lits',
    'Hospitalisations_par_jour',
    'Duree_moyenne_sejour_jours',
    'Lits_occupes_par_jour',
    'Taux_occupation_calcule_%'
]

summary = capacites[display_cols].copy()
summary.columns = [
    'Discipline',
    'Lits Disponibles',
    'Hosp./jour',
    'Durée moy. (j)',
    'Lits occupés/j',
    'Taux Occup. %'
]

# Formater pour affichage
print("\n" + summary.to_string(index=False))

print("\n" + "="*100)
print("📊 INTERPRÉTATION")
print("="*100)

print("""
**Colonne "Hosp./jour"**: 
  Nombre moyen de nouvelles hospitalisations par jour dans la discipline.
  Calculé: Total annuel / 365 jours

**Colonne "Durée moy. (j)"**: 
  Nombre moyen de jours qu'un patient reste hospitalisé.
  Plus court = séjours aigus (médecine générale, chirurgie)
  Plus long = suivi chronique (psychiatrie, réadaptation)

**Colonne "Lits occupés/j"**: 
  Nombre moyen de lits occupés chaque jour.
  Calculé: Jours_Hospitalisation_Totaux / 365
  
**Colonne "Taux Occup. %"**: 
  Pourcentage d'occupation moyenne.
  > 85% = Forte utilisation
  > 100% = Dépassement (patients en couloirs)

""")

# Statistiques globales
print("\n" + "="*100)
print("🏥 STATISTIQUES GLOBALES PITIÉ-SALPÊTRIÈRE")
print("="*100)

total_hosp_jour = capacites['Hospitalisations_par_jour'].sum()
total_lits_occup = capacites['Lits_occupes_par_jour'].sum()
total_lits = capacites['Lits'].sum()
taux_global = (total_lits_occup / total_lits * 100)

print(f"\n✓ Hospitalisations moyennes/jour: {total_hosp_jour:.1f}")
print(f"✓ Lits occupés en moyenne/jour: {total_lits_occup:.1f}/{total_lits:.0f}")
print(f"✓ Taux d'occupation global: {taux_global:.1f}%")

if taux_global > 100:
    print(f"\n⚠️  ALERTE: Taux d'occupation > 100% (patients en couloirs ou lits supplémentaires)")
elif taux_global > 85:
    print(f"\n⚠️  ATTENTION: Forte utilisation (> 85%)")
else:
    print(f"\n✅ Utilisation normale (< 85%)")

print("\n" + "="*100 + "\n")
