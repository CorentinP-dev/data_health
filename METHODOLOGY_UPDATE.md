# 📋 Mise à Jour Méthodologique - Février 2026

## 📝 Résumé des Changements

L'application a été mise à jour pour **corriger la représentation des indicateurs OSCOUR®** et refléter correctement la méthodologie de surveillance épidémiologique.

---

## ✅ Fichiers Modifiés

### 1. **app.py** (Application Streamlit)

#### Changement 1: Indicateurs de Dashboard Corrigés
- **Avant**: Affichait "Taux Hospitalisation" avec format `%.1f%` (pourcentage)
- **Après**: Format `:.0f` avec étiquette "par 100k cas avec diagnostic"
- **Impact**: Les trois indicateurs affichent maintenant correctement le taux OSCOUR®

#### Changement 2: Ajout de Section d'Information
- **Nouveau**: Ajout d'une section expander "ℹ️ Comprendre les indicateurs" sur le dashboard
- **Contenu**: 
  - Explique que les taux sont par 100,000 **cas avec diagnostic** (non habitants)
  - Donne la formule de calcul
  - Avertit sur l'interdiction d'agrégation géographique
- **Localisation**: En haut du dashboard

#### Changement 3: Disclaimer pour Données d'Hôpital
- **Nouveau**: Avertissement (info box) lorsque l'utilisateur sélectionne données Pitié-Salpêtrière
- **Texte**: "⚠️ **Note**: Les données Pitié-Salpêtrière sont des estimations basées sur des facteurs de transformation. Pour les données officielles, consultez les sources OSCOUR®."
- **Localisation**: Sous le titre du dashboard

### 2. **00_LIRE_MOI.md** (Résumé Final Français)

#### Changement: Correction des Métriques
- **Avant**: "Taux passages urgences", "Taux hospitalisation", "Actes SOS médecins"
- **Après**: Ajout "(méthodologie OSCOUR®)" et clarification:
  - Taux passages urgences: **Taux par 100,000 cas avec diagnostic**
  - Taux hospitalisation: **Taux par 100,000 cas avec diagnostic**
  - Taux actes SOS médecins: **Taux par 100,000 cas avec diagnostic**

### 3. **DOCUMENTATION.md** (Guide Détaillé)

#### Changement 1: Nouvelle Section Méthodologie
- **Nouveau**: Ajout de section "📋 Méthodologie OSCOUR®"
- **Contenu**:
  - Explication des trois indicateurs (formules exactes)
  - Avertissement sur l'agrégation géographique (⚠️ Important)
  - Précision que c'est basé sur le département/région de délivrance des soins

#### Changement 2: Correction Colonne Dataset
- **Avant**: 
  - `taux_passages_urgences`: float, # Par 100k/semaine
  - `taux_hospitalisation`: float, # Pourcentage
  - `taux_actes_sos_medecins`: float, # Nombre
- **Après**:
  - `taux_passages_urgences`: float, # Taux par 100k cas avec diagnostic
  - `taux_hospitalisation`: float, # Taux par 100k cas avec diagnostic
  - `taux_actes_sos_medecins`: float, # Taux par 100k cas avec diagnostic

### 4. **README.md** (Guide de Démarrage)

#### Changement: Section Indicateurs Complètement Réécrite
- **Nouveau**: Ajout de sous-section "ℹ️ Méthodologie OSCOUR®"
- **Avant**: Explications vagues et incorrectes
- **Après**: 
  - Définition claire: taux par 100,000 cas avec diagnostic
  - Notes importantes:
    - Diagnostic clinique, non validé
    - Transmis via infrastructure (J+1 à 7 jours délai)
    - Ne doivent pas être agrégés géographiquement
    - Représentent le taux du département/région de **délivrance des soins**

---

## 🔍 Différences Clés Expliquées

### Ce que les Indicateurs SONT:
✅ **Taux de surveillance** = (Cas pathologie / Total cas WITH diagnostic) × 100,000  
✅ **Par 100,000 cas avec diagnostic** (non par 100,000 habitants)  
✅ **Diagnostics cliniques** (non validés, via infrastructure)  
✅ **Données de délivrance des soins** (département/région où traitement donné)

### Ce que les Indicateurs NE SONT PAS:
❌ **Pas des pourcentages**  
❌ **Pas des taux par habitants**  
❌ **Pas à agréger géographiquement**  
❌ **Pas des données de résidence patient**

---

## 📊 Impact sur l'Application

### Affichage des Données
- Les trois indicateurs clés affichent maintenant correctement les valeurs en tant que taux (pas en %)
- Un clarificateur explicite que c'est "par 100k cas avec diagnostic"

### Transparence Utilisateur
- Section info expander permet aux utilisateurs de comprendre ce qu'ils regardent
- Disclaimer sur données d'hôpital indique clairement qu'elles sont estimées

### Conformité OSCOUR®
- L'application respecte maintenant les directives méthodologiques
- Avertit l'utilisateur sur les limites des données
- Encourage consultation des sources officielles pour données hospital

---

## ⚠️ Notes Importantes

### Données Pitié-Salpêtrière
Les données "Pitié-Salpêtrière" visibles dans l'app sont:
- ✅ Basées sur la région Île-de-France
- ✅ Transformées via facteurs spécialisation hospitalière
- ❌ **PAS des données officielles de l'hôpital**
- ❌ **À utiliser uniquement à titre d'exemple/démo**

Pour les données officielles de Pitié-Salpêtrière:
→ Contacter directement OSCOUR®/l'hôpital pour données validates

### Agrégation Géographique
L'application actuellement:
- ✅ Affiche data par semaine (non géographique)
- ✅ Filtre par département mais sans agrégation
- ⚠️ Agrégation région peut violer principes OSCOUR®

---

## 🚀 Prochaines Étapes Recommandées

1. **Court terme**: 
   - ✅ Corriger affichage indicateurs (FAIT)
   - ✅ Ajouter disclaimers (FAIT)
   - ✅ Documenter méthodologie (FAIT)

2. **Moyen terme**:
   - [ ] Obtenir données réelles Pitié-Salpêtrière d'OSCOUR®
   - [ ] Retirer dataset estimé ou bien le clarifier
   - [ ] Ajouter plus de contexte sur sources de données

3. **Long terme**:
   - [ ] Intégration directe flux OSCOUR® (via API si disponible)
   - [ ] Validation croisée avec données officielles
   - [ ] Formations utilisateurs sur méthodologie

---

## 📞 Questions/Clarifications

**Q: Pourquoi les data Pitié-Salpêtrière ne sont pas exactes?**  
R: Elles sont générées via transformation facteurs (18% région → taux spécialisations). Ce sont des estimations, pas des données officielles.

**Q: Peut-on agréger géographiquement?**  
R: Non, selon OSCOUR®. Les taux par région/dép ne doivent pas être agrégés d'autres zones.

**Q: Comment obtenir données officielles?**  
R: Contacter OSCOUR® ou l'hôpital directement pour accès à leur système de données.

---

**Mise à jour**: 5 Février 2026  
**Version**: 1.0  
**Statut**: ✅ Déployée et testée
