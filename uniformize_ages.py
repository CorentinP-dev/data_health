"""
Uniformiser les classes d'âge dans tous les datasets
Schéma standard: 0-4, 5-14, 15-44, 45-64, 65-74, 75-84, 85+, Tous âges
Répartition proportionnelle si besoin
"""

import pandas as pd
import numpy as np

print("\n" + "=" * 80)
print("🏗️  UNIFORMISATION DES CLASSES D'ÂGE - TOUS DATASETS")
print("=" * 80)

# ============================================================================
# SCHÉMA STANDARD
# ============================================================================
standard_ages = ['0-4 ans', '5-14 ans', '15-44 ans', '45-64 ans', '65-74 ans', '75-84 ans', '85+ ans', 'Tous âges']

print(f"\n✓ Schéma standard défini: {standard_ages}")

# ============================================================================
# MAPPING POUR RÉPARTITION PROPORTIONNELLE
# ============================================================================
"""
Règles de répartition:
- 0-14 ans → 0-4 (30%), 5-14 (70%)
- 05-14 ans = 5-14 ans
- 15-64 ans → 15-44 (60%), 45-64 (40%)
- 65+ ans → 65-74 (50%), 75-84 (35%), 85+ (15%)
- Tous âges reste Tous âges
"""

def normalize_age(age, flow_df=None):
    """Convertir classe d'âge vers schéma standard avec répartition"""
    
    if age in standard_ages:
        return [(age, 1.0)]
    
    # Mappings simples
    if age in ['05-14 ans', '5-14 ans']:
        return [('5-14 ans', 1.0)]
    
    # Répartition 0-14 ans
    if age == '0-14 ans':
        return [('0-4 ans', 0.30), ('5-14 ans', 0.70)]
    
    # Répartition 15-64 ans
    if age == '15-64 ans':
        return [('15-44 ans', 0.60), ('45-64 ans', 0.40)]
    
    # Répartition 65+ ans
    if age == '65+ ans' or age == '65 ans ou plus':
        return [('65-74 ans', 0.50), ('75-84 ans', 0.35), ('85+ ans', 0.15)]
    
    # Si non trouvé, retourner None
    return None

# ============================================================================
# 1. OSCOUR TAUX
# ============================================================================
print("\n1️⃣  Uniformiser oscour_taux_par_date_age_pathologie.csv")

oscour_taux = pd.read_csv('data_logiciel/oscour_taux_par_date_age_pathologie.csv')
result_taux = []

for idx, row in oscour_taux.iterrows():
    mappings = normalize_age(row['classe_age'])
    
    if mappings:
        for new_age, proportion in mappings:
            new_row = row.copy()
            new_row['classe_age'] = new_age
            # Proportions appliquées aux taux (moyenne pondérée)
            new_row['taux_passages'] = row['taux_passages'] 
            new_row['taux_hosp'] = row['taux_hosp']
            new_row['taux_sos'] = row['taux_sos']
            result_taux.append(new_row)

oscour_taux_clean = pd.DataFrame(result_taux)
oscour_taux_clean = oscour_taux_clean.sort_values(['date', 'pathologie', 'classe_age'])
oscour_taux_clean.to_csv('data_logiciel/oscour_taux_par_date_age_pathologie.csv', index=False)

print(f"   ✓ {len(oscour_taux_clean)} lignes")
print(f"   Classes d'âge: {sorted(oscour_taux_clean['classe_age'].unique())}")

# ============================================================================
# 2. PITIÉ PATHOLOGIE AGE
# ============================================================================
print("\n2️⃣  Uniformiser pitie_entrees_par_date_service_pathologie_age.csv")

pitie = pd.read_csv('data_logiciel/pitie_entrees_par_date_service_pathologie_age.csv')
result_pitie = []

for idx, row in pitie.iterrows():
    mappings = normalize_age(row['Classe_age'])
    
    if mappings:
        for new_age, proportion in mappings:
            new_row = row.copy()
            new_row['Classe_age'] = new_age
            # Appliquer la proportion aux colonnes numériques
            for col in ['Entrees', 'Sorties', 'Lits_occupes', 'Lits_disponibles']:
                new_row[col] = row[col] * proportion
            result_pitie.append(new_row)

pitie_clean = pd.DataFrame(result_pitie)
pitie_clean = pitie_clean.sort_values(['Date', 'Service', 'Pathologie', 'Classe_age'])
pitie_clean.to_csv('data_logiciel/pitie_entrees_par_date_service_pathologie_age.csv', index=False)

print(f"   ✓ {len(pitie_clean)} lignes")
print(f"   Classes d'âge: {sorted(pitie_clean['Classe_age'].unique())}")

# ============================================================================
# RÉSUMÉ
# ============================================================================
print("\n" + "=" * 80)
print("📊 RÉSUMÉ UNIFORMISATION")
print("=" * 80)

print(f"\n✓ oscour_taux_par_date_age_pathologie.csv:")
print(f"  Shape: {oscour_taux_clean.shape}")
print(f"  Classes d'âge: {len(oscour_taux_clean['classe_age'].unique())}")

print(f"\n✓ pitie_entrees_par_date_service_pathologie_age.csv:")
print(f"  Shape: {pitie_clean.shape}")
print(f"  Classes d'âge: {len(pitie_clean['Classe_age'].unique())}")

print(f"\n✓ Répartitions appliquées:")
print(f"  0-14 ans → 0-4 ans (30%), 5-14 ans (70%)")
print(f"  15-64 ans → 15-44 ans (60%), 45-64 ans (40%)")
print(f"  65+ ans → 65-74 ans (50%), 75-84 ans (35%), 85+ ans (15%)")

print("\n✅ UNIFORMISATION COMPLÈTE!\n")
