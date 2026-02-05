#!/usr/bin/env python3
"""
✅ Script de vérification complète de l'installation
Pitié-Salpêtrière - Outil de Gestion Hospitalière
"""

import sys
import os
from pathlib import Path

def check_mark(condition: bool) -> str:
    return "✅" if condition else "❌"

def print_section(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")

def main():
    print("\n")
    print("╔" + "═"*58 + "╗")
    print("║" + "  🏥 VÉRIFICATION INSTALLATION - PITIÉ-SALPÊTRIÈRE".ljust(59) + "║")
    print("╚" + "═"*58 + "╝")
    
    all_ok = True
    
    # Vérification Python
    print_section("🐍 Python")
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    py_ok = sys.version_info >= (3, 9)
    print(f"  {check_mark(py_ok)} Python: {python_version}")
    all_ok = all_ok and py_ok
    
    # Vérification Fichiers Principaux
    print_section("📁 Fichiers Principaux")
    files_to_check = {
        "app.py": "Application Web Streamlit",
        "prepare_data.py": "Script Préparation Données",
        "requirements.txt": "Dépendances Python",
        "run.sh": "Script Lancement Rapide",
        ".streamlit/config.toml": "Configuration Streamlit",
    }
    
    for file, desc in files_to_check.items():
        exists = os.path.exists(file)
        size = os.path.getsize(file) if exists else 0
        size_str = f"({size/1024:.1f}KB)" if size > 0 else ""
        print(f"  {check_mark(exists)} {file:30} {desc:25} {size_str}")
        all_ok = all_ok and exists
    
    # Vérification Données
    print_section("📊 Données")
    data_files = {
        "data_logiciel/flow_urgences.csv": "Flow Urgences (Source)",
        "data_logiciel/prepared_flow_urgences_idf.csv": "Flow Urgences (Préparé)",
        "data_logiciel/prepared_sae_capacites.csv": "Capacités (Préparé)",
    }
    
    for file, desc in data_files.items():
        exists = os.path.exists(file)
        size = os.path.getsize(file) if exists else 0
        if size < 1024*1024:
            size_str = f"({size/1024:.1f}KB)"
        else:
            size_str = f"({size/(1024*1024):.1f}MB)"
        print(f"  {check_mark(exists)} {file:45} {size_str}")
        all_ok = all_ok and exists
    
    # Vérification Documentation
    print_section("📚 Documentation")
    docs = {
        "README.md": "Guide Démarrage",
        "DOCUMENTATION.md": "Guide Détaillé",
        "ARCHITECTURE.md": "Architecture",
        "QUICKSTART.md": "Démarrage Rapide",
        "CHANGELOG.md": "Historique Changements",
    }
    
    for file, desc in docs.items():
        exists = os.path.exists(file)
        print(f"  {check_mark(exists)} {file:25} - {desc}")
        all_ok = all_ok and exists
    
    # Vérification Modules Python
    print_section("📦 Modules Python")
    modules = {
        "streamlit": "Framework Web",
        "plotly": "Graphiques Interactifs",
        "pandas": "Traitement Données",
        "numpy": "Calculs Numériques",
    }
    
    for module, desc in modules.items():
        try:
            __import__(module)
            installed = True
            mod = sys.modules[module]
            version = getattr(mod, '__version__', 'N/A')
            print(f"  {check_mark(True)} {module:15} v{version:10} - {desc}")
        except ImportError:
            print(f"  {check_mark(False)} {module:15} NOT INSTALLED - {desc}")
            all_ok = False
    
    # Résumé Final
    print_section("📋 RÉSUMÉ")
    
    if all_ok:
        print("""
  ✅ TOUS LES CONTRÔLES SONT PASSÉS!
  
  Vous pouvez maintenant lancer l'application:
  
      ./run.sh
  
  ou
  
      streamlit run app.py
  
  L'application s'ouvrira à: http://localhost:8501
        """)
    else:
        print("""
  ❌ CERTAINS CONTRÔLES ONT ÉCHOUÉ
  
  Veuillez:
  1. Installer les dépendances:
     pip install -r requirements.txt
  
  2. Préparer les données:
     python prepare_data.py
  
  3. Relancer la vérification:
     python check_install.py
        """)
    
    # Infos supplémentaires
    print_section("ℹ️ INFORMATION")
    
    try:
        import pandas as pd
        if os.path.exists("data_logiciel/prepared_flow_urgences_idf.csv"):
            df = pd.read_csv("data_logiciel/prepared_flow_urgences_idf.csv")
            print(f"""
  Dataset Principal:
  • Lignes: {len(df):,}
  • Pathologies: {df['raison'].nunique()}
  • Années: {int(df['annee'].min())} - {int(df['annee'].max())}
  • Région: Île-de-France
  • Classes d'âge: {df['classe_age'].nunique()}
            """)
    except Exception as e:
        print(f"  Impossible de charger les infos: {e}")
    
    print("\n" + "═"*60 + "\n")
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    exit(main())
