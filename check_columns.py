import pandas as pd

# Vérifier pm_01_24
pm = pd.read_csv('data_logiciel/SAE_input/pm_01_24.csv', sep=';', encoding='latin-1', low_memory=False)
print("pm_01_24.csv - Colonnes:")
print(pm.columns.tolist())

# Vérifier pnm_01_24
pnm = pd.read_csv('data_logiciel/SAE_input/pnm_01_24.csv', sep=';', encoding='latin-1', low_memory=False)
print("\npnm_01_24.csv - Colonnes:")
print(pnm.columns.tolist())
