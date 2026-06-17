"""
FICHIER DE CONFIGURATION - EXEMPLE
===================================

Copiez ce fichier et adaptez les valeurs à vos besoins.
"""

# ============================================================================
# CHEMINS DES FICHIERS
# ============================================================================

# Fichier d'entrée - OBLIGATOIRE
INPUT_FILE = '/mnt/user-data/uploads/goods-2026-01-23-3.xlsx'

# Dossier de sortie - Les résultats seront créés ici
OUTPUT_DIR = '/mnt/user-data/outputs/'

# ============================================================================
# PARAMÈTRES DE SEGMENTATION
# ============================================================================

# Nombre de clusters (segments) à créer
# Recommandations:
#   - 3 clusters : Segmentation simple (VIP, Réguliers, Inactifs)
#   - 4-5 clusters : Équilibré (recommandé pour la plupart des cas)
#   - 6-8 clusters : Segmentation détaillée (grandes bases clients)
N_CLUSTERS = 4

# Nombre de quantiles pour le scoring RFM
# Valeurs possibles: 3, 4, ou 5
#   - 3 : Simple (Haut/Moyen/Bas)
#   - 5 : Détaillé (recommandé)
RFM_QUANTILES = 5

# ============================================================================
# SEUILS BUSINESS
# ============================================================================

# Définition d'un "client actif" (en jours)
# Un client ayant commandé dans les X derniers jours est considéré actif
RECENT_DAYS = 7

# Définition d'un "client inactif/à risque" (en jours)
# Un client n'ayant pas commandé depuis X jours est considéré inactif
INACTIVE_DAYS = 15

# ============================================================================
# PARAMÈTRES DE VISUALISATION
# ============================================================================

# Qualité des images PNG
# Valeurs recommandées:
#   - 150 : Qualité moyenne, fichiers légers
#   - 300 : Haute qualité (recommandé)
#   - 600 : Très haute qualité, fichiers lourds
DPI = 300

# Taille des figures (largeur, hauteur en pouces)
FIGSIZE_LARGE = (20, 12)
FIGSIZE_MEDIUM = (18, 10)

# Palette de couleurs pour les graphiques
COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']

# ============================================================================
# PARAMÈTRES AVANCÉS (OPTIONNEL)
# ============================================================================

# Seed aléatoire pour la reproductibilité
# Utilisez la même valeur pour obtenir les mêmes clusters à chaque exécution
RANDOM_STATE = 42

# Nombre d'initialisations pour K-Means
# Plus = meilleurs résultats mais plus lent
N_INIT_KMEANS = 10

# ============================================================================
# COLONNES ATTENDUES DANS LE FICHIER D'ENTRÉE
# ============================================================================

# Colonnes obligatoires (le script échouera si elles sont absentes)
REQUIRED_COLUMNS = [
    'DATE',           # Date de la transaction
    'CUSTOMER NAME',  # Nom du client
    'BOOK Number',    # Numéro de réservation
    'TOTAL Price',    # Prix total
    'CBM'             # Volume en m³
]

# Colonnes recommandées (améliore l'analyse)
RECOMMENDED_COLUMNS = [
    'WEIGHT',         # Poids en kg
    'PIECES',         # Nombre de pièces
    'ITEMS',          # Type de produit
    'LOADING DATE'    # Date de chargement
]

# ============================================================================
# FORMAT DES DATES
# ============================================================================

# Format attendu pour les dates dans le fichier Excel
# Exemples:
#   '%d/%m/%Y' → 23/01/2025
#   '%Y-%m-%d' → 2025-01-23
#   '%m/%d/%Y' → 01/23/2025
DATE_FORMAT = '%d/%m/%Y'

# ============================================================================
# EXEMPLE D'UTILISATION
# ============================================================================

# Après avoir modifié ce fichier selon vos besoins:
#
# 1. Copier les valeurs dans segment_clients.py (classe Config)
#
# 2. OU créer un fichier config.py et l'importer:
#    from config import *
#
# 3. Lancer l'analyse:
#    python3 run_all.py

# ============================================================================
# NOTES IMPORTANTES
# ============================================================================

# ⚠️ CHEMINS DE FICHIERS
# - Utilisez des chemins absolus (commençant par /)
# - Sur Windows, utilisez \\ au lieu de \ (ex: C:\\Users\\...)
#
# ⚠️ NOMBRE DE CLUSTERS
# - Trop peu (2-3) : Segments trop génériques
# - Trop (>8) : Segments trop fragmentés
# - Sweet spot : 4-5 pour la plupart des cas
#
# ⚠️ SEUILS BUSINESS
# - Adaptez selon votre industrie
# - Cargo/Logistique : 7-15 jours typique
# - E-commerce : 30-60 jours typique
# - B2B : 90-180 jours typique
#
# ⚠️ PERFORMANCE
# - Grands fichiers (>50K lignes) : Augmentez la mémoire
# - Beaucoup de clients (>10K) : Envisagez N_CLUSTERS=6-8
# - Analyses fréquentes : Utilisez RANDOM_STATE pour cohérence

"""
