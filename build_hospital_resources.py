#!/usr/bin/env python3
"""
Script de reconstruction des ressources hospitalières de Pitié-Salpêtrière
depuis les fichiers SAE (Statistiques d'Activité et d'Équipement).

Source: Données SAE 2024 (capact24.csv, capact_tot0024.csv)
Établissement: GHU APHP SUN SITE PITIE SALPETRIERE

Extrait:
- Capacités (lits par discipline)
- Activité (hospitalisations, taux occupation)
- Note: Personnel médical/non-médical non disponible dans SAE pour Pitié
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

# Configuration
SAE_INPUT = 'data_logiciel/SAE_input'
OUTPUT_DIR = 'data_logiciel'
PITIE_NAME = 'GHU APHP SUN SITE PITIE SALPETRIERE'

print("\n" + "="*100)
print("🏥 EXTRACTION RESSOURCES PITIÉ-SALPÊTRIÈRE - 2024")
print("="*100)

# ==============================================================================
# 1. CAPACITÉS PAR DISCIPLINE (capact24.csv - 2024)
# ==============================================================================
print("\n📊 [1/2] Extraction des capacités par discipline...")

capact24 = pd.read_csv(
    os.path.join(SAE_INPUT, 'capact24.csv'),
    sep=';',
    encoding='latin-1'
)

# Filtrer pour Pitié
capacites = capact24[capact24['rs'] == PITIE_NAME].copy()

if len(capacites) == 0:
    print("❌ Erreur: Pitié-Salpêtrière non trouvée dans capact24.csv")
    exit(1)

# Sélectionner colonnes pertinentes
capacites_selected = capacites[[
    'an', 'DISCIPLINE', 'LIT', 'SEJHC', 'JOU', 'PLA', 'SEJHP', 'PAS'
]].rename(columns={
    'an': 'Annee',
    'DISCIPLINE': 'Discipline',
    'LIT': 'Lits',
    'SEJHC': 'Hospitalisations_Completes',
    'JOU': 'Jours_Hospitalisation',
    'PLA': 'Taux_Occupation_%',
    'SEJHP': 'Hospitalisations_Partielles',
    'PAS': 'Passages_Urgences'
}).sort_values('Lits', ascending=False).reset_index(drop=True)

print(f"✅ Trouvé {len(capacites_selected)} disciplines")
print(f"\n📋 Capacités par discipline (année {capacites_selected['Annee'].iloc[0]}):")
print(capacites_selected.to_string(index=False))

# Statistiques globales
total_beds = capacites_selected['Lits'].sum()
total_hospitalisations = capacites_selected['Hospitalisations_Completes'].sum()
total_jours = capacites_selected['Jours_Hospitalisation'].sum()
avg_occupancy = capacites_selected['Taux_Occupation_%'].mean()

print(f"\n📈 RÉSUMÉ PITIÉ-SALPÊTRIÈRE (2024):")
print(f"   ├─ Lits totaux: {int(total_beds)}")
print(f"   ├─ Hospitalisations: {int(total_hospitalisations):,}")
print(f"   ├─ Jours d'hospitalisation: {int(total_jours):,}")
print(f"   ├─ Taux d'occupation moyen: {avg_occupancy:.1f}%")
print(f"   └─ Disciplines: {len(capacites_selected)}")

# Détails par discipline
print(f"\n🏥 Détail par spécialité:")
for idx, row in capacites_selected.iterrows():
    print(f"   • {row['Discipline']:40} | {row['Lits']:4.0f} lits | {row['Hospitalisations_Completes']:6.0f} séjours")

# ==============================================================================
# 2. DONNÉES AGRÉGÉES HISTORIQUES (capact_tot0024.csv - tendances)
# ==============================================================================
print("\n\n📊 [2/2] Extraction des données agrégées...")

capact_tot = pd.read_csv(
    os.path.join(SAE_INPUT, 'capact_tot0024.csv'),
    sep=';',
    encoding='latin-1'
)

# Filtrer pour Pitié
historique = capact_tot[capact_tot['rs'] == PITIE_NAME].copy()

if len(historique) > 0:
    # Garder seulement les dernières années disponibles
    historique = historique[['an', 'LIT', 'SEJHC', 'JOU', 'PLA']].drop_duplicates('an').sort_values('an', ascending=False).head(10)
    historique = historique.rename(columns={
        'an': 'Annee',
        'LIT': 'Lits',
        'SEJHC': 'Hospitalisations',
        'JOU': 'Jours_Hospitalisation',
        'PLA': 'Taux_Occupation_%'
    }).sort_values('Annee', ascending=True).reset_index(drop=True)
    
    print(f"✅ Données historiques trouvées pour {len(historique)} année(s)")
    print(f"\n📈 Tendances historiques (données agrégées):")
    print(historique.to_string(index=False))
else:
    print("⚠️  Données historiques non disponibles")
    historique = None

# ==============================================================================
# 3. SAUVEGARDE RÉSUMÉ PITIÉ
# ==============================================================================
print("\n\n💾 Sauvegarde des données...")

# 3a. Résumé général
hospital_summary = {
    'Etablissement': PITIE_NAME,
    'Ville': 'Paris (Île-de-France)',
    'Annee': int(capacites_selected['Annee'].iloc[0]),
    'Lits_Totaux': int(total_beds),
    'Disciplines': len(capacites_selected),
    'Hospitalisations_2024': int(total_hospitalisations),
    'Jours_Hospitalisation': int(total_jours),
    'Taux_Occupation_Moyen_%': round(avg_occupancy, 1),
    'Date_Extraction': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    'Source': 'SAE (Statistiques d\'Activité et d\'Équipement) - Data.gouv.fr'
}

summary_df = pd.DataFrame([hospital_summary])
summary_path = os.path.join(OUTPUT_DIR, 'pitie_summary.csv')
summary_df.to_csv(summary_path, index=False, encoding='utf-8')
print(f"   ✅ Résumé général: {summary_path}")

# 3b. Capacités détaillées
capacites_path = os.path.join(OUTPUT_DIR, 'pitie_capacites.csv')
capacites_selected.to_csv(capacites_path, index=False, encoding='utf-8')
print(f"   ✅ Capacités détaillées: {capacites_path}")

# 3c. Historique si disponible
if historique is not None:
    historique_path = os.path.join(OUTPUT_DIR, 'pitie_historique.csv')
    historique.to_csv(historique_path, index=False, encoding='utf-8')
    print(f"   ✅ Historique: {historique_path}")

print("\n" + "="*100)
print("✨ EXTRACTION COMPLÉTÉE AVEC SUCCÈS!")
print("="*100)
print(f"\n💡 Prochaines étapes:")
print(f"   • Intégrer les données dans le dashboard Streamlit")
print(f"   • Combiner avec les données OSCOUR® (flow_urgences)")
print(f"   • Afficher les capacités et ressources par spécialité\n")
