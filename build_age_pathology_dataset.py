#!/usr/bin/env python3
"""
Créer un dataset consolidé avec pathologies et classes d'âge
Conserve les formats ORIGINAUX des noms et colonnes
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os

print("\n" + "="*100)
print("🏥 CONSTRUCTION DU DATASET: PATHOLOGIES × CLASSE D'ÂGE (FORMAT ORIGINAL)")
print("="*100)

# ==================== 1. EXTRAIRE OSCOUR BRUT (COVID PAR ÂGE) ====================
print("\n1️⃣  EXTRACTION OSCOUR BRUT (COVID)...")

# Départements Île-de-France
deps_idf = ['75', '77', '78', '91', '92', '93', '94', '95']

df_oscour = pd.read_csv(
    'data_logiciel/OSCOUR_input/sursaud-covid-quot-dep-2025-01-01-18h00.csv',
    sep=';',
    low_memory=False
)

# Filtrer Île-de-France
df_oscour['dep'] = df_oscour['dep'].astype(str).str.zfill(2)
df_oscour_idf = df_oscour[df_oscour['dep'].isin(deps_idf)].copy()

# Nettoyer les données
df_oscour_idf['date_de_passage'] = pd.to_datetime(df_oscour_idf['date_de_passage'])
df_oscour_idf['nbre_pass_corona'] = pd.to_numeric(df_oscour_idf['nbre_pass_corona'], errors='coerce').fillna(0).astype(int)
df_oscour_idf['nbre_hospit_corona'] = pd.to_numeric(df_oscour_idf['nbre_hospit_corona'], errors='coerce').fillna(0).astype(int)

# Mapper les classes d'âge OSCOUR aux labels lisibles
age_mapping = {
    '0': '0-4 ans',
    '1': '5-14 ans',
    '2': '15-44 ans',
    '3': '45-64 ans',
    '4': '65-74 ans',
    '5': '75-84 ans',
    '6': '85+ ans'
}

df_oscour_idf['classe_age'] = df_oscour_idf['sursaud_cl_age_corona'].astype(str).map(age_mapping)
df_oscour_idf['pathologie'] = 'COVID-19'
df_oscour_idf['date'] = df_oscour_idf['date_de_passage']
df_oscour_idf['passages'] = df_oscour_idf['nbre_pass_corona']
df_oscour_idf['hospitalisations'] = df_oscour_idf['nbre_hospit_corona']

# Agréger par date, classe d'âge, pathologie
covid_data = df_oscour_idf.groupby(['date', 'pathologie', 'classe_age']).agg({
    'passages': 'sum',
    'hospitalisations': 'sum'
}).reset_index()

print(f"   ✅ {len(covid_data)} lignes COVID (date × âge)")
print(f"   Classes d'âge: {sorted(covid_data['classe_age'].dropna().unique())}")
print(f"   Plage dates: {covid_data['date'].min().date()} à {covid_data['date'].max().date()}")

# ==================== 2. CHARGER FICHIERS CSV AVEC FORMATS ORIGINAUX ====================
print("\n2️⃣  ANALYSE FICHIERS CSV (autres pathologies)...")

csv_dir = 'CSV/'
csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]

csv_data_list = []

for csv_file in sorted(csv_files):
    if 'covid' in csv_file.lower():
        continue  # Ignorer le COVID des CSV, on a OSCOUR
    
    # Garder le nom ORIGINAL du fichier (nettoyer juste l'extension)
    pathologie_original = csv_file.replace('.csv', '')
    
    df_csv = pd.read_csv(os.path.join(csv_dir, csv_file))
    
    print(f"   • {pathologie_original[:50]:50} ")
    print(f"     Colonnes: {list(df_csv.columns)[:3]}...")
    
    # Chercher les colonnes clés
    date_col = None
    age_col = None
    pass_col = None
    hosp_col = None
    
    # Trouver colonne de date
    for col in df_csv.columns:
        if 'date' in col.lower() or 'semaine' in col.lower():
            date_col = col
            break
    
    # Trouver colonne de classe d'âge
    for col in df_csv.columns:
        if 'classe' in col.lower() and 'age' in col.lower():
            age_col = col
            break
    
    # Trouver colonnes passages et hospitalisations
    for col in df_csv.columns:
        if 'passage' in col.lower() and 'hosp' not in col.lower():
            pass_col = col
            break
    
    for col in df_csv.columns:
        if 'hospit' in col.lower() or 'hospitalisation' in col.lower():
            hosp_col = col
            break
    
    # Construire le dataframe
    if date_col:
        df_prep = df_csv.copy()
        
        # Parser la date
        try:
            df_prep['date'] = pd.to_datetime(df_prep[date_col])
        except:
            pass
        
        if 'date' in df_prep.columns:
            # Passages et hospitalisations
            passages = pd.to_numeric(df_prep[pass_col], errors='coerce').fillna(0).astype(int) if pass_col else 0
            hospitalisations = pd.to_numeric(df_prep[hosp_col], errors='coerce').fillna(0).astype(int) if hosp_col else 0
            
            if age_col and age_col in df_prep.columns:
                # Avec classe d'âge - garder ORIGINAL
                result = df_prep[[age_col, 'date']].copy()
                result['classe_age'] = df_prep[age_col].astype(str)
                result['passages'] = passages
                result['hospitalisations'] = hospitalisations
                result['pathologie'] = pathologie_original
                result = result[['date', 'pathologie', 'classe_age', 'passages', 'hospitalisations']]
                csv_data_list.append(result)
                print(f"     ✓ Avec âge: {result['classe_age'].nunique()} classes")
            else:
                # Sans classe d'âge - créer "Tous âges"
                result = df_prep[['date']].copy()
                result['classe_age'] = 'Tous âges'
                result['passages'] = passages
                result['hospitalisations'] = hospitalisations
                result['pathologie'] = pathologie_original
                result = result[['date', 'pathologie', 'classe_age', 'passages', 'hospitalisations']]
                csv_data_list.append(result)
                print(f"     ✓ Sans âge (Tous âges)")

# ==================== 3. CRÉER DATASET UNIFIÉ ====================
print("\n3️⃣  CRÉATION DATASET UNIFIÉ...")

all_data = covid_data.copy()

# Ajouter les données CSV
for csv_df in csv_data_list:
    all_data = pd.concat([all_data, csv_df], ignore_index=True)

# Nettoyer et trier
all_data = all_data.dropna(subset=['date'])
all_data = all_data.sort_values(['date', 'pathologie', 'classe_age']).reset_index(drop=True)

print(f"   ✅ {len(all_data)} lignes au total")
print(f"   ✅ {all_data['pathologie'].nunique()} pathologies")
print(f"   ✅ {all_data['classe_age'].nunique()} classes d'âge uniques")

# ==================== 4. SAUVEGARDER ====================
print("\n4️⃣  SAUVEGARDE...")

output_file = 'data_logiciel/urgences_par_age_pathologie.csv'
all_data.to_csv(output_file, index=False)

print(f"   ✅ Fichier sauvegardé: {output_file}")

# ==================== 5. RÉSUMÉ ====================
print("\n" + "="*100)
print("📊 RÉSUMÉ DU DATASET")
print("="*100)

print(f"\n✓ Pathologies ({all_data['pathologie'].nunique()}):")
for path in sorted(all_data['pathologie'].unique())[:15]:
    count = len(all_data[all_data['pathologie'] == path])
    print(f"  • {path:60} - {count:,} lignes")

print(f"\n✓ Classes d'âge ({all_data['classe_age'].nunique()}):")
for age in sorted(all_data['classe_age'].dropna().unique()):
    count = len(all_data[all_data['classe_age'] == age])
    print(f"  • {str(age):25} - {count:,} lignes")

print(f"\n✓ Plage de dates:")
print(f"  De {all_data['date'].min().date()} à {all_data['date'].max().date()}")

print("\n" + "="*100)
print("✅ DATASET PRÊT AVEC FORMATS ORIGINAUX!")
print("="*100 + "\n")

# ==================== 1. EXTRAIRE OSCOUR BRUT (COVID PAR ÂGE) ====================
print("\n1️⃣  EXTRACTION OSCOUR BRUT (COVID)...")

# Départements Île-de-France
deps_idf = ['75', '77', '78', '91', '92', '93', '94', '95']

df_oscour = pd.read_csv(
    'data_logiciel/OSCOUR_input/sursaud-covid-quot-dep-2025-01-01-18h00.csv',
    sep=';'
)

# Filtrer Île-de-France
df_oscour['dep'] = df_oscour['dep'].astype(str).str.zfill(2)
df_oscour_idf = df_oscour[df_oscour['dep'].isin(deps_idf)].copy()

# Nettoyer les données
df_oscour_idf['date_de_passage'] = pd.to_datetime(df_oscour_idf['date_de_passage'])
df_oscour_idf['nbre_pass_corona'] = pd.to_numeric(df_oscour_idf['nbre_pass_corona'], errors='coerce').fillna(0).astype(int)
df_oscour_idf['nbre_hospit_corona'] = pd.to_numeric(df_oscour_idf['nbre_hospit_corona'], errors='coerce').fillna(0).astype(int)

# Renommer colonnes pour cohérence
df_oscour_idf['classe_age'] = df_oscour_idf['sursaud_cl_age_corona'].astype(str)
df_oscour_idf['pathologie'] = 'COVID-19'
df_oscour_idf['date'] = df_oscour_idf['date_de_passage']
df_oscour_idf['passages'] = df_oscour_idf['nbre_pass_corona']
df_oscour_idf['hospitalisations'] = df_oscour_idf['nbre_hospit_corona']

# Agréger par date, classe d'âge, pathologie
covid_data = df_oscour_idf.groupby(['date', 'pathologie', 'classe_age']).agg({
    'passages': 'sum',
    'hospitalisations': 'sum'
}).reset_index()

print(f"   ✅ {len(covid_data)} lignes COVID (date × âge)")
print(f"   Classes d'âge: {sorted(covid_data['classe_age'].unique())}")
print(f"   Plage dates: {covid_data['date'].min().date()} à {covid_data['date'].max().date()}")

# ==================== 2. VÉRIFIER FICHIERS CSV ====================
print("\n2️⃣  ANALYSE FICHIERS CSV (autres pathologies)...")

csv_dir = 'CSV/'
csv_files = [f for f in os.listdir(csv_dir) if f.endswith('.csv')]

csv_data_list = []

for csv_file in sorted(csv_files):
    if 'covid' in csv_file.lower():
        continue  # Ignorer le COVID des CSV, on a OSCOUR
    
    pathologie = csv_file.replace('-passages-urgences-et-actes-sos-medecin', '')\
                          .replace('-region', '')\
                          .replace('.csv', '')\
                          .replace('-', ' ')\
                          .title()
    
    df_csv = pd.read_csv(os.path.join(csv_dir, csv_file))
    
    # Vérifier les colonnes
    has_age = any('age' in col.lower() or 'classe' in col.lower() for col in df_csv.columns)
    
    print(f"   • {pathologie:30} - Colonnes: {len(df_csv.columns)}")
    print(f"     └─ Avec âge: {'✓ OUI' if has_age else '✗ NON'}")
    
    if has_age:
        age_cols = [c for c in df_csv.columns if 'age' in c.lower() or 'classe' in c.lower()]
        print(f"        Colonnes âge: {age_cols}")

# ==================== 3. CRÉER DATASET UNIFIÉ ====================
print("\n3️⃣  CRÉATION DATASET UNIFIÉ...")

# Pour les CSV sans âge, on va créer des entrées "Tous âges"
all_data = covid_data.copy()

# Ajouter les données CSV (simplifiées)
for csv_file in sorted(csv_files):
    if 'covid' in csv_file.lower():
        continue
    
    pathologie = csv_file.replace('-passages-urgences-et-actes-sos-medecin', '')\
                          .replace('-region', '')\
                          .replace('.csv', '')\
                          .replace('-', ' ')\
                          .title()
    
    df_csv = pd.read_csv(os.path.join(csv_dir, csv_file))
    
    # Chercher colonnes de date
    date_col = None
    for col in df_csv.columns:
        if 'date' in col.lower() or 'semaine' in col.lower():
            date_col = col
            break
    
    if date_col and len(df_csv) > 0:
        df_csv_prep = df_csv.copy()
        
        # Essayer de convertir la date
        if date_col in df_csv_prep.columns:
            try:
                df_csv_prep['date'] = pd.to_datetime(df_csv_prep[date_col])
            except:
                pass
        
        if 'date' in df_csv_prep.columns:
            # Chercher colonnes de passages/hospitalisations
            pass_col = next((c for c in df_csv_prep.columns if 'passage' in c.lower() and 'hosp' not in c.lower()), None)
            hosp_col = next((c for c in df_csv_prep.columns if 'hosp' in c.lower()), None)
            
            if pass_col or hosp_col:
                # Créer entrée "Tous âges"
                csv_agg = df_csv_prep[[c for c in ['date', pass_col, hosp_col] if c in df_csv_prep.columns or c is None]].copy()
                
                if pass_col:
                    csv_agg['passages'] = pd.to_numeric(df_csv_prep[pass_col], errors='coerce').fillna(0).astype(int)
                else:
                    csv_agg['passages'] = 0
                
                if hosp_col:
                    csv_agg['hospitalisations'] = pd.to_numeric(df_csv_prep[hosp_col], errors='coerce').fillna(0).astype(int)
                else:
                    csv_agg['hospitalisations'] = 0
                
                csv_agg['pathologie'] = pathologie
                csv_agg['classe_age'] = 'Tous âges'
                csv_agg = csv_agg[['date', 'pathologie', 'classe_age', 'passages', 'hospitalisations']]
                
                all_data = pd.concat([all_data, csv_agg], ignore_index=True)

# Nettoyer
all_data = all_data.sort_values(['date', 'pathologie', 'classe_age']).reset_index(drop=True)

print(f"   ✅ {len(all_data)} lignes au total")
print(f"   ✅ {all_data['pathologie'].nunique()} pathologies")
print(f"   ✅ {all_data['classe_age'].nunique()} classes d'âge")

# ==================== 4. SAUVEGARDER ====================
print("\n4️⃣  SAUVEGARDE...")

output_file = 'data_logiciel/urgences_par_age_pathologie.csv'
all_data.to_csv(output_file, index=False)

print(f"   ✅ Fichier sauvegardé: {output_file}")
print(f"   Taille: {len(all_data):,} lignes")
print(f"   Colonnes: {all_data.columns.tolist()}")

# ==================== 5. RÉSUMÉ ====================
print("\n" + "="*100)
print("📊 RÉSUMÉ DU DATASET")
print("="*100)

print(f"\n✓ Pathologies ({all_data['pathologie'].nunique()}):")
for path in sorted(all_data['pathologie'].unique()):
    count = len(all_data[all_data['pathologie'] == path])
    print(f"  • {path:25} - {count:,} enregistrements")

print(f"\n✓ Classes d'âge ({all_data['classe_age'].nunique()}):")
for age in sorted(all_data['classe_age'].unique()):
    count = len(all_data[all_data['classe_age'] == age])
    print(f"  • {str(age):15} - {count:,} enregistrements")

print(f"\n✓ Plage de dates:")
print(f"  De {all_data['date'].min().date()} à {all_data['date'].max().date()}")

print(f"\n✓ Statistiques (OSCOUR COVID):")
covid_stats = all_data[all_data['pathologie'] == 'COVID-19']
if len(covid_stats) > 0:
    print(f"  • Passages COVID total: {covid_stats['passages'].sum():,.0f}")
    print(f"  • Hospitalisations COVID total: {covid_stats['hospitalisations'].sum():,.0f}")

print("\n" + "="*100)
print("✅ DATASET PRÊT À UTILISER!")
print("="*100 + "\n")
