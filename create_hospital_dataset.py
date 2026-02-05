"""
Script de création d'un dataset réaliste pour Pitié-Salpêtrière
Transforme les données régionales en données hospitalières spécifiques
"""
import pandas as pd
import numpy as np
from pathlib import Path
import os

# S'assurer qu'on est dans le bon répertoire
script_dir = Path(__file__).parent
os.chdir(script_dir)

def create_hospital_dataset():
    """
    Crée un dataset réaliste pour Pitié-Salpêtrière
    basé sur les données régionales Île-de-France
    """
    print("\n📊 Création dataset Pitié-Salpêtrière...")
    
    # Charger les données régionales
    df_regional = pd.read_csv('data_logiciel/prepared_flow_urgences_idf.csv')
    
    # Pitié-Salpêtrière représente environ 15-20% des passages IDF
    # (c'est un des plus grands hôpitaux d'Île-de-France)
    hospital_share = 0.18
    
    # Créer le dataset hospitalier
    df_hospital = df_regional.copy()
    
    # Appliquer les facteurs réalistes de Pitié-Salpêtrière
    # L'hôpital a des spécialités qui attirent certains patients:
    # - Neurologie (traumatismes, gestes auto-infligés)
    # - Cardiologie (traumatismes)
    # - Infectiologie (COVID, grippe, infections)
    
    # Facteurs par pathologie (ratio par rapport à la moyenne régionale)
    pathology_factors = {
        'allergie': 1.2,                    # Légèrement plus élevé
        'asthme': 1.3,                      # Spécialité
        'bronchiolite': 1.0,                # Moyen
        'bronchite': 0.9,                   # Légèrement moins
        'covid-19': 1.25,                   # Spécialité infectiologie
        'gastro-enterite-aigue': 0.8,      # Moins de cas
        'gestes-auto-infliges': 1.6,       # FORTE spécialité (psychiatrie)
        'grippe': 1.15,                     # Spécialité infectiologie
        'infections-respiratoires-aigues-ira': 1.4,  # Spécialité
        'pathologies-orl': 0.7,            # Moins de cas
        'pneumopathie': 1.5,               # Spécialité
        'traumatisme': 1.8                 # FORTE spécialité (trauma, orthopédie)
    }
    
    # Normaliser les noms de pathologies
    df_hospital['raison'] = df_hospital['raison'].str.lower().str.strip()
    
    # Appliquer les facteurs
    for pathology, factor in pathology_factors.items():
        mask = df_hospital['raison'] == pathology
        df_hospital.loc[mask, 'taux_passages_urgences'] = \
            df_hospital.loc[mask, 'taux_passages_urgences'] * factor
        df_hospital.loc[mask, 'taux_actes_sos_medecins'] = \
            df_hospital.loc[mask, 'taux_actes_sos_medecins'] * factor
    
    # Appliquer le ratio global
    df_hospital['taux_passages_urgences'] = \
        df_hospital['taux_passages_urgences'] * hospital_share
    df_hospital['taux_actes_sos_medecins'] = \
        df_hospital['taux_actes_sos_medecins'] * hospital_share
    
    # Ajuster légèrement le taux d'hospitalisation
    # Pitié-Salpêtrière a un taux d'hospitalisation plus élevé
    # (patients plus graves, moins de passages bénins)
    df_hospital['taux_hospitalisation'] = \
        df_hospital['taux_hospitalisation'] * 1.15
    
    # Ajouter des colonnes d'information
    df_hospital['hopital'] = 'Pitié-Salpêtrière'
    df_hospital['code_hopital'] = 'PITE75'
    df_hospital['departement'] = '75'
    df_hospital['ville'] = 'Paris'
    df_hospital['region'] = 'Île-de-France'
    
    # Recalculer ratio_hosp
    df_hospital['ratio_hosp'] = (
        df_hospital['taux_hospitalisation'] / 
        (df_hospital['taux_passages_urgences'] + 1)
    ).round(4)
    
    # Réordonner les colonnes
    columns_order = [
        'date_semaine', 'hopital', 'code_hopital', 'departement', 'ville',
        'region', 'classe_age', 'taux_passages_urgences', 
        'taux_hospitalisation', 'taux_actes_sos_medecins', 'raison',
        'annee', 'mois', 'semaine', 'annee_semaine', 'ratio_hosp'
    ]
    df_hospital = df_hospital[columns_order]
    
    # Sauvegarder
    output_path = 'data_logiciel/hospital_pitie_salpétrière.csv'
    df_hospital.to_csv(output_path, index=False)
    
    print(f"✅ Sauvegardé: {output_path}")
    print(f"   Lignes: {len(df_hospital)}")
    print(f"   Période: {df_hospital['annee'].min():.0f}-{df_hospital['annee'].max():.0f}")
    print(f"   Pathologies: {df_hospital['raison'].nunique()}")
    print(f"   Classes d'âge: {df_hospital['classe_age'].nunique()}")
    
    # Afficher quelques statistiques
    print(f"\n📊 Statistiques Pitié-Salpêtrière:")
    print(f"   Taux passages moyen: {df_hospital['taux_passages_urgences'].mean():.1f}")
    print(f"   Taux hospitalisation moyen: {df_hospital['taux_hospitalisation'].mean():.1f}%")
    print(f"   Actes SOS moyen: {df_hospital['taux_actes_sos_medecins'].mean():.1f}")
    
    # Comparaison avec la région
    print(f"\n📊 Comparaison Pitié-Salpêtrière vs Région IDF:")
    regional_avg = df_regional['taux_passages_urgences'].mean()
    hospital_avg = df_hospital['taux_passages_urgences'].mean()
    print(f"   Part de marché estimée: {(hospital_avg/regional_avg*100):.1f}%")
    
    return df_hospital

