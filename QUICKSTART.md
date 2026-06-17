# DÉMARRAGE RAPIDE - SEGMENTATION CLIENT
## En 5 minutes chrono ⏱️

---

## 📦 ÉTAPE 1: INSTALLATION (2 minutes)

```bash
# 1. Installer les dépendances Python
pip install --break-system-packages pandas numpy scikit-learn matplotlib seaborn openpyxl

# 2. Installer docx pour Node.js
npm install -g docx

# 3. Vérifier l'installation
python3 test_installation.py
```

---

## 🚀 ÉTAPE 2: PRÉPARATION DES DONNÉES (1 minute)

Assurez-vous que votre fichier Excel contient ces colonnes minimum :

✅ **DATE** - Date de transaction (format: JJ/MM/AAAA)
✅ **CUSTOMER NAME** - Nom du client  
✅ **BOOK Number** - Numéro de réservation
✅ **TOTAL Price** - Prix total
✅ **CBM** - Volume en m³

---

## 💻 ÉTAPE 3: CONFIGURATION (30 secondes)

Ouvrez `segment_clients.py` et modifiez ligne 28 :

```python
INPUT_FILE = '/chemin/vers/votre/fichier.xlsx'  # ← Votre fichier ici
```

**OU** passez le chemin en paramètre (voir Étape 4).

---

## ▶️ ÉTAPE 4: EXÉCUTION (1 minute)

### Option A: Tout en une commande (RECOMMANDÉ)

```bash
python3 run_all.py /chemin/vers/votre/fichier.xlsx
```

### Option B: Fichier par défaut

```bash
python3 run_all.py
```

---

## 📊 ÉTAPE 5: RÉSULTATS (30 secondes)

Consultez le dossier `/mnt/user-data/outputs/` :

📄 **Excel:**
- `customer_segmentation_results.xlsx` ← **Principal**
- `segment_summary.xlsx` ← Synthèse
- `business_metrics.xlsx` ← KPIs

📸 **Images:**
- `customer_segmentation_visualizations.png`
- `customer_rfm_analysis.png`
- `customer_pareto_insights.png`

📝 **Rapport:**
- `Rapport_Segmentation_Client.docx` ← **À lire en premier**

---

## 🎯 ACTIONS IMMÉDIATES

Après avoir consulté les résultats :

### 1️⃣ Pour les clients VIP (top 10-15%)
```
→ Assigner un account manager
→ Appeler pour remercier
→ Proposer tarifs préférentiels (5-10%)
```

### 2️⃣ Pour les clients inactifs (25-35%)
```
→ Campagne email de réactivation
→ Offre spéciale 15% de réduction
→ Survey satisfaction
```

### 3️⃣ Pour les clients occasionnels (50-60%)
```
→ Newsletter mensuelle
→ Programme de parrainage
→ Cross-selling services additionnels
```

---

## 🆘 PROBLÈME ?

### Erreur "No module named 'sklearn'"
```bash
pip install --break-system-packages scikit-learn
```

### Erreur "Cannot find module 'docx'"
```bash
npm install -g docx
```

### Les graphiques ne s'affichent pas
```bash
pip install --break-system-packages --force-reinstall matplotlib seaborn
```

---

## 📞 BESOIN D'AIDE ?

1. Consultez `README.md` pour la documentation complète
2. Lancez `python3 test_installation.py` pour diagnostiquer
3. Vérifiez les logs d'erreur dans la console

---

**🎉 C'est tout ! Bonne analyse !**
