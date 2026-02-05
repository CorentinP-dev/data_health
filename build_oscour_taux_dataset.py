"""
Créer un dataset OSCOUR simplifié avec classes d'âge uniformisées
Base de données: flow_urgences_oscour.csv (taux OSCOUR officiels)
"""

import pandas as pd
import numpy as np

print("\n" + "=" * 80)
print("🏗️  CONSTRUCTION DATASET OSCOUR UNIFORMISÉ (TAUX)")
print("=" * 80)

# Charger flow_urgences_oscour.csv
print("\n1️⃣  Charger données OSCOUR")
df = pd.read_csv('data_logiciel/flow_urgences_oscour.csv')
df['date_semaine'] = pd.to_datetime(df['date_semaine'])

print(f"   ✓ Chargé: {df.shape[0]} lignes")
print(f"   Pathologies: {df['raison'].nunique()}")
print(f"   Classes d'âge avant: {df['classe_age'].nunique()}")

# ============================================================================
# Uniformiser les classes d'âge
# ============================================================================
print("\n2️⃣  Uniformiser classes d'âge")

age_mapping = {
    '0-14 ans': '0-14 ans',
    '05-14 ans': '5-14 ans',
    '15-44 ans': '15-44 ans',
    '15-64 ans': '15-64 ans',
    '45-64 ans': '45-64 ans',
    '65+ ans': '65+ ans',
    'Tous âges': 'Tous âges'
}

df['classe_age_clean'] = df['classe_age'].map(age_mapping)
df = df[df['classe_age_clean'].notna()].copy()
df['classe_age'] = df['classe_age_clean']
df = df.drop('classe_age_clean', axis=1)

print(f"   ✓ Classes d'âge après: {sorted(df['classe_age'].unique())}")

# ============================================================================
# Créer dataset final avec colonnes essentielles
# ============================================================================
print("\n3️⃣  Créer dataset final")

result = df[[
    'date_semaine', 'raison', 'classe_age',
    'taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins'
]].copy()

result.columns = ['date', 'pathologie', 'classe_age', 'taux_passages', 'taux_hosp', 'taux_sos']
result = result.sort_values(['date', 'pathologie', 'classe_age'])

# Sauvegarder
output_path = 'data_logiciel/oscour_taux_par_date_age_pathologie.csv'
result.to_csv(output_path, index=False)

print(f"   ✓ Fichier sauvegardé: {output_path}")
print(f"   Shape: {result.shape[0]:,} lignes × {result.shape[1]} colonnes")

# ============================================================================
# RÉSUMÉ
# ============================================================================
print("\n" + "=" * 80)
print("📊 RÉSUMÉ")
print("=" * 80)

print(f"\n✓ Pathologies ({result['pathologie'].nunique()}):")
for p in sorted(result['pathologie'].unique()):
    count = len(result[result['pathologie'] == p])
    print(f"  • {p:30} | {count:6,} lignes")

print(f"\n✓ Classes d'âge ({result['classe_age'].nunique()}):")
for a in sorted(result['classe_age'].unique()):
    count = len(result[result['classe_age'] == a])
    print(f"  • {a:20} | {count:6,} lignes")

print(f"\n✓ Plage de dates:")
print(f"  De {result['date'].min()} à {result['date'].max()}")

print(f"\n✓ Données statistiques (TAUX par 100k):")
print(f"  Taux passages moyen: {result['taux_passages'].mean():,.1f}")
print(f"  Taux hosp moyen: {result['taux_hosp'].mean():,.1f}")
print(f"  Taux SOS moyen: {result['taux_sos'].mean():,.1f}")

print("\n✅ DATASET CONSTRUIT AVEC SUCCÈS!\n")
