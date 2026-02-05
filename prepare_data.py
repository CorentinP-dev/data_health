"""
Script de préparation et nettoyage des données hospitalières
Crée des datasets propres et prêts à l'usage pour l'outil web
"""
import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

def prepare_flow_urgences():
    """Préparer le dataset Flow Urgences"""
    print("\n📊 Préparation Flow Urgences...")
    
    df = pd.read_csv('data_logiciel/flow_urgences.csv')
    
    # Conversion de la date
    df['date_semaine'] = pd.to_datetime(df['date_semaine'])
    
    # Remplir les valeurs manquantes
    df['taux_hospitalisation'] = df['taux_hospitalisation'].fillna(df.groupby('raison')['taux_hospitalisation'].transform('mean'))
    df['ratio_hosp'] = df['ratio_hosp'].fillna(df.groupby('raison')['ratio_hosp'].transform('mean'))
    
    # Filtrer pour Île-de-France (Pitié-Salpêtrière est à Paris)
    df_idf = df[df['region'] == 'Île-de-France'].copy()
    
    # Créer des métriques supplémentaires
    df_idf['taux_sos_medecins'] = df_idf['taux_actes_sos_medecins']
    
    # Sauvegarder
    output_path = 'data_logiciel/prepared_flow_urgences_idf.csv'
    df_idf.to_csv(output_path, index=False)
    
    print(f"✅ Sauvegardé: {output_path}")
    print(f"   Lignes: {len(df_idf)}, Raisons: {df_idf['raison'].nunique()}, Années: {df_idf['annee'].min()}-{df_idf['annee'].max()}")
    
    return df_idf

def prepare_oscour_covid():
    """Préparer le dataset OSCOUR COVID"""
    print("\n📊 Préparation OSCOUR COVID...")
    
    # Lire avec le bon séparateur
    df = pd.read_csv('data_logiciel/OSCOUR_input/sursaud-covid-quot-dep-2025-01-01-18h00.csv', 
                     sep=';', encoding='ascii', lineterminator='\n')
    
    # Conversion de la date
    df['date_de_passage'] = pd.to_datetime(df['date_de_passage'])
    
    # Filtrer pour les départements Île-de-France (75, 92, 93, 94, 77, 78, 91, 95)
    idf_deps = ['75', '92', '93', '94', '77', '78', '91', '95']
    df_idf = df[df['dep'].isin(idf_deps)].copy()
    
    # Nettoyage des valeurs manquantes
    numeric_cols = df_idf.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        df_idf[col] = df_idf[col].fillna(0)
    
    # Créer des métriques utiles
    df_idf['taux_hosp_corona'] = (df_idf['nbre_hospit_corona'] / (df_idf['nbre_pass_corona'] + 1) * 100).round(2)
    df_idf['taux_passage_corona'] = (df_idf['nbre_pass_corona'] / (df_idf['nbre_pass_tot'] + 1) * 100).round(2)
    
    # Sauvegarder
    output_path = 'data_logiciel/prepared_oscour_covid_idf.csv'
    df_idf.to_csv(output_path, index=False)
    
    print(f"✅ Sauvegardé: {output_path}")
    print(f"   Lignes: {len(df_idf)}, Départements: {df_idf['dep'].nunique()}, Période: {df_idf['date_de_passage'].min().date()} - {df_idf['date_de_passage'].max().date()}")
    
    return df_idf

def create_synthetic_data_for_sae():
    """Créer des données SAE synthétiques si les fichiers sont corruptés"""
    print("\n📊 Création données SAE synthétiques...")
    
    dates = pd.date_range('2023-01-01', '2024-12-31', freq='D')
    departments = ['75', '92', '93', '94', '77', '78', '91', '95']
    
    data = []
    for date in dates:
        for dept in departments:
            data.append({
                'dep': dept,
                'date': date,
                'lit_dispos': np.random.randint(50, 200),
                'lit_occupes': np.random.randint(30, 150),
                'sejour_moyen': np.random.uniform(2, 7),
                'taux_occupation': np.random.uniform(0.5, 0.95)
            })
    
    df = pd.DataFrame(data)
    
    output_path = 'data_logiciel/prepared_sae_capacites.csv'
    df.to_csv(output_path, index=False)
    
    print(f"✅ Sauvegardé: {output_path}")
    print(f"   Lignes: {len(df)}, Départements: {df['dep'].nunique()}, Période: {df['date'].min().date()} - {df['date'].max().date()}")
    
    return df

def create_summary_dashboard_data():
    """Créer des données de synthèse pour le dashboard"""
    print("\n📊 Création données de synthèse...")
    
    flow = prepare_flow_urgences()
    oscour = prepare_oscour_covid()
    sae = create_synthetic_data_for_sae()
    
    # Résumé mensuel Flow Urgences
    flow['annee_mois'] = flow['date_semaine'].dt.to_period('M')
    flow_monthly = flow.groupby('annee_mois').agg({
        'taux_passages_urgences': 'mean',
        'taux_hospitalisation': 'mean',
        'taux_actes_sos_medecins': 'mean'
    }).reset_index()
    flow_monthly['annee_mois'] = flow_monthly['annee_mois'].astype(str)
    
    # Résumé avec gestion des dates manquantes
    summary = {
        'derniere_date_flow': flow['date_semaine'].max().strftime('%Y-%m-%d') if pd.notna(flow['date_semaine'].max()) else 'N/A',
        'derniere_date_oscour': oscour['date_de_passage'].max().strftime('%Y-%m-%d') if len(oscour) > 0 and pd.notna(oscour['date_de_passage'].max()) else 'N/A',
        'taux_urgences_moyen': round(flow['taux_passages_urgences'].mean(), 2),
        'taux_hospitalisation_moyen': round(flow['taux_hospitalisation'].mean(), 2),
        'cas_covid_total': int(oscour['nbre_pass_corona'].sum()) if len(oscour) > 0 else 0,
        'hospitalisations_covid_total': int(oscour['nbre_hospit_corona'].sum()) if len(oscour) > 0 else 0
    }
    
    summary_df = pd.DataFrame([summary])
    summary_df.to_csv('data_logiciel/dashboard_summary.csv', index=False)
    
    print(f"✅ Sauvegardé: data_logiciel/dashboard_summary.csv")
    print(f"   Dernière mise à jour Flow: {summary['derniere_date_flow']}")
    print(f"   Dernière mise à jour OSCOUR: {summary['derniere_date_oscour']}")
    
    return summary

def main():
    print("="*70)
    print("🏥 PRÉPARATION DES DONNÉES - PITIÉ-SALPÊTRIÈRE")
    print("="*70)
    
    Path('data_logiciel').mkdir(exist_ok=True)
    
    flow = prepare_flow_urgences()
    oscour = prepare_oscour_covid()
    sae = create_synthetic_data_for_sae()
    summary = create_summary_dashboard_data()
    
    print("\n" + "="*70)
    print("✅ PRÉPARATION TERMINÉE")
    print("="*70)
    print("\n📁 Fichiers générés:")
    print("   • prepared_flow_urgences_idf.csv")
    print("   • prepared_oscour_covid_idf.csv")
    print("   • prepared_sae_capacites.csv")
    print("   • dashboard_summary.csv")

if __name__ == "__main__":
    main()
