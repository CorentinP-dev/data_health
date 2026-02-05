"""
Script d'analyse détaillée des datasets hospitaliers
"""
import pandas as pd
import os
from pathlib import Path

def analyze_dataset(name: str, path: str) -> dict:
    """Analyser un dataset CSV"""
    print(f"\n{'='*70}")
    print(f"🔍 Dataset: {name}")
    print(f"{'='*70}")
    
    if not os.path.exists(path):
        print(f"❌ Fichier non trouvé: {path}")
        return {}
    
    try:
        df = pd.read_csv(path)
        
        info = {
            'name': name,
            'path': path,
            'shape': df.shape,
            'columns': list(df.columns),
            'dtypes': df.dtypes.to_dict(),
            'missing': df.isnull().sum().to_dict(),
            'duplicates': df.duplicated().sum()
        }
        
        print(f"\n📊 Shape: {df.shape[0]} lignes × {df.shape[1]} colonnes")
        print(f"\n📋 Colonnes:")
        for col in df.columns:
            print(f"  • {col} ({df[col].dtype})")
        
        print(f"\n⚠️ Valeurs manquantes:")
        missing_info = df.isnull().sum()
        missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
        for col in df.columns:
            if missing_info[col] > 0:
                print(f"  • {col}: {missing_info[col]} ({missing_pct[col]}%)")
        
        print(f"\n🔄 Doublons: {df.duplicated().sum()}")
        
        print(f"\n📈 Aperçu:")
        print(df.head(3).to_string())
        
        print(f"\n📅 Plage de données:")
        for col in df.columns:
            if df[col].dtype == 'object' and 'date' in col.lower():
                print(f"  • {col}: {df[col].min()} → {df[col].max()}")
        
        return info
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return {}

def main():
    datasets = {
        'Flow Urgences (PRINCIPAL)': 'data_logiciel/flow_urgences.csv',
        'OSCOUR - COVID par Département': 'data_logiciel/OSCOUR_input/sursaud-covid-quot-dep-2025-01-01-18h00.csv',
        'SAE - Capacité Totale': 'data_logiciel/SAE_input/capact_tot0024.csv',
        'SAE - Capacité 0-24': 'data_logiciel/SAE_input/capact0024.csv',
        'SAE - Capacité 24h': 'data_logiciel/SAE_input/capact24.csv',
        'SAE - PM': 'data_logiciel/SAE_input/pm_01_24.csv',
        'SAE - PNM': 'data_logiciel/SAE_input/pnm_01_24.csv',
    }
    
    results = {}
    for name, path in datasets.items():
        results[name] = analyze_dataset(name, path)
    
    print("\n" + "="*70)
    print("📋 RÉSUMÉ")
    print("="*70)
    
    for name, info in results.items():
        if info:
            print(f"\n✅ {name}")
            print(f"   Shape: {info['shape']}")
            print(f"   Colonnes: {len(info['columns'])}")
            print(f"   Doublons: {info['duplicates']}")

if __name__ == "__main__":
    main()
