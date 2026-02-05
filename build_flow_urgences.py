"""
🏥 Script de Construction du Flow Urgences depuis les Données OSCOUR Brutes
Construit une dataset cohérente et fiable pour le site web
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuration
CSV_FOLDER = 'CSV'
OUTPUT_FILE = 'data_logiciel/flow_urgences_oscour.csv'

# Région Île-de-France (code OSCOUR 11)
IDF_REGION_CODE = 11

# Mapping des pathologies - clés basées sur les noms de fichiers
PATHOLOGIES_MAPPING = {
    'allergie': 'Allergie',
    'asthme': 'Asthme',
    'bronchiolite': 'Bronchiolite',
    'bronchite': 'Bronchite',
    'covid-19': 'COVID-19',
    'gastro-enterite-aigue': 'Gastro-entérite aiguë',
    'gestes-auto-infliges': 'Gestes auto-infligés',
    'grippe': 'Grippe',
    'infections-respiratoires-aigues-ira': 'Infections respiratoires aigues (IRA)',
    'pathologies-orl': 'Pathologies ORL',
    'pneumopathie': 'Pneumopathie',
    'traumatisme': 'Traumatisme'
}

# Mapping des classes d'âge standardisées
AGE_CLASS_MAPPING = {
    '0 an': '0-14 ans',
    '00-10 ans': '0-14 ans',
    '1-14 ans': '0-14 ans',
    '1-4 ans': '0-14 ans',
    '5-9 ans': '0-14 ans',
    '5-14 ans': '0-14 ans',
    '10-14 ans': '0-14 ans',
    '00-14 ans': '0-14 ans',
    '00-04 ans': '0-14 ans',
    '11-17 ans': '15-44 ans',
    '15-44 ans': '15-44 ans',
    '15-64 ans': '15-64 ans',
    '18-24 ans': '15-44 ans',
    '25-44 ans': '15-44 ans',
    '45-64 ans': '45-64 ans',
    '65 ans et plus': '65+ ans',
    '65-74 ans': '65+ ans',
    '65 ans ou plus': '65+ ans',
    '75-84 ans': '65+ ans',
    '85 ans et plus': '65+ ans',
    'Tous âges': 'Tous âges',
    'Tous': 'Tous âges'
}

print("=" * 80)
print("🏥 CONSTRUCTION DU FLOW URGENCES DEPUIS LES DONNÉES OSCOUR")
print("=" * 80)

# Étape 1: Lister tous les fichiers CSV
print("\n📁 Étape 1: Détection des fichiers CSV...")
csv_files = [f for f in os.listdir(CSV_FOLDER) if f.endswith('.csv')]
print(f"   ✅ Détecté {len(csv_files)} fichiers CSV")

# Étape 2: Charger et traiter chaque fichier
print("\n📊 Étape 2: Chargement et traitement des données...")
all_data = []

for csv_file in sorted(csv_files):
    file_path = os.path.join(CSV_FOLDER, csv_file)
    
    # Identifier la pathologie
    pathology_key = None
    pathology_name = None
    for key, name in PATHOLOGIES_MAPPING.items():
        if key in csv_file.lower():
            pathology_key = key
            pathology_name = name
            break
    
    if not pathology_name:
        print(f"   ⚠️  Impossible d'identifier la pathologie pour {csv_file}")
        continue
    
    print(f"\n   📖 {pathology_name}")
    
    try:
        # Charger le CSV
        df = pd.read_csv(file_path, na_values=['', 'nan', 'N.D.', '-'])
        print(f"      📊 Lignes brutes: {len(df)}")
        
        # Vérifier que les colonnes essentielles existent
        if 'Région Code' not in df.columns or "Classe d'âge" not in df.columns:
            print(f"      ⚠️  Colonnes manquantes")
            continue
        
        # Convertir Région Code en entier
        df['Région Code'] = pd.to_numeric(df['Région Code'], errors='coerce')
        
        # Filtrer pour Île-de-France AVANT de créer le dataframe nettoyé
        df_idf_raw = df[df['Région Code'] == IDF_REGION_CODE].copy()
        print(f"      ✅ Lignes Île-de-France: {len(df_idf_raw)}")
        
        if len(df_idf_raw) == 0:
            print(f"      ⚠️  Aucune donnée pour Île-de-France")
            continue
        
        # Créer dataframe standardisé
        df_clean = df_idf_raw[['Région Code', 'Région', "Classe d'âge"]].copy()
        df_clean['raison'] = pathology_name
        
        # Traiter la date - déterminer le type de données (hebdomadaire ou annuelle)
        if '1er jour de la semaine' in df_idf_raw.columns and 'Semaine' in df_idf_raw.columns:
            # Données hebdomadaires
            df_clean['date_semaine'] = pd.to_datetime(df_idf_raw['1er jour de la semaine'], format='%Y-%m-%d')
            df_clean['annee_semaine'] = df_idf_raw['Semaine']
            df_clean['annee'] = df_clean['date_semaine'].dt.year
            df_clean['mois'] = df_clean['date_semaine'].dt.month
            df_clean['semaine'] = df_clean['date_semaine'].dt.isocalendar().week
        elif 'Année' in df_idf_raw.columns:
            # Données annuelles
            df_clean['annee'] = df_idf_raw['Année']
            df_clean['date_semaine'] = pd.to_datetime(df_idf_raw['Année'].astype(str) + '-07-01')
            df_clean['annee_semaine'] = df_idf_raw['Année'].astype(str)
            df_clean['mois'] = 7
            df_clean['semaine'] = 27
        else:
            print(f"      ⚠️  Format de date non reconnu")
            continue
        
        # Région
        df_clean['region_code'] = df_idf_raw['Région Code']
        df_clean['region'] = df_idf_raw['Région']
        
        # Classe d'âge - normaliser
        age_raw = df_idf_raw["Classe d'âge"].astype(str).str.strip()
        df_clean['classe_age'] = age_raw.map(lambda x: AGE_CLASS_MAPPING.get(x, x))
        
        # Identifier les colonnes de taux par leur contenu (plutôt que par nom exact)
        taux_passages_col = None
        taux_hosp_col = None
        taux_sos_col = None
        
        for col in df_idf_raw.columns:
            col_lower = col.lower()
            # Passages uniquement (ne pas confondre avec hospitalisation)
            if 'passages' in col_lower and 'urgences' in col_lower and 'hospitalis' not in col_lower:
                taux_passages_col = col
                print(f"      → Colonne passages: {col}")
            # Hospitalisation
            elif 'hospitalis' in col_lower or 'hospitalizat' in col_lower:
                taux_hosp_col = col
                print(f"      → Colonne hospitalisation: {col}")
            # SOS Médecins
            elif 'sos' in col_lower and ('médecin' in col_lower or 'acte' in col_lower):
                taux_sos_col = col
                print(f"      → Colonne SOS: {col}")
        
        # Ajouter les taux
        if taux_passages_col:
            df_clean['taux_passages_urgences'] = pd.to_numeric(df_idf_raw[taux_passages_col], errors='coerce')
        else:
            df_clean['taux_passages_urgences'] = np.nan
            print(f"      ⚠️  Colonne passages non trouvée")
        
        if taux_hosp_col:
            df_clean['taux_hospitalisation'] = pd.to_numeric(df_idf_raw[taux_hosp_col], errors='coerce')
        else:
            df_clean['taux_hospitalisation'] = np.nan
            print(f"      ⚠️  Colonne hospitalisation non trouvée")
        
        if taux_sos_col:
            df_clean['taux_actes_sos_medecins'] = pd.to_numeric(df_idf_raw[taux_sos_col], errors='coerce')
        else:
            df_clean['taux_actes_sos_medecins'] = np.nan
            print(f"      ⚠️  Colonne SOS non trouvée")
        
        # Calculer ratio_hosp
        df_clean['ratio_hosp'] = np.where(
            df_clean['taux_passages_urgences'] > 0,
            df_clean['taux_hospitalisation'] / (df_clean['taux_passages_urgences'] + 1),
            0
        )
        
        print(f"      ✅ Après nettoyage: {len(df_clean)} lignes")
        
        all_data.append(df_clean)
        
    except Exception as e:
        print(f"      ❌ Erreur: {str(e)}")
        import traceback
        traceback.print_exc()
        continue

# Étape 3: Concaténer tous les données
print("\n🔗 Étape 3: Fusion des données...")
if all_data:
    flow_urgences = pd.concat(all_data, ignore_index=True)
    print(f"   ✅ Total: {len(flow_urgences)} lignes")
else:
    print("   ❌ Aucune donnée à fusionner")
    exit(1)

# Étape 4: Nettoyer et valider
print("\n🧹 Étape 4: Nettoyage et validation...")

# Compter les NaN avant remplissage
for col in ['taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins']:
    nan_count = flow_urgences[col].isna().sum()
    print(f"   • {col}: {nan_count} NaN avant remplissage")

# Remplir les NaN avec la médiane par pathologie et classe d'âge
for col in ['taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins']:
    flow_urgences[col] = flow_urgences.groupby(['raison', 'classe_age'])[col].transform(
        lambda x: x.fillna(x.median())
    )

# Remplir les NaN restants avec la médiane globale
for col in ['taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins']:
    global_median = flow_urgences[col].median()
    flow_urgences[col] = flow_urgences[col].fillna(global_median)

# Assurer que les valeurs sont positives
for col in ['taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins']:
    flow_urgences[col] = flow_urgences[col].clip(lower=0)

print(f"   ✅ Valeurs manquantes traitées")
print(f"   ✅ Valeurs négatives corrigées")

# Étape 5: Ordre et sélection des colonnes
print("\n📋 Étape 5: Organisation finale...")
columns_order = [
    'date_semaine', 'annee', 'mois', 'semaine', 'annee_semaine',
    'region_code', 'region',
    'raison', 'classe_age',
    'taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins',
    'ratio_hosp'
]

flow_urgences = flow_urgences[columns_order].sort_values(['date_semaine', 'raison', 'classe_age']).reset_index(drop=True)

# Étape 6: Statistiques finales
print("\n📊 Étape 6: Statistiques finales...")
print(f"\n   📅 Période couverte: {flow_urgences['date_semaine'].min().date()} → {flow_urgences['date_semaine'].max().date()}")
print(f"   🏥 Région: {flow_urgences['region'].unique()[0] if len(flow_urgences) > 0 else 'N/A'}")
print(f"   🦠 Pathologies: {flow_urgences['raison'].nunique()}")
pathologies = sorted(flow_urgences['raison'].unique())
for p in pathologies:
    count = len(flow_urgences[flow_urgences['raison'] == p])
    print(f"      - {p}: {count} enregistrements")

print(f"   👥 Classes d'âge: {flow_urgences['classe_age'].nunique()}")

print(f"\n   🔢 Total lignes: {len(flow_urgences)}")

# Vérifier les valeurs manquantes
print(f"\n   ✅ Valeurs finales:")
for col in ['taux_passages_urgences', 'taux_hospitalisation', 'taux_actes_sos_medecins']:
    missing = flow_urgences[col].isna().sum()
    pct = 100 * missing / len(flow_urgences) if len(flow_urgences) > 0 else 0
    print(f"      - {col}: {missing} NaN ({pct:.1f}%)")

# Étape 7: Sauvegarder
print(f"\n💾 Étape 7: Sauvegarde...")
os.makedirs('data_logiciel', exist_ok=True)
flow_urgences.to_csv(OUTPUT_FILE, index=False)
print(f"   ✅ Sauvegardé: {OUTPUT_FILE}")
print(f"   📦 Taille: {os.path.getsize(OUTPUT_FILE) / 1024 / 1024:.2f} MB")

# Afficher aperçu
print("\n👀 Aperçu des données (10 premières lignes):")
print(flow_urgences.head(10))

print("\n" + "=" * 80)
print("✅ CONSTRUCTION TERMINÉE AVEC SUCCÈS!")
print("=" * 80)
print(f"\nProchaine étape: Adapter app.py pour charger flow_urgences_oscour.csv")
