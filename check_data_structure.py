#!/usr/bin/env python3
import pandas as pd
import os

print("="*80)
print("1️⃣  FICHIER OSCOUR BRUT (sursaud-covid)")
print("="*80)

df_oscour = pd.read_csv('data_logiciel/OSCOUR_input/sursaud-covid-quot-dep-2025-01-01-18h00.csv', sep=';', nrows=100)

print("\n✓ CLASSE D'ÂGE:")
print(f"  Colonne: 'sursaud_cl_age_corona'")
print(f"  Classes: {sorted(df_oscour['sursaud_cl_age_corona'].dropna().unique())}")

print("\n✗ PATHOLOGIES:")
print(f"  Pas de colonne pathologie - juste COVID")

print("\n" + "="*80)
print("2️⃣  FICHIERS CSV OFFICIELS (par pathologie)")
print("="*80)

csv_files = [f for f in os.listdir('CSV/') if f.endswith('.csv')]
print(f"\n✓ PATHOLOGIES DISPONIBLES ({len(csv_files)} fichiers):")
for f in sorted(csv_files):
    pathologie = f.replace('-passages-urgences-et-actes-sos-medecin', '').replace('-region', '').replace('.csv', '').replace('-', ' ').title()
    print(f"  • {pathologie}")

# Vérifier un des fichiers CSV
print("\n✓ EXEMPLE: grippe-passages...")
df_grippe = pd.read_csv('CSV/grippe-passages-urgences-et-actes-sos-medecin_reg.csv')
print(f"  Colonnes: {df_grippe.columns.tolist()}")

age_cols = [c for c in df_grippe.columns if 'age' in c.lower() or 'classe' in c.lower()]
print(f"  Colonnes âge/classe: {age_cols}")

print("\n" + "="*80)
print("📊 RÉSUMÉ")
print("="*80)
print("""
✓ PAR ÂGE:        Oui (fichier OSCOUR brut) - classe d'âge (0,1,2,3...)
✗ PATHOLOGIES:    Fichier OSCOUR = juste COVID
✓ PATHOLOGIES:    Oui (12 fichiers CSV séparés par maladie)
✗ PAR ÂGE+PATHO:  Pas directement (OSCOUR = COVID seulement avec âge)

STRATÉGIE:
  1. Utiliser OSCOUR brut pour COVID par âge (vrais chiffres)
  2. Utiliser fichiers CSV pour autres pathologies (grippe, bronchiolite, etc.)
  3. Dans l'app: regrouper et afficher par pathologie + âge si OSCOUR COVID
""")
