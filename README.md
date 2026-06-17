# SEGMENTATION CLIENT - CARGO COMPANY
## Documentation Complète v2.0

> **Segmentation client RFM + K-Means** pour entreprises de cargo/logistique :
> identifie les segments (VIP, réguliers, occasionnels, inactifs), calcule les
> scores RFM, et génère rapports Excel + visualisations + rapport Word.

---

## 🚀 DÉMO RAPIDE (données synthétiques)

Aucune donnée réelle n'est incluse dans ce dépôt. Un générateur produit un jeu
de données **entièrement synthétique** reproduisant la structure d'un export
cargo, pour tester le pipeline de bout en bout :

```bash
python -m venv .venv && source .venv/bin/activate
pip install pandas numpy scikit-learn matplotlib seaborn openpyxl

# 1. générer ~1900 transactions fictives (250 clients, 4 profils)
python generate_demo_data.py

# 2. lancer la segmentation sur la démo
python segment_clients.py demo_data.xlsx
# → résultats dans outputs/ (Excel de segments + métriques business)
```

Pour vos propres données, passez votre fichier Excel en argument
(`python segment_clients.py mon_fichier.xlsx`) — voir [Configuration](#configuration)
pour les colonnes attendues.

---

## 📋 TABLE DES MATIÈRES

1. [Vue d'ensemble](#vue-densemble)
2. [Installation](#installation)
3. [Structure des fichiers](#structure-des-fichiers)
4. [Utilisation](#utilisation)
5. [Configuration](#configuration)
6. [Détails techniques](#détails-techniques)
7. [Interprétation des résultats](#interprétation-des-résultats)
8. [FAQ](#faq)

---

## 🎯 VUE D'ENSEMBLE

Ce projet fournit une **solution complète de segmentation client** pour les entreprises de cargo/logistique. Il analyse les transactions historiques pour :

- ✅ Identifier les différents segments de clients
- ✅ Calculer les scores RFM (Recency, Frequency, Monetary)
- ✅ Générer des visualisations détaillées
- ✅ Produire un rapport exécutif avec recommandations

### Résultats Attendus

**3 Fichiers Excel:**
- `customer_segmentation_results.xlsx` - Détails de tous les clients
- `segment_summary.xlsx` - Synthèse par segment
- `business_metrics.xlsx` - KPIs globaux

**3 Visualisations PNG:**
- `customer_segmentation_visualizations.png` - Distribution et revenus
- `customer_rfm_analysis.png` - Analyse RFM détaillée
- `customer_pareto_insights.png` - Principe de Pareto

**1 Rapport Word:**
- `Rapport_Segmentation_Client.docx` - Rapport exécutif complet

---

## 🚀 INSTALLATION

### Prérequis

```bash
# Python 3.8+
python3 --version

# Node.js 14+
node --version

# npm
npm --version
```

### Installation des dépendances

```bash
# Bibliothèques Python
pip install --break-system-packages pandas numpy scikit-learn matplotlib seaborn openpyxl

# Bibliothèque Node.js pour Word
npm install -g docx
```

---

## 📁 STRUCTURE DES FICHIERS

```
projet-segmentation/
│
├── segment_clients.py          # Script principal d'analyse
├── visualize_segments.py       # Création des graphiques
├── generate_report.js          # Génération du rapport Word
├── run_all.py                  # Pipeline complet (tout-en-un)
├── README.md                   # Cette documentation
│
└── outputs/                    # Dossier de sortie (créé automatiquement)
    ├── customer_segmentation_results.xlsx
    ├── segment_summary.xlsx
    ├── business_metrics.xlsx
    ├── customer_segmentation_visualizations.png
    ├── customer_rfm_analysis.png
    ├── customer_pareto_insights.png
    └── Rapport_Segmentation_Client.docx
```

---

## 💻 UTILISATION

### Option 1: Pipeline Complet (RECOMMANDÉ)

Exécute tout le processus en une seule commande :

```bash
# Avec le fichier par défaut
python3 run_all.py

# Avec votre fichier
python3 run_all.py /chemin/vers/votre/fichier.xlsx
```

### Option 2: Étape par Étape

Si vous préférez exécuter chaque étape séparément :

```bash
# 1. Segmentation et analyse
python3 segment_clients.py

# 2. Visualisations
python3 visualize_segments.py

# 3. Rapport Word
node generate_report.js
```

### Option 3: Seulement certaines parties

```bash
# Seulement l'analyse (sans visualisations ni rapport)
python3 segment_clients.py

# Seulement les visualisations (nécessite les résultats Excel)
python3 visualize_segments.py

# Seulement le rapport Word (nécessite les résultats Excel)
node generate_report.js
```

---

## ⚙️ CONFIGURATION

### Modifier les paramètres

Ouvrez `segment_clients.py` et modifiez la classe `Config` :

```python
class Config:
    # FICHIERS
    INPUT_FILE = '/chemin/vers/votre/fichier.xlsx'  # Votre fichier
    OUTPUT_DIR = '/mnt/user-data/outputs/'          # Dossier de sortie
    
    # SEGMENTATION
    N_CLUSTERS = 4          # Nombre de segments (3-6 recommandé)
    RFM_QUANTILES = 5       # Quantiles RFM (3, 4 ou 5)
    
    # SEUILS BUSINESS
    RECENT_DAYS = 7         # Définition "client actif"
    INACTIVE_DAYS = 15      # Définition "client inactif"
    
    # VISUALISATIONS
    DPI = 300               # Qualité des images (300 = haute qualité)
```

### Format des données attendu

Votre fichier Excel doit contenir ces colonnes :

| Colonne | Type | Description | Obligatoire |
|---------|------|-------------|-------------|
| DATE | Date | Date de la transaction | ✅ Oui |
| CUSTOMER NAME | Texte | Nom du client | ✅ Oui |
| BOOK Number | Texte | Numéro de réservation | ✅ Oui |
| TOTAL Price | Nombre | Prix total | ✅ Oui |
| CBM | Nombre | Volume en m³ | ✅ Oui |
| WEIGHT | Nombre | Poids en kg | Recommandé |
| PIECES | Nombre | Nombre de pièces | Recommandé |
| ITEMS | Texte | Type de produit | Recommandé |

---

## 🔬 DÉTAILS TECHNIQUES

### Algorithme de Segmentation

**K-Means Clustering** avec 6 features :
1. **FREQUENCY**: Nombre de commandes
2. **MONETARY_TOTAL**: Revenu total généré
3. **RECENCY**: Jours depuis dernière commande
4. **CBM_TOTAL**: Volume total expédié
5. **PRODUCT_DIVERSITY**: Variété de produits
6. **ORDER_RATE**: Taux de commande (fréquence/tenure)

### Scoring RFM

**Recency (R)**: 
- Score 5 = Commande très récente (< X jours)
- Score 1 = Commande ancienne (> Y jours)

**Frequency (F)**:
- Score 5 = Client très fréquent (top 20%)
- Score 1 = Client occasionnel (bottom 20%)

**Monetary (M)**:
- Score 5 = Gros dépensier (top 20%)
- Score 1 = Petit dépensier (bottom 20%)

**Score combiné**: RFM de "555" = Meilleur client possible

### Segments Typiques

| Segment | Description | Caractéristiques | % Clients | % Revenu |
|---------|-------------|------------------|-----------|----------|
| VIP - High Volume | Meilleurs clients | R=5, F=5, M=5 | 10-15% | 40-60% |
| Occasional Customers | Clients réguliers | R=4-5, F=2-3, M=2-3 | 50-60% | 30-40% |
| At Risk / Inactive | Clients perdus | R=1-2, F=*, M=* | 25-35% | 10-20% |

---

## 📊 INTERPRÉTATION DES RÉSULTATS

### Fichier Excel Principal

**customer_segmentation_results.xlsx** contient :

```
Client               | Nom du client
Nb_Commandes        | Nombre de commandes
Revenu_Total        | Revenu total généré
Revenu_Moyen        | Revenu moyen par commande
Volume_Total_CBM    | Volume total en m³
Jours_Derniere_Commande | Récence en jours
Duree_Relation_Jours    | Ancienneté en jours
Diversite_Produits      | Nombre de produits différents
Score_RFM               | Score RFM combiné (ex: "555")
Score_RFM_Numerique     | Score numérique (3-15)
Segment_RFM             | Catégorie RFM (ex: "VIP Champions")
Cluster_ID              | ID du cluster (0-3)
Segment_Nom             | Nom du segment
```

### Utiliser les résultats

**Pour l'équipe commerciale:**
1. Filtrer par `Segment_Nom = "VIP - High Volume"`
2. Assigner un account manager à chaque VIP
3. Appeler chaque client VIP pour renforcer la relation

**Pour le marketing:**
1. Filtrer par `Segment_Nom = "At Risk / Inactive"`
2. Créer une campagne de réactivation ciblée
3. Proposer une offre spéciale (15% de réduction)

**Pour la direction:**
1. Consulter `segment_summary.xlsx`
2. Analyser la contribution de chaque segment
3. Définir les objectifs par segment

### Métriques Clés

**Taux de rétention** = (Clients actifs / Total clients) × 100
- Objectif: > 60%

**Principe de Pareto** = % de revenu des top 20%
- Typiquement: 60-80%

**Lifetime Value (LTV)** = Revenu_Total / Duree_Relation_Jours × 365
- Pour estimer la valeur annuelle

---

## ❓ FAQ

### Q1: Combien de données historiques faut-il ?

**R:** Au minimum 3 mois pour une analyse fiable. Idéal : 1-2 ans.

### Q2: Que faire si j'ai plus de 10,000 clients ?

**R:** Le script fonctionne bien jusqu'à 50,000 clients. Au-delà :
- Augmenter `N_CLUSTERS` à 6-8
- Filtrer les clients inactifs > 1 an
- Exécuter sur une machine plus puissante

### Q3: Puis-je changer le nombre de segments ?

**R:** Oui ! Modifiez `N_CLUSTERS` dans `Config`. Recommandations :
- 3 clusters = Simple (VIP, Réguliers, Inactifs)
- 4-5 clusters = Équilibré (recommandé)
- 6-8 clusters = Détaillé (grandes bases)

### Q4: Comment interpréter un score RFM de "353" ?

**R:** 
- R=3 : Récence moyenne (ni récent ni ancien)
- F=5 : Très fréquent (excellent !)
- M=3 : Dépenses moyennes

→ Client fidèle mais panier moyen → **Opportunité d'upselling**

### Q5: Les visualisations ne se créent pas ?

**R:** Vérifiez :
```bash
python3 -c "import matplotlib; print(matplotlib.__version__)"
python3 -c "import seaborn; print(seaborn.__version__)"
```

Si erreur, réinstallez :
```bash
pip install --break-system-packages --force-reinstall matplotlib seaborn
```

### Q6: Le rapport Word est vide ou corrompu ?

**R:** Vérifiez l'installation de docx :
```bash
npm list -g docx
```

Si absent :
```bash
npm install -g docx
```

### Q7: Puis-je utiliser un fichier CSV au lieu d'Excel ?

**R:** Oui ! Modifiez dans `segment_clients.py` :

```python
# Remplacer
df = pd.read_excel(filepath)

# Par
df = pd.read_csv(filepath)
```

### Q8: Comment automatiser l'analyse mensuelle ?

**R:** Créez un cron job :

```bash
# Éditer crontab
crontab -e

# Ajouter (exécution le 1er de chaque mois à 2h du matin)
0 2 1 * * cd /chemin/projet && python3 run_all.py /chemin/data/transactions_mois.xlsx
```

---

## 🆘 SUPPORT

### Logs et Debugging

Activer le mode verbose :
```python
# Dans segment_clients.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Problèmes Courants

**Erreur "No module named 'sklearn'"**
```bash
pip install --break-system-packages scikit-learn
```

**Erreur "Cannot find module 'docx'"**
```bash
npm install -g docx
```

**Erreur "Memory error"**
```bash
# Réduire la taille des visualisations
# Dans visualize_segments.py, modifier:
DPI = 150  # au lieu de 300
```

---

## 📝 CHANGELOG

### Version 2.0 (Actuelle)
- ✅ Pipeline tout-en-un
- ✅ Support de données multi-années
- ✅ Amélioration du scoring RFM
- ✅ Nouvelles visualisations Pareto
- ✅ Rapport Word automatique

### Version 1.0
- Segmentation basique
- Visualisations simples
- Export Excel

---

## 📄 LICENCE

Propriétaire - Usage interne uniquement

---

## 👨‍💻 AUTEUR

Analyse ML Cargo - Février 2025

Pour questions ou support: [votre email]

---

**Bon courage avec votre segmentation client ! 🚀**
