#!/usr/bin/env python3
"""Script pour nettoyer app.py"""

# Lire le fichier
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Compter les occurrences avant
prévisions_count = content.count('elif page == "🔮 Prévisions')
données_count = content.count('elif page == "📋 Données Détaillées')
données_bad = content.count('elif page == "')

print(f"Avant nettoyage:")
print(f"  Occurrences Prévisions: {prévisions_count}")
print(f"  Occurrences Données: {données_count}")

# Trouver les deux sections PAGE 4: PRÉVISIONS
lines = content.split('\n')
positions = []
for i, line in enumerate(lines):
    if '# ==================== PAGE 4: PRÉVISIONS' in line:
        positions.append(i)
        print(f"  PAGE 4 PRÉVISIONS trouvée à ligne {i+1}")

# Si deux occurrences, supprimer la première (celle qui est mauvaise)
if len(positions) >= 2:
    # Supprimer de la première PAGE 4 jusqu'à PAGE 5 (ou la deuxième PAGE 4)
    start_remove = positions[0]
    end_remove = positions[1]
    
    print(f"\nSuppression des lignes {start_remove+1} à {end_remove}")
    
    new_lines = lines[:start_remove] + lines[end_remove:]
    content = '\n'.join(new_lines)

# Corriger l'emoji corrompu
content = content.replace('elif page == "📋 Données Détaillées":', 'elif page == "📋 Données Détaillées":')

# Écrire
with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✅ Fichier nettoyé!")
