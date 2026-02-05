#!/usr/bin/env python3
"""
Générateur de données quotidiennes pour Pitié-Salpêtrière
Simule les hospitalisations jour par jour avec variations réalistes
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

print("\n" + "="*100)
print("🏥 GÉNÉRATION DES DONNÉES QUOTIDIENNES PITIÉ-SALPÊTRIÈRE")
print("="*100)

# Charger les données de base
daily_base = pd.read_csv('data_logiciel/pitie_hospitalisations_par_jour.csv')

# Paramètres
start_date = datetime(2024, 1, 1)
end_date = datetime(2024, 12, 31)
num_days = (end_date - start_date).days + 1

print(f"\n📅 Période: {start_date.date()} à {end_date.date()} ({num_days} jours)")

# Générer les données
data_quotidien = []

np.random.seed(42)  # Pour reproductibilité

for discipline_idx, (_, discipline_row) in enumerate(daily_base.iterrows()):
    discipline = discipline_row['Discipline']
    hosp_par_jour_moyen = discipline_row['Hospitalisations_par_jour']
    duree_sejour = discipline_row['Duree_moyenne_sejour_jours']
    lits_total = int(discipline_row['Lits'])
    
    print(f"\n  {discipline_idx + 1}. {discipline}")
    
    # Initialiser l'occupation au début de l'année
    lits_occupes = int(discipline_row['Lits_occupes_par_jour'])
    
    for day_offset in range(num_days):
        current_date = start_date + timedelta(days=day_offset)
        
        # Variation quotidienne: ± 20% autour de la moyenne
        variation = np.random.normal(1.0, 0.15)
        variation = np.clip(variation, 0.7, 1.3)  # Entre 70% et 130%
        
        # Calculs quotidiens
        entrees = max(0, int(hosp_par_jour_moyen * variation))
        
        # Les sorties dépendent de la durée moyenne et de l'occupation
        # Formule: sorties ≈ (lits_occupes / duree_sejour) + variation
        sorties_theorique = max(0, lits_occupes / duree_sejour)
        variation_sorties = np.random.normal(1.0, 0.2)
        variation_sorties = np.clip(variation_sorties, 0.6, 1.4)
        sorties = int(sorties_theorique * variation_sorties)
        
        # Nouvelle occupation
        lits_occupes = max(0, lits_occupes + entrees - sorties)
        lits_occupes = min(lits_occupes, lits_total)  # Max = total lits
        
        # Taux d'occupation
        taux_occupation = (lits_occupes / lits_total) * 100 if lits_total > 0 else 0
        
        # Lits disponibles
        lits_disponibles = lits_total - lits_occupes
        
        data_quotidien.append({
            'Date': current_date,
            'Jour_semaine': current_date.strftime('%A'),
            'Jour_semaine_fr': ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'][current_date.weekday()],
            'Semaine': current_date.isocalendar()[1],
            'Mois': current_date.month,
            'Discipline': discipline,
            'Lits_total': lits_total,
            'Entrees': entrees,
            'Sorties': sorties,
            'Lits_occupes': lits_occupes,
            'Lits_disponibles': lits_disponibles,
            'Taux_occupation_%': round(taux_occupation, 1),
            'Duree_sejour_moyen_jours': round(duree_sejour, 1)
        })
    
    print(f"     ✓ {num_days} jours générés")

# Créer le DataFrame
df_quotidien = pd.DataFrame(data_quotidien)
df_quotidien['Date'] = pd.to_datetime(df_quotidien['Date'])

# Trier par date et discipline
df_quotidien = df_quotidien.sort_values(['Date', 'Discipline']).reset_index(drop=True)

# Sauvegarder
output_path = 'data_logiciel/pitie_donnees_quotidiennes.csv'
df_quotidien.to_csv(output_path, index=False, encoding='utf-8')

print(f"\n✅ Fichier sauvegardé: {output_path}")
print(f"   Dimensions: {len(df_quotidien)} lignes × {len(df_quotidien.columns)} colonnes")

# === STATISTIQUES ===
print("\n" + "="*100)
print("📊 STATISTIQUES PAR DISCIPLINE")
print("="*100)

summary_stats = df_quotidien.groupby('Discipline').agg({
    'Entrees': ['sum', 'mean', 'min', 'max'],
    'Sorties': ['sum', 'mean', 'min', 'max'],
    'Lits_occupes': ['mean', 'min', 'max'],
    'Taux_occupation_%': ['mean', 'min', 'max']
}).round(1)

for discipline in daily_base['Discipline'].values:
    discipline_data = df_quotidien[df_quotidien['Discipline'] == discipline]
    print(f"\n{discipline}")
    print(f"  • Entrées: {discipline_data['Entrees'].sum()} total, {discipline_data['Entrees'].mean():.1f}/jour")
    print(f"  • Sorties:  {discipline_data['Sorties'].sum()} total, {discipline_data['Sorties'].mean():.1f}/jour")
    print(f"  • Occupation: {discipline_data['Lits_occupes'].mean():.1f} lits/jour (min: {discipline_data['Lits_occupes'].min()}, max: {discipline_data['Lits_occupes'].max()})")
    print(f"  • Taux: {discipline_data['Taux_occupation_%'].mean():.1f}% (min: {discipline_data['Taux_occupation_%'].min():.1f}%, max: {discipline_data['Taux_occupation_%'].max():.1f}%)")

# === RÉSUMÉ GLOBAL ===
print("\n" + "="*100)
print("🏥 RÉSUMÉ GLOBAL PITIÉ-SALPÊTRIÈRE")
print("="*100)

global_stats = df_quotidien.groupby('Date').agg({
    'Entrees': 'sum',
    'Sorties': 'sum',
    'Lits_occupes': 'sum',
    'Lits_total': 'first',
    'Taux_occupation_%': 'mean'
}).reset_index()

print(f"\n✓ Total entrées 2024: {df_quotidien['Entrees'].sum()} ({df_quotidien['Entrees'].mean():.1f}/jour)")
print(f"✓ Total sorties 2024: {df_quotidien['Sorties'].sum()} ({df_quotidien['Sorties'].mean():.1f}/jour)")
print(f"✓ Lits occupés moyen: {df_quotidien['Lits_occupes'].mean():.1f}")
print(f"✓ Taux d'occupation moyen: {df_quotidien['Taux_occupation_%'].mean():.1f}%")
print(f"✓ Jour le plus chargé: {df_quotidien['Taux_occupation_%'].max():.1f}%")
print(f"✓ Jour le moins chargé: {df_quotidien['Taux_occupation_%'].min():.1f}%")

# === DONNÉES RÉSUMÉES QUOTIDIENNES ===
print("\n✅ Sauvegarde des données résumées quotidiennes...")

output_resumé = 'data_logiciel/pitie_donnees_quotidiennes_resumees.csv'
global_stats.to_csv(output_resumé, index=False, encoding='utf-8')
print(f"   {output_resumé}")

print("\n" + "="*100)
print("✨ GÉNÉRATION COMPLÉTÉE!")
print("="*100 + "\n")
