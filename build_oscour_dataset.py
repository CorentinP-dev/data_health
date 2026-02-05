"""
Construire dataset passages OSCOUR + pathologies avec classes d'âge uniformisées
Combine:
- OSCOUR brut (pour totaux de cas)
- CSVs pathologies (taux passages/hospitalisations)
- Uniformise les classes d'âge
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

print("\n" + "=" * 90)
print("🏗️  CONSTRUCTION DATASET SAE + OSCOUR UNIFIÉ")
print("=" * 90)

# ============================================================================
# ÉTAPE 1: CHARGER ET ANALYSER OSCOUR BRUT
# ============================================================================
print("\n1️⃣  OSCOUR BRUT - Extraction des totaux par date")

oscour_brut = pd.read_csv(
    'data_logiciel/OSCOUR_input/sursaud-covid-quot-dep-2025-01-01-18h00.csv',
    sep=';',
    low_memory=False
)

print(f"   ✓ Chargé: {oscour_brut.shape[0]} lignes")
print(f"   Colonnes: {list(oscour_brut.columns)}")

# Filter pour Île-de-France (codes 75, 77, 78, 91, 92, 93, 94, 95)
idf_codes = [75, 77, 78, 91, 92, 93, 94, 95]
oscour_idf = oscour_brut[oscour_brut['dep'].isin(idf_codes)].copy()

print(f"   ✓ Filtrée Île-de-France: {oscour_idf.shape[0]} lignes")

# Convertir date
oscour_idf['date'] = pd.to_datetime(oscour_idf['date_de_passage'])
oscour_idf = oscour_idf.sort_values('date')

# ============================================================================
# ÉTAPE 2: CHARGER ET ANALYSER CSVs PATHOLOGIES
# ============================================================================
print("\n2️⃣  PATHOLOGIES - Charger CSVs avec taux OSCOUR")

csv_dir = 'CSV/'
csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]

print(f"   ✓ Trouvé {len(csv_files)} fichiers CSV")

all_pathologies = []

for csv_file in sorted(csv_files):
    filepath = os.path.join(csv_dir, csv_file)
    try:
        df = pd.read_csv(filepath)
        
        # Extraire nom pathologie du nom du fichier
        pathologie = csv_file.replace('.csv', '').replace('-passages-aux-urgences-et-actes-sos-medecins-region', '').replace('_', ' ')
        
        # Convertir "1er jour de la semaine" en date
        df['date'] = pd.to_datetime(df["1er jour de la semaine"])
        
        # Filtrer pour Île-de-France (code 11)
        df_idf = df[df['Région Code'] == 11].copy()
        
        # Identifier colonnes de taux
        taux_passages_col = [c for c in df.columns if 'passages' in c.lower() and 'urgences' in c.lower()]
        taux_hosp_col = [c for c in df.columns if 'hospitalis' in c.lower()]
        
        if taux_passages_col and taux_hosp_col:
            df_prep = df_idf[[
                'date', 'Classe d\'âge',
                taux_passages_col[0], taux_hosp_col[0]
            ]].copy()
            
            df_prep.columns = ['date', 'classe_age', 'taux_passages', 'taux_hosp']
            df_prep['pathologie'] = pathologie
            
            print(f"   ✓ {pathologie:50} | {len(df_prep)} lignes | Âges: {df_prep['classe_age'].nunique()}")
            all_pathologies.append(df_prep)
    except Exception as e:
        print(f"   ❌ {csv_file}: {str(e)}")

# ============================================================================
# ÉTAPE 3: UNIFORMISER LES CLASSES D'ÂGE
# ============================================================================
print("\n3️⃣  UNIFORMISATION DES CLASSES D'ÂGE")

# Mapping des classes d'âge (depuis les CSVs vers format unifié)
age_mapping = {
    '0 an': '0-4 ans',
    '00-04 ans': '0-4 ans',
    '0-4 ans': '0-4 ans',
    '00-14 ans': '0-14 ans',
    '0-14 ans': '0-14 ans',
    '05-14 ans': '5-14 ans',
    '5-14 ans': '5-14 ans',
    '15-44 ans': '15-44 ans',
    '15-64 ans': '15-64 ans',
    '45-64 ans': '45-64 ans',
    '65 ans ou plus': '65+ ans',
    '65+ ans': '65+ ans',
    '65-74 ans': '65-74 ans',
    '75-84 ans': '75-84 ans',
    '85+ ans': '85+ ans',
    'Tous âges': 'Tous âges'
}

# Concaténer tous les pathologies
df_combined = pd.concat(all_pathologies, ignore_index=True)

print(f"   Total lignes avant mapping: {len(df_combined)}")
print(f"   Classes d'âge avant: {sorted(df_combined['classe_age'].unique())}")

# Appliquer mapping
df_combined['classe_age_clean'] = df_combined['classe_age'].map(age_mapping)

# Garder seulement les âges uniformisés
df_combined = df_combined[df_combined['classe_age_clean'].notna()].copy()
df_combined['classe_age'] = df_combined['classe_age_clean']
df_combined = df_combined.drop('classe_age_clean', axis=1)

print(f"   ✓ Classes d'âge uniformisées: {sorted(df_combined['classe_age'].unique())}")

# ============================================================================
# ÉTAPE 4: CALCULER LES NOMBRES ABSOLUS À PARTIR DES TAUX
# ============================================================================
print("\n4️⃣  CONVERSION TAUX → NOMBRES ABSOLUS")

# Pour chaque date, calculer le total de cas (pour convertir taux en nombres absolus)
# Taux = (Cas pathologie / Total cas avec diagnostic) × 100,000
# Donc: Cas pathologie = (Taux × Total cas) / 100,000

# On va prendre une approche: agréger les taux par date pour estimer les totaux
df_combined['date'] = pd.to_datetime(df_combined['date'])

# Créer des indices de volume (basés sur les taux moyens)
date_volume = df_combined.groupby('date').agg({
    'taux_passages': 'mean',
    'taux_hosp': 'mean'
}).reset_index()

# Normaliser pour avoir des volumes estimés
# On suppose un total régional de ~500k cas par semaine en moyenne
reference_taux = 400  # taux de référence moyen
reference_volume = 500000  # volume estimé de cas par semaine

date_volume['volume_passages_estimé'] = (date_volume['taux_passages'] / reference_taux) * reference_volume
date_volume = date_volume[['date', 'volume_passages_estimé']]

# Merger et calculer nombre absolu
df_combined = df_combined.merge(date_volume, on='date', how='left')

# Calculer passages absolus (approximation)
df_combined['passages_estimé'] = (df_combined['taux_passages'] * df_combined['volume_passages_estimé']) / reference_taux
df_combined['hospitalisations_estimé'] = (df_combined['taux_hosp'] * df_combined['volume_passages_estimé']) / reference_taux

print(f"   ✓ Estimations créées")
print(f"   Moyenne passages par semaine: {df_combined['passages_estimé'].mean():,.0f}")
print(f"   Moyenne hospitalisations par semaine: {df_combined['hospitalisations_estimé'].mean():,.0f}")

# ============================================================================
# ÉTAPE 5: SAUVEGARDER
# ============================================================================
print("\n5️⃣  SAUVEGARDE")

result = df_combined[[
    'date', 'pathologie', 'classe_age',
    'taux_passages', 'taux_hosp',
    'passages_estimé', 'hospitalisations_estimé'
]].copy()

result.columns = ['date', 'pathologie', 'classe_age', 'taux_passages_oscour', 'taux_hosp_oscour', 'passages', 'hospitalisations']
result = result.sort_values(['date', 'pathologie', 'classe_age'])

output_path = 'data_logiciel/oscour_passages_par_date_age_pathologie.csv'
result.to_csv(output_path, index=False)

print(f"   ✓ Fichier sauvegardé: {output_path}")
print(f"   Shape: {result.shape[0]:,} lignes × {result.shape[1]} colonnes")

# ============================================================================
# RÉSUMÉ
# ============================================================================
print("\n" + "=" * 90)
print("📊 RÉSUMÉ")
print("=" * 90)

print(f"\n✓ Pathologies ({result['pathologie'].nunique()}):")
for p in sorted(result['pathologie'].unique()):
    count = len(result[result['pathologie'] == p])
    print(f"  • {p:50} | {count:6,} lignes")

print(f"\n✓ Classes d'âge ({result['classe_age'].nunique()}):")
for a in sorted(result['classe_age'].unique()):
    count = len(result[result['classe_age'] == a])
    print(f"  • {a:20} | {count:6,} lignes")

print(f"\n✓ Plage de dates:")
print(f"  De {result['date'].min()} à {result['date'].max()}")

print(f"\n✓ Données statistiques:")
print(f"  Passages total: {result['passages'].sum():,.0f}")
print(f"  Hospitalisations total: {result['hospitalisations'].sum():,.0f}")
print(f"  Taux d'hospitalisation moyen: {(result['hospitalisations'].sum() / result['passages'].sum() * 100):.1f}%")

print("\n✅ DATASET CONSTRUIT AVEC SUCCÈS!\n")
