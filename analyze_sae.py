#!/usr/bin/env python3
"""Analyse des fichiers SAE_input pour Pitié-Salpêtrière"""

import pandas as pd
import os

# Répertoire SAE
sae_dir = '/Users/corentinpelletier/Sur mon Mac/GitHub/CorentinP-dev/Data_health/data_logiciel/SAE_input'
os.chdir(sae_dir)

csv_files = [
    'capact0024.csv',
    'capact24.csv', 
    'capact_tot0024.csv',
    'pm_01_24.csv',
    'pnm_01_24.csv'
]

for csv_file in csv_files:
    if os.path.exists(csv_file):
        print(f"\n{'='*80}")
        print(f"📄 {csv_file}")
        print('='*80)
        try:
            df = pd.read_csv(csv_file, sep=';', encoding='latin-1')
        except Exception as e:
            try:
                df = pd.read_csv(csv_file, sep=',', encoding='utf-8')
            except Exception as e2:
                print(f"❌ Erreur lecture: {e} / {e2}")
                continue
        
        print(f"Shape: {df.shape}")
        print(f"\nColonnes ({len(df.columns)}):")
        for i, col in enumerate(df.columns, 1):
            print(f"  {i}. {col}")
        
        print(f"\n📋 Premiers 5 enregistrements:")
        print(df.head(5))
        
        # Chercher les colonnes de nom d'établissement
        nom_cols = [c for c in df.columns if 'nom' in c.lower() or 'libelle' in c.lower() or 'etab' in c.lower()]
        
        if nom_cols:
            col_name = nom_cols[0]
            print(f"\n🏥 Recherche Pitié-Salpêtrière (colonne: {col_name})...")
            
            # Converter en string et chercher
            df[col_name] = df[col_name].astype(str)
            pitie_rows = df[df[col_name].str.contains('Pitié|PITIE|Salpetriere|SALPETRIERE', case=False, na=False)]
            
            print(f"   Trouvé: {len(pitie_rows)} lignes")
            if len(pitie_rows) > 0:
                print(f"\n   Détail:")
                print(pitie_rows)
        
        print("\n")
