"""
Créer dataset Pitié avec répartition par pathologie et classe d'âge
Base: pitie_donnees_quotidiennes (Entrees par jour et service)
Répartition: Proportions depuis flow_urgences_oscour
"""

import pandas as pd
import numpy as np

print("\n" + "=" * 80)
print("🏗️  CONSTRUCTION DATASET PITIÉ AVEC PATHOLOGIES & ÂGES")
print("=" * 80)

# ============================================================================
# 1. CHARGER DONNÉES DE BASE
# ============================================================================
print("\n1️⃣  Charger données base")

pitie = pd.read_csv('data_logiciel/pitie_donnees_quotidiennes.csv')
pitie['Date'] = pd.to_datetime(pitie['Date'])

# Nettoyer les disciplines
pitie['Discipline'] = pitie['Discipline'].str.replace(r'\s*\([^)]*\)', '', regex=True)

print(f"   ✓ Pitié: {pitie.shape[0]} lignes")
print(f"   Services: {pitie['Discipline'].unique()}")
print(f"   Date range: {pitie['Date'].min()} à {pitie['Date'].max()}")

# ============================================================================
# 2. CHARGER PROPORTIONS DEPUIS FLOW_URGENCES
# ============================================================================
print("\n2️⃣  Calculer proportions pathologies & âges")

flow = pd.read_csv('data_logiciel/flow_urgences_oscour.csv')
flow['date_semaine'] = pd.to_datetime(flow['date_semaine'])

# Calculer proportions moyennes par pathologie et âge
pathologie_proportions = flow.groupby('raison')['taux_passages_urgences'].mean()
pathologie_proportions = pathologie_proportions / pathologie_proportions.sum()

age_proportions = flow.groupby('classe_age')['taux_passages_urgences'].mean()
age_proportions = age_proportions / age_proportions.sum()

print(f"   ✓ Pathologies: {len(pathologie_proportions)}")
for p, prop in pathologie_proportions.head(3).items():
    print(f"     • {p}: {prop:.2%}")

print(f"   ✓ Classes d'âge: {len(age_proportions)}")
for a, prop in age_proportions.items():
    print(f"     • {a}: {prop:.2%}")

# ============================================================================
# 3. CRÉER MATRICE PATHOLOGIE × ÂGE
# ============================================================================
print("\n3️⃣  Créer répartition pathologie × âge")

# Proportions jointes (indépendantes)
patho_age_props = {}
for patho in pathologie_proportions.index:
    for age in age_proportions.index:
        patho_age_props[(patho, age)] = pathologie_proportions[patho] * age_proportions[age]

print(f"   ✓ Combinations: {len(patho_age_props)}")

# ============================================================================
# 4. VENTILER LES ENTRÉES
# ============================================================================
print("\n4️⃣  Ventiler les entrées par pathologie et âge")

result_list = []

for idx, row in pitie.iterrows():
    date = row['Date']
    service = row['Discipline']
    entrees = row['Entrees']
    
    # Ventiler les entrées pour chaque combination patho×âge
    for (patho, age), proportion in patho_age_props.items():
        entrees_ventilees = entrees * proportion
        
        result_list.append({
            'Date': date,
            'Jour_semaine_fr': row['Jour_semaine_fr'],
            'Semaine': row['Semaine'],
            'Mois': row['Mois'],
            'Service': service,
            'Pathologie': patho,
            'Classe_age': age,
            'Entrees': entrees_ventilees,
            'Sorties': row['Sorties'] * proportion,
            'Lits_occupes': row['Lits_occupes'] * proportion,
            'Lits_disponibles': row['Lits_disponibles'] * proportion,
            'Taux_occupation_%': row['Taux_occupation_%'],  # Garde le taux original
            'Duree_sejour_moyen_jours': row['Duree_sejour_moyen_jours']
        })

result = pd.DataFrame(result_list)
print(f"   ✓ Total lignes: {len(result):,}")

# ============================================================================
# 5. SAUVEGARDER
# ============================================================================
print("\n5️⃣  Sauvegarder dataset")

output_path = 'data_logiciel/pitie_entrees_par_date_service_pathologie_age.csv'
result.to_csv(output_path, index=False)

print(f"   ✓ Fichier: {output_path}")
print(f"   Shape: {result.shape[0]:,} lignes × {result.shape[1]} colonnes")

# ============================================================================
# RÉSUMÉ
# ============================================================================
print("\n" + "=" * 80)
print("📊 RÉSUMÉ")
print("=" * 80)

print(f"\n✓ Services ({result['Service'].nunique()}):")
for s in sorted(result['Service'].unique()):
    count = len(result[result['Service'] == s])
    entrees = result[result['Service'] == s]['Entrees'].sum()
    print(f"  • {s:35} | {count:8,} lignes | {entrees:12,.0f} entrées")

print(f"\n✓ Pathologies ({result['Pathologie'].nunique()}):")
for p in sorted(result['Pathologie'].unique())[:5]:
    entrees = result[result['Pathologie'] == p]['Entrees'].sum()
    print(f"  • {p:35} | {entrees:12,.0f} entrées")
print(f"  ... et {result['Pathologie'].nunique() - 5} autres")

print(f"\n✓ Classes d'âge ({result['Classe_age'].nunique()}):")
for a in sorted(result['Classe_age'].unique()):
    entrees = result[result['Classe_age'] == a]['Entrees'].sum()
    print(f"  • {a:20} | {entrees:12,.0f} entrées")

print(f"\n✓ Plage de dates:")
print(f"  De {result['Date'].min().date()} à {result['Date'].max().date()}")

print(f"\n✓ Statistiques:")
print(f"  Total entrées: {result['Entrees'].sum():,.0f}")
print(f"  Entrées moy/jour: {result.groupby('Date')['Entrees'].sum().mean():,.0f}")

print("\n✅ DATASET CONSTRUIT AVEC SUCCÈS!\n")