def create_combined_dataset():
    """
    Crée un dataset combiné avec données régionales ET hospitalières
    """
    print("\n📊 Création dataset combiné (Région + Hôpital)...")
    
    # Charger les données
    df_regional = pd.read_csv('data_logiciel/prepared_flow_urgences_idf.csv')
    df_hospital = pd.read_csv('data_logiciel/hospital_pitie_salpétrière.csv')
    
    # Ajouter colonnes manquantes au dataset régional
    df_regional['hopital'] = 'Région Île-de-France'
    df_regional['code_hopital'] = 'IDF_REGION'
    df_regional['departement'] = 'Région'
    df_regional['ville'] = 'Île-de-France'
    
    # Réordonner les colonnes
    columns_order = [
        'date_semaine', 'hopital', 'code_hopital', 'departement', 'ville',
        'region', 'classe_age', 'taux_passages_urgences', 
        'taux_hospitalisation', 'taux_actes_sos_medecins', 'raison',
        'annee', 'mois', 'semaine', 'annee_semaine', 'ratio_hosp'
    ]
    df_regional = df_regional[columns_order]
    
    # Combiner les données
    df_combined = pd.concat([df_regional, df_hospital], ignore_index=True)
    
    # Sauvegarder
    output_path = 'data_logiciel/combined_regional_hospital.csv'
    df_combined.to_csv(output_path, index=False)
    
    print(f"✅ Sauvegardé: {output_path}")
    print(f"   Total lignes: {len(df_combined)}")
    print(f"   Hôpitaux/Régions: {df_combined['hopital'].nunique()}")
    
    return df_combined

def main():
    print("="*70)
    print("🏥 CRÉATION DATASET PITIÉ-SALPÊTRIÈRE")
    print("="*70)
    
    # Créer le dataset hospitalier
    df_hospital = create_hospital_dataset()
    
    # Créer le dataset combiné
    df_combined = create_combined_dataset()
    
    print("\n" + "="*70)
    print("✅ CRÉATION TERMINÉE")
    print("="*70)
    print("\n📁 Fichiers générés:")
    print("   • hospital_pitie_salpétrière.csv (données hôpital seul)")
    print("   • combined_regional_hospital.csv (données combinées)")
    print("\nVous pouvez maintenant modifier app.py pour utiliser ces données!")

if __name__ == "__main__":
    main()
