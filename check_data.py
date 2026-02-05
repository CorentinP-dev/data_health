import pandas as pd
import os

print('📊 DONNÉES DISPONIBLES:\n')

# Urgences par age et pathologie
df1 = pd.read_csv('data_logiciel/urgences_par_age_pathologie.csv')
print(f'urgences_par_age_pathologie.csv:')
print(f'  - Shape: {df1.shape}')
print(f'  - Colonnes: {list(df1.columns)}')
print(f'  - Pathologies ({df1["pathologie"].nunique()}): {df1["pathologie"].unique()[:5]}')
print(f'  - Ages ({df1["classe_age"].nunique()}): {df1["classe_age"].unique()}')
print(f'  - Date range: {df1["date"].min()} à {df1["date"].max()}\n')

# Pitié données quotidiennes
df2 = pd.read_csv('data_logiciel/pitie_donnees_quotidiennes.csv')
print(f'pitie_donnees_quotidiennes.csv:')
print(f'  - Shape: {df2.shape}')
print(f'  - Colonnes: {list(df2.columns)}')
print(f'  - Services ({df2["Discipline"].nunique()}): {df2["Discipline"].unique()}')
print(f'  - Date range: {df2["Date"].min()} à {df2["Date"].max()}')
