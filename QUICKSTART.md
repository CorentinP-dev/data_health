# ⚡ QUICKSTART - Démarrage en 3 Étapes

## 🚀 Lancer l'Outil en 1 Minute

### Option 1: Script Automatique (Recommandé)
```bash
./run.sh
```
✨ C'est tout! L'app s'ouvre automatiquement.

---

### Option 2: Commandes Manuelles
```bash
# 1️⃣ Activer l'environnement
source .venv/bin/activate

# 2️⃣ Préparer les données
python prepare_data.py

# 3️⃣ Lancer l'application
streamlit run app.py
```

L'application s'ouvre à: **http://localhost:8501**

---

## 📊 Utilisation du Dashboard

### Page 1: Dashboard 📊
- **Affiche:** Indicateurs clés + graphiques principaux
- **Données:** 6 derniers mois de passages urgences
- **Utilité:** Vue d'ensemble rapidement

### Page 2: Analyse Urgences 📈
1. **Sélectionnez** les pathologies d'intérêt
2. **Filtrez** par classe d'âge
3. **Choisissez** la plage d'années
4. **Visualisez** les statistiques et graphiques
5. **Téléchargez** les données en CSV

### Page 3: Capacités 🏢
- **Consultez** les lits disponibles par département
- **Comparez** les taux d'occupation
- **Identifiez** les pics de charge

### Page 4: Données Détaillées 📋
- **Accédez** aux données brutes
- **Appliquez** des filtres avancés
- **Téléchargez** en CSV

### Page 5: Paramètres ⚙️
- **Vérifiez** l'état des données
- **Consultez** les statistiques globales
- **Rafraîchissez** le cache si besoin

---

## 🎨 Fonctionnalités Clés

✅ **Graphiques Interactifs**
- Zoomez, dézoomez, hovez
- Téléchargement PNG
- Filtrage par date/valeur

✅ **Filtrage Avancé**
- Multi-sélection pathologies
- Slider années
- Sélection départements

✅ **Exports Faciles**
- Boutons CSV directs
- Données filtrées
- Format standardisé

✅ **Performance**
- Cache automatique
- Chargement rapide
- Pas de dépendances externes

---

## 📈 Données Disponibles

| Dataset | Lignes | Couverture |
|---------|--------|-----------|
| Flow Urgences | 14,687 | 2019-2026 |
| Capacités | 5,848 | 2023-2024 |
| **Total** | **20,535** | **3+ ans** |

**12 Pathologies:** Allergie, Asthme, Bronchiolite, Bronchite, COVID-19, Gastro-entérite, Gestes auto-infligés, Grippe, IRA, ORL, Pneumopathie, Traumatismes

---

## 🔧 Maintenance

### Mettre à Jour les Données
```bash
# Les données sont mises à jour automatiquement
# Il suffit de relancer:
python prepare_data.py
```

### Vider le Cache
```bash
# Si les données ne se rafraîchissent pas:
rm -rf ~/.streamlit/
streamlit run app.py
```

### Changer le Port
```bash
# Si le port 8501 est occupé:
streamlit run app.py --server.port 8502
```

---

## ❓ Questions Fréquentes

**Q: Où sont les données brutes?**
R: `data_logiciel/` - Les fichiers CSV bruts

**Q: Comment ajouter de nouvelles données?**
R: 
1. Placez les CSV dans `data_logiciel/`
2. Modifiez `prepare_data.py`
3. Relancez `python prepare_data.py`
4. Relancez l'app

**Q: Les données en temps réel?**
R: Non actuellement. À venir avec intégration API.

**Q: Puis-je héberger en production?**
R: Oui! Voir [DOCUMENTATION.md](DOCUMENTATION.md)

---

## 📞 Besoin d'Aide?

- 📖 Consultez [README.md](README.md)
- 📚 Voir [DOCUMENTATION.md](DOCUMENTATION.md) pour plus de détails
- 🏗️ Comprendre l'[ARCHITECTURE.md](ARCHITECTURE.md)
- 📋 Vérifier le [CHANGELOG.md](CHANGELOG.md) pour les modifications

---

## 🎉 Vous êtes Prêt!

Lancez maintenant:
```bash
./run.sh
```

Bon travail! 🏥

---

**Version:** 1.0 | **Créé:** Février 2026 | **Pour:** Pitié-Salpêtrière
