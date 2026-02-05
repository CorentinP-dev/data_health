#!/bin/bash
# Script de lancement de l'outil Pitié-Salpêtrière

echo "🏥 Outil de Gestion Hospitalière - Pitié-Salpêtrière"
echo "=================================================="

# Vérifier l'environnement virtuel
if [ ! -d ".venv" ]; then
    echo "❌ Environnement virtuel non trouvé"
    exit 1
fi

# Activer l'environnement
source .venv/bin/activate

echo ""
echo "📊 Préparation des données..."
python prepare_data.py

echo ""
echo "🚀 Lancement du dashboard..."
echo "   Le dashboard s'ouvrira à: http://localhost:8501"
echo ""
echo "Appuyez sur Ctrl+C pour arrêter l'application"
echo ""

streamlit run app.py
