import pandas as pd
import os

print("=" * 80)
print("📊 VÉRIFICATION DONNÉES SAE")
print("=" * 80)

sae_dir = 'data_logiciel/SAE_input/'
if os.path.exists(sae_dir):
    print(f"\nFichiers dans {sae_dir}:")
    for f in os.listdir(sae_dir):
        filepath = os.path.join(sae_dir, f)
        if os.path.isfile(filepath):
            print(f"\n  📄 {f}")
            try:
                df = pd.read_csv(filepath)
                print(f"     Shape: {df.shape}")
                print(f"     Colonnes: {list(df.columns)}")
                if len(df) > 0:
                    print(f"     1ère ligne: {df.iloc[0].to_dict()}")
            except Exception as e:
                print(f"     ❌ Erreur: {str(e)}")

print("\n" + "=" * 80)
print("📊 VÉRIFICATION OSCOUR")
print("=" * 80)

df_oscour = pd.read_csv('data_logiciel/flow_urgences_oscour.csv')
print(f"\nOSCOUR shape: {df_oscour.shape}")
print(f"Classes d'âge: {sorted(df_oscour['classe_age'].unique())}")
print(f"Raisons: {sorted(df_oscour['raison'].unique())}")
print(f"Colonnes: {list(df_oscour.columns)}")
