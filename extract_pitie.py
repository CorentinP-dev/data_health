#!/usr/bin/env python3
"""
Script pour extraire les données de Pitié-Salpêtrière depuis les fichiers SAE
"""
import pandas as pd
import os

sae_input_path = 'data_logiciel/SAE_input'

# Liste des fichiers à analyser
csv_files = {
    'capact24.csv': 'Capacités 2024 par discipline',
    'capact0024.csv': 'Capacités historiques 2005-2024',
    'capact_tot0024.csv': 'Capacités totales agrégées',
    'pm_01_24.csv': 'Personnel médical',
    'pnm_01_24.csv': 'Personnel non-médical'
}

print("\n" + "="*100)
print("🏥 RECHERCHE PITIÉ-SALPÊTRIÈRE DANS LES FICHIERS SAE")
print("="*100)

for csv_file, description in csv_files.items():
    filepath = os.path.join(sae_input_path, csv_file)
    
    print(f"\n📄 {csv_file} - {description}")
    print("-" * 100)
    
    try:
        # Essayer avec séparateur ';' et encoding latin-1 d'abord
        try:
            df = pd.read_csv(filepath, sep=';', encoding='latin-1', low_memory=False)
        except:
            df = pd.read_csv(filepath, sep=',', encoding='utf-8', low_memory=False)
        
        # Chercher Pitié-Salpêtrière
        pitie_mask = df['rs'].astype(str).str.contains('PITIE|Pitié|SALPE|Salpe', case=False, na=False)
        pitie_data = df[pitie_mask]
        
        if len(pitie_data) > 0:
            print(f"✅ Trouvé {len(pitie_data)} enregistrements pour Pitié-Salpêtrière")
            
            # Afficher les noms uniques d'établissements
            unique_names = pitie_data['rs'].unique()
            print(f"\n📋 Établissements trouvés ({len(unique_names)}):")
            for name in unique_names:
                count = len(pitie_data[pitie_data['rs'] == name])
                print(f"   - {name} ({count} enregistrements)")
            
            # Afficher les colonnes disponibles
            print(f"\n📊 Colonnes disponibles ({len(df.columns)}):")
            for col in df.columns[:10]:
                print(f"   - {col}")
            if len(df.columns) > 10:
                print(f"   ... et {len(df.columns) - 10} colonnes supplémentaires")
            
            # Afficher un échantillon de données
            print(f"\n🔍 Échantillon de données:")
            sample = pitie_data.iloc[0:min(2, len(pitie_data))]
            print(sample.to_string())
        else:
            print(f"❌ Aucun résultat pour Pitié-Salpêtrière")
            print(f"\n💡 Échantillon d'établissements ({len(df['rs'].unique())} uniques):")
            for name in df['rs'].unique()[:5]:
                print(f"   - {name}")
                
    except Exception as e:
        print(f"❌ Erreur: {e}")

print("\n" + "="*100)
