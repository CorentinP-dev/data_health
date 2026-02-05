#!/usr/bin/env python3
"""
🏥 RAPPORT DE SYNTHÈSE - Outil Pitié-Salpêtrière
Affiche les informations principales sur l'outil créé
"""

import os
from pathlib import Path

def print_section(title: str, symbol: str = "="):
    """Afficher une section"""
    print(f"\n{symbol*70}")
    print(f"  {title}")
    print(f"{symbol*70}")

def print_subsection(title: str):
    """Afficher une sous-section"""
    print(f"\n  {title}")
    print("  " + "-"*66)

def check_file(path: str) -> str:
    """Vérifier si un fichier existe"""
    if os.path.exists(path):
        size = os.path.getsize(path)
        if size < 1024:
            return f"✅ ({size}B)"
        elif size < 1024*1024:
            return f"✅ ({size/1024:.1f}KB)"
        else:
            return f"✅ ({size/(1024*1024):.1f}MB)"
    return "❌ Non trouvé"

def main():
    base_path = Path(__file__).parent
    os.chdir(base_path)
    
    print_section("🏥 OUTIL DE GESTION HOSPITALIÈRE - PITIÉ-SALPÊTRIÈRE", "=")
    
    # Fichiers principaux
    print_subsection("📁 Fichiers Principaux")
    files = {
        "app.py": "Application Web (Streamlit)",
        "prepare_data.py": "Script de Préparation des Données",
        "data_analysis.py": "Analyse Exploratoire",
        "requirements.txt": "Dépendances Python",
        "README.md": "Documentation Complète",
        "DOCUMENTATION.md": "Guide Détaillé",
        "run.sh": "Script de Lancement Rapide",
    }
    
    for file, desc in files.items():
        status = check_file(file)
        print(f"  • {file:25} - {desc:40} {status}")
    
    # Configuration Streamlit
    print_subsection("⚙️ Configuration Streamlit")
    status = check_file(".streamlit/config.toml")
    print(f"  • .streamlit/config.toml  - Configuration Streamlit           {status}")
    
    # Données
    print_subsection("📊 Données et Datasets")
    data_files = {
        "data_logiciel/flow_urgences.csv": "Dataset Flow Urgences (Principal)",
        "data_logiciel/prepared_flow_urgences_idf.csv": "Flow Nettoyé (Île-de-France)",
        "data_logiciel/prepared_sae_capacites.csv": "Capacités SAE",
        "data_logiciel/dashboard_summary.csv": "Synthèse Dashboard",
    }
    
    for file, desc in data_files.items():
        status = check_file(file)
        print(f"  • {file:45} {status}")
    
    # Fonctionnalités
    print_section("🎯 FONCTIONNALITÉS", "-")
    
    features = [
        ("📊 Dashboard", "Indicateurs clés, graphiques 6 mois, analyses par âge"),
        ("📈 Analyse Urgences", "Filtres avancés, statistiques détaillées, exports CSV"),
        ("🏢 Capacités", "Suivi lits disponibles, taux occupation, tendances"),
        ("📋 Données Détaillées", "Accès données brutes, filtres, téléchargement"),
        ("⚙️ Paramètres", "État données, stats globales, actions maintenance"),
    ]
    
    for feature, desc in features:
        print(f"  ✓ {feature:25} → {desc}")
    
    # Technologies
    print_section("🔧 TECHNOLOGIES", "-")
    
    tech = [
        ("Framework Web", "Streamlit 1.32.0+"),
        ("Visualisation", "Plotly 5.18.0+ & Altair 5.1.0+"),
        ("Traitement Données", "Pandas 3.0.0+ & NumPy 2.4.2+"),
        ("Python", "3.9+"),
    ]
    
    for tech_type, tech_name in tech:
        print(f"  • {tech_type:20} → {tech_name}")
    
    # Métriques des données
    print_section("📊 MÉTRIQUES DES DONNÉES", "-")
    
    try:
        import pandas as pd
        
        # Flow Urgences
        if os.path.exists("data_logiciel/prepared_flow_urgences_idf.csv"):
            df = pd.read_csv("data_logiciel/prepared_flow_urgences_idf.csv")
            print(f"\n  Flow Urgences:")
            print(f"    • Lignes: {len(df):,}")
            print(f"    • Pathologies: {df['raison'].nunique()}")
            print(f"    • Classes d'âge: {df['classe_age'].nunique()}")
            print(f"    • Période: {df['annee'].min():.0f} - {df['annee'].max():.0f}")
            
        # SAE
        if os.path.exists("data_logiciel/prepared_sae_capacites.csv"):
            df_sae = pd.read_csv("data_logiciel/prepared_sae_capacites.csv")
            print(f"\n  Capacités SAE:")
            print(f"    • Lignes: {len(df_sae):,}")
            print(f"    • Départements: {df_sae['dep'].nunique()}")
    except Exception as e:
        print(f"  ℹ️ Impossible de charger les données ({e})")
    
    # Instructions de démarrage
    print_section("🚀 DÉMARRAGE RAPIDE", "-")
    
    print("""
  1️⃣  Installation des dépendances:
      pip install -r requirements.txt
  
  2️⃣  Préparation des données:
      python prepare_data.py
  
  3️⃣  Lancement du dashboard:
      streamlit run app.py
      
  ✨ L'application s'ouvrira à: http://localhost:8501
  
  Ou en une seule commande:
      ./run.sh
    """)
    
    # Pathologies suivies
    print_section("🏷️ PATHOLOGIES SUIVIES", "-")
    
    pathologies = [
        "Allergie",
        "Asthme",
        "Bronchiolite",
        "Bronchite",
        "COVID-19",
        "Gastro-entérite aiguë",
        "Gestes auto-infligés",
        "Grippe",
        "Infections respiratoires aigues (IRA)",
        "Pathologies ORL",
        "Pneumopathie",
        "Traumatismes"
    ]
    
    for i, path in enumerate(pathologies, 1):
        print(f"  {i:2}. {path}")
    
    # Support et documentation
    print_section("📚 DOCUMENTATION & SUPPORT", "-")
    
    print("""
  📖 Documentation Complète:
     → README.md
     → DOCUMENTATION.md
  
  🔗 Ressources Externes:
     → Streamlit Docs: https://docs.streamlit.io
     → Plotly Docs: https://plotly.com/python/
  
  🐛 Dépannage:
     • "ModuleNotFoundError": pip install -r requirements.txt
     • "FileNotFoundError": python prepare_data.py
     • Port occupé: streamlit run app.py --server.port 8502
     • Problème cache: rm -rf ~/.streamlit/
    """)
    
    # Prochaines étapes
    print_section("📈 PROCHAINES ÉTAPES POSSIBLES", "-")
    
    enhancements = [
        "Intégration API temps réel",
        "Alertes automatiques sur seuils",
        "Prédictions ML",
        "Export PDF/Excel automatisés",
        "Authentification utilisateurs",
        "Multi-langues",
        "Mode mobile responsive",
        "Base de données persistante (PostgreSQL)",
    ]
    
    for i, enh in enumerate(enhancements, 1):
        print(f"  □ {enh}")
    
    # Footer
    print_section("✅ INSTALLATION COMPLÈTE !", "=")
    
    print("""
  🎉 Votre outil de gestion hospitalière est prêt !
  
  Pour démarrer immédiatement:
      ./run.sh
  
  Bon travail ! 🏥
    """)

if __name__ == "__main__":
    main()
