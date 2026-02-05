#!/usr/bin/env python3
"""
Génération des données de personnel médical par discipline
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

print("\n" + "="*100)
print("👨‍⚕️ GÉNÉRATION DES DONNÉES PERSONNEL MÉDICAL PITIÉ-SALPÊTRIÈRE")
print("="*100)

# Définir les staffing norms par discipline
# Basé sur les standards de l'AP-HP et les ratios médecins/infirmiers/aides
staffing_norms = {
    'Médecine': {
        'medecins_etp': 15,  # ETP (Équivalents Temps Plein)
        'infirmiers_etp': 45,
        'aides_soignants_etp': 30,
        'autres_etp': 5,
        'lits': 732,
        'description': 'Gériatrie, cardiologie, pneumologie, gastro-entérologie'
    },
    'Chirurgie': {
        'medecins_etp': 12,
        'infirmiers_etp': 35,
        'aides_soignants_etp': 22,
        'autres_etp': 4,
        'lits': 390,
        'description': 'Chirurgie générale, viscérale, thoracique'
    },
    'Psychiatrie (y.c. Toxicomanie et Alcoolisme jusqu\'en 1998)': {
        'medecins_etp': 4,
        'infirmiers_etp': 12,
        'aides_soignants_etp': 8,
        'autres_etp': 2,
        'lits': 86,
        'description': 'Psychiatrie générale'
    },
    'Soins de suite et réadaptation': {
        'medecins_etp': 3,
        'infirmiers_etp': 8,
        'aides_soignants_etp': 6,
        'autres_etp': 1,
        'lits': 75,
        'description': 'Réadaptation post-chirurgicale'
    },
    'Gynéco-Obstétrique': {
        'medecins_etp': 6,
        'infirmiers_etp': 18,
        'aides_soignants_etp': 12,
        'autres_etp': 2,
        'lits': 46,
        'description': 'Maternité et gynécologie'
    }
}

# Calculer les totaux
print("\n📊 STAFFING NORMS (ETP - Équivalents Temps Plein):\n")

total_stats = {
    'medecins_etp': 0,
    'infirmiers_etp': 0,
    'aides_soignants_etp': 0,
    'autres_etp': 0
}

for discipline, stats in staffing_norms.items():
    print(f"\n{discipline}")
    print(f"  Lits: {stats['lits']}")
    print(f"  • Médecins: {stats['medecins_etp']} ETP (1 pour {stats['lits']/stats['medecins_etp']:.1f} lits)")
    print(f"  • Infirmiers: {stats['infirmiers_etp']} ETP (1 pour {stats['lits']/stats['infirmiers_etp']:.1f} lits)")
    print(f"  • Aides-soignants: {stats['aides_soignants_etp']} ETP (1 pour {stats['lits']/stats['aides_soignants_etp']:.1f} lits)")
    print(f"  • Autres (administratif, tech): {stats['autres_etp']} ETP")
    total_staff = stats['medecins_etp'] + stats['infirmiers_etp'] + stats['aides_soignants_etp'] + stats['autres_etp']
    print(f"  ➜ Total: {total_staff} ETP")
    
    total_stats['medecins_etp'] += stats['medecins_etp']
    total_stats['infirmiers_etp'] += stats['infirmiers_etp']
    total_stats['aides_soignants_etp'] += stats['aides_soignants_etp']
    total_stats['autres_etp'] += stats['autres_etp']

# === GÉNÉRER DONNÉES QUOTIDIENNES DE DISPONIBILITÉ ===
print("\n\n" + "="*100)
print("📅 GÉNÉRATION DES DONNÉES DE DISPONIBILITÉ QUOTIDIENNES")
print("="*100)

start_date = datetime(2024, 1, 1)
end_date = datetime(2024, 12, 31)
num_days = (end_date - start_date).days + 1

personnel_data = []

np.random.seed(42)

for discipline, stats in staffing_norms.items():
    print(f"\n  {discipline}")
    
    for day_offset in range(num_days):
        current_date = start_date + timedelta(days=day_offset)
        jour_semaine = current_date.weekday()  # 0=lundi, 6=dimanche
        mois = current_date.month
        
        # Variation de disponibilité (congés, absences, maladies)
        # Week-end: moins de personnel (réduction 15%)
        # Semaine: moins d'absences (réduction 5%)
        
        if jour_semaine >= 5:  # Week-end
            absence_rate = 0.15  # 15% d'absences
        else:  # Semaine
            absence_rate = 0.05  # 5% d'absences
        
        # Ajouter variation aléatoire (± 3%)
        absence_rate = absence_rate + np.random.normal(0, 0.03)
        absence_rate = np.clip(absence_rate, 0, 0.25)  # Max 25%
        
        # Calculer disponibilité
        medecins_dispo = int(stats['medecins_etp'] * (1 - absence_rate))
        infirmiers_dispo = int(stats['infirmiers_etp'] * (1 - absence_rate))
        aides_dispo = int(stats['aides_soignants_etp'] * (1 - absence_rate))
        autres_dispo = int(stats['autres_etp'] * (1 - absence_rate))
        
        # Taux de disponibilité
        medecins_dispo_pct = (medecins_dispo / stats['medecins_etp'] * 100) if stats['medecins_etp'] > 0 else 100
        infirmiers_dispo_pct = (infirmiers_dispo / stats['infirmiers_etp'] * 100) if stats['infirmiers_etp'] > 0 else 100
        aides_dispo_pct = (aides_dispo / stats['aides_soignants_etp'] * 100) if stats['aides_soignants_etp'] > 0 else 100
        
        personnel_data.append({
            'Date': current_date,
            'Jour_semaine': ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche'][jour_semaine],
            'Semaine': current_date.isocalendar()[1],
            'Mois': mois,
            'Discipline': discipline,
            'Medecins_ETP': stats['medecins_etp'],
            'Medecins_disponibles': medecins_dispo,
            'Medecins_dispo_%': round(medecins_dispo_pct, 1),
            'Infirmiers_ETP': stats['infirmiers_etp'],
            'Infirmiers_disponibles': infirmiers_dispo,
            'Infirmiers_dispo_%': round(infirmiers_dispo_pct, 1),
            'Aides_soignants_ETP': stats['aides_soignants_etp'],
            'Aides_disponibles': aides_dispo,
            'Aides_dispo_%': round(aides_dispo_pct, 1),
            'Autres_ETP': stats['autres_etp'],
            'Autres_disponibles': autres_dispo,
            'Taux_global_dispo_%': round((medecins_dispo_pct + infirmiers_dispo_pct + aides_dispo_pct) / 3, 1)
        })
    
    print(f"     ✓ {num_days} jours générés")

# Créer DataFrame
df_personnel = pd.DataFrame(personnel_data)
df_personnel['Date'] = pd.to_datetime(df_personnel['Date'])
df_personnel = df_personnel.sort_values(['Date', 'Discipline']).reset_index(drop=True)

# Sauvegarder
output_path = 'data_logiciel/pitie_personnel_quotidien.csv'
df_personnel.to_csv(output_path, index=False, encoding='utf-8')

print(f"\n✅ Fichier sauvegardé: {output_path}")
print(f"   Dimensions: {len(df_personnel)} lignes × {len(df_personnel.columns)} colonnes")

# === STATISTIQUES ===
print("\n" + "="*100)
print("📊 STATISTIQUES DISPONIBILITÉ PAR DISCIPLINE")
print("="*100)

for discipline in staffing_norms.keys():
    disc_data = df_personnel[df_personnel['Discipline'] == discipline]
    
    print(f"\n{discipline}")
    print(f"  • Médecins: {disc_data['Medecins_dispo_%'].mean():.1f}% dispo (min: {disc_data['Medecins_dispo_%'].min():.1f}%, max: {disc_data['Medecins_dispo_%'].max():.1f}%)")
    print(f"  • Infirmiers: {disc_data['Infirmiers_dispo_%'].mean():.1f}% dispo (min: {disc_data['Infirmiers_dispo_%'].min():.1f}%, max: {disc_data['Infirmiers_dispo_%'].max():.1f}%)")
    print(f"  • Aides-soignants: {disc_data['Aides_dispo_%'].mean():.1f}% dispo (min: {disc_data['Aides_dispo_%'].min():.1f}%, max: {disc_data['Aides_dispo_%'].max():.1f}%)")
    print(f"  • Global: {disc_data['Taux_global_dispo_%'].mean():.1f}%")

# === RÉSUMÉ GLOBAL ===
print("\n" + "="*100)
print("🏥 RÉSUMÉ GLOBAL PERSONNEL PITIÉ-SALPÊTRIÈRE")
print("="*100)

print(f"\n✓ Médecins total: {total_stats['medecins_etp']} ETP")
print(f"✓ Infirmiers total: {total_stats['infirmiers_etp']} ETP")
print(f"✓ Aides-soignants total: {total_stats['aides_soignants_etp']} ETP")
print(f"✓ Autres personnel: {total_stats['autres_etp']} ETP")
print(f"✓ Total personnel: {sum(total_stats.values())} ETP")

print(f"\n✓ Disponibilité moyenne:")
print(f"   - Médecins: {df_personnel['Medecins_dispo_%'].mean():.1f}%")
print(f"   - Infirmiers: {df_personnel['Infirmiers_dispo_%'].mean():.1f}%")
print(f"   - Aides-soignants: {df_personnel['Aides_dispo_%'].mean():.1f}%")
print(f"   - Global: {df_personnel['Taux_global_dispo_%'].mean():.1f}%")

print("\n" + "="*100)
print("✨ DONNÉES PERSONNEL GÉNÉRÉES!")
print("="*100 + "\n")
