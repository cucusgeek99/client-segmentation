"""
SEGMENTATION CLIENT - ANALYSE COMPLÈTE
======================================
Version: 2.0 - Production Ready
Pour: Données cargo sur plusieurs années

Auteur: Analyse ML Cargo
Date: Février 2025
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from datetime import datetime
import warnings
import sys
import os

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Configuration centralisée"""
    
    # Chemins des fichiers
    INPUT_FILE = 'goods-2026-02-14.xlsx'  # À MODIFIER
    OUTPUT_DIR = 'outputs/'
    
    # Paramètres de segmentation
    N_CLUSTERS = 4  # Nombre de segments (ajustable)
    RFM_QUANTILES = 5  # Nombre de quantiles pour RFM (1-5)
    
    # Seuils business
    RECENT_DAYS = 7  # Définition de "client actif"
    INACTIVE_DAYS = 15  # Définition de "client inactif"
    
    # Visualisations
    FIGSIZE_LARGE = (20, 12)
    FIGSIZE_MEDIUM = (18, 10)
    DPI = 300
    
    # Couleurs
    COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']

config = Config()

# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def ensure_output_dir():
    """Créer le dossier de sortie s'il n'existe pas"""
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    print(f"✓ Dossier de sortie: {config.OUTPUT_DIR}")

def load_data(filepath):
    """
    Charger et préparer les données
    
    Args:
        filepath: Chemin vers le fichier Excel
        
    Returns:
        DataFrame pandas nettoyé
    """
    print("\n" + "="*80)
    print("CHARGEMENT DES DONNÉES")
    print("="*80)
    
    try:
        df = pd.read_excel(filepath)
        print(f"✓ Données chargées: {df.shape[0]} transactions, {df.shape[1]} colonnes")
        
        # Conversion des dates
        df['DATE'] = pd.to_datetime(df['DATE'], format='%d/%m/%Y', errors='coerce')
        df['LOADING DATE'] = pd.to_datetime(df['LOADING DATE'], format='%d/%m/%Y', errors='coerce')
        
        # Nettoyage des noms
        df['CUSTOMER NAME'] = df['CUSTOMER NAME'].fillna('UNKNOWN')
        df['CUSTOMER NAME'] = df['CUSTOMER NAME'].str.strip().str.upper()
        
        # Statistiques de base
        print(f"\nPériode: {df['DATE'].min().date()} au {df['DATE'].max().date()}")
        print(f"Durée: {(df['DATE'].max() - df['DATE'].min()).days} jours")
        print(f"Clients uniques: {df['CUSTOMER NAME'].nunique()}")
        
        return df
        
    except Exception as e:
        print(f"❌ Erreur lors du chargement: {e}")
        sys.exit(1)

def create_customer_features(df, reference_date=None):
    """
    Créer les features pour chaque client
    
    Args:
        df: DataFrame des transactions
        reference_date: Date de référence (par défaut: dernière date)
        
    Returns:
        DataFrame avec features client
    """
    print("\n" + "="*80)
    print("FEATURE ENGINEERING")
    print("="*80)
    
    if reference_date is None:
        reference_date = df['DATE'].max()
    
    print(f"Date de référence: {reference_date.date()}")
    
    # Agréger par client
    customer_features = df.groupby('CUSTOMER NAME').agg({
        'BOOK Number': 'count',
        'TOTAL Price': ['sum', 'mean', 'std'],
        'CBM': ['sum', 'mean'],
        'WEIGHT': ['sum', 'mean'],
        'PIECES': 'sum',
        'DATE': ['min', 'max'],
        'ITEMS': lambda x: x.nunique()
    }).reset_index()
    
    # Renommer colonnes
    customer_features.columns = [
        'CUSTOMER_NAME', 'FREQUENCY', 
        'MONETARY_TOTAL', 'MONETARY_AVG', 'MONETARY_STD',
        'CBM_TOTAL', 'CBM_AVG', 
        'WEIGHT_TOTAL', 'WEIGHT_AVG',
        'PIECES_TOTAL', 'FIRST_ORDER', 'LAST_ORDER', 'PRODUCT_DIVERSITY'
    ]
    
    # Features temporelles
    customer_features['RECENCY'] = (reference_date - customer_features['LAST_ORDER']).dt.days
    customer_features['TENURE'] = (customer_features['LAST_ORDER'] - customer_features['FIRST_ORDER']).dt.days
    customer_features['ORDER_RATE'] = customer_features.apply(
        lambda x: x['FREQUENCY'] / max(x['TENURE'], 1), axis=1
    )
    
    # Features dérivées
    customer_features['AVG_WEIGHT_PER_CBM'] = customer_features['WEIGHT_TOTAL'] / customer_features['CBM_TOTAL'].replace(0, 1)
    customer_features['AVG_PIECES_PER_ORDER'] = customer_features['PIECES_TOTAL'] / customer_features['FREQUENCY']
    customer_features['MONETARY_VARIATION'] = customer_features['MONETARY_STD'].fillna(0) / customer_features['MONETARY_AVG'].replace(0, 1)
    
    # Calcul des jours actifs (nombre de jours uniques avec commandes)
    active_days = df.groupby('CUSTOMER NAME')['DATE'].apply(lambda x: x.dt.date.nunique()).reset_index()
    active_days.columns = ['CUSTOMER_NAME', 'ACTIVE_DAYS']
    customer_features = customer_features.merge(active_days, on='CUSTOMER_NAME', how='left')
    
    print(f"✓ Features créées pour {len(customer_features)} clients")
    print(f"\nStatistiques clés:")
    print(f"  - Fréquence moyenne: {customer_features['FREQUENCY'].mean():.1f} commandes")
    print(f"  - Revenu moyen: ${customer_features['MONETARY_TOTAL'].mean():,.2f}")
    print(f"  - Récence moyenne: {customer_features['RECENCY'].mean():.1f} jours")
    
    return customer_features

def create_rfm_scores(df):
    """
    Créer les scores RFM (Recency, Frequency, Monetary)
    
    Args:
        df: DataFrame avec features client
        
    Returns:
        DataFrame avec scores RFM ajoutés
    """
    print("\n" + "="*80)
    print("SCORING RFM")
    print("="*80)
    
    df = df.copy()
    
    # Score Récence (inversé: moins de jours = meilleur)
    try:
        df['R_SCORE'] = pd.cut(df['RECENCY'], bins=config.RFM_QUANTILES, 
                               labels=list(range(config.RFM_QUANTILES, 0, -1)), 
                               include_lowest=True, duplicates='drop')
    except:
        df['R_SCORE'] = pd.qcut(df['RECENCY'], q=config.RFM_QUANTILES, 
                               labels=list(range(config.RFM_QUANTILES, 0, -1)), 
                               duplicates='drop')
    
    # Score Fréquence
    try:
        df['F_SCORE'] = pd.qcut(df['FREQUENCY'], q=config.RFM_QUANTILES, 
                               labels=list(range(1, config.RFM_QUANTILES + 1)), 
                               duplicates='drop')
    except:
        df['F_SCORE'] = pd.cut(df['FREQUENCY'], bins=config.RFM_QUANTILES,
                              labels=list(range(1, config.RFM_QUANTILES + 1)),
                              include_lowest=True, duplicates='drop')
    
    # Score Monétaire
    try:
        df['M_SCORE'] = pd.qcut(df['MONETARY_TOTAL'], q=config.RFM_QUANTILES,
                               labels=list(range(1, config.RFM_QUANTILES + 1)),
                               duplicates='drop')
    except:
        df['M_SCORE'] = pd.cut(df['MONETARY_TOTAL'], bins=config.RFM_QUANTILES,
                              labels=list(range(1, config.RFM_QUANTILES + 1)),
                              include_lowest=True, duplicates='drop')
    
    # Remplir les NaN
    df['R_SCORE'] = df['R_SCORE'].fillna(3).astype(int)
    df['F_SCORE'] = df['F_SCORE'].fillna(3).astype(int)
    df['M_SCORE'] = df['M_SCORE'].fillna(3).astype(int)
    
    # Scores combinés
    df['RFM_SCORE'] = df['R_SCORE'].astype(str) + df['F_SCORE'].astype(str) + df['M_SCORE'].astype(str)
    df['RFM_SCORE_NUM'] = df['R_SCORE'] + df['F_SCORE'] + df['M_SCORE']
    
    # Catégorisation
    def categorize_rfm(row):
        r, f, m = int(row['R_SCORE']), int(row['F_SCORE']), int(row['M_SCORE'])
        
        if r >= 4 and f >= 4 and m >= 4:
            return 'VIP Champions'
        elif r >= 4 and f >= 3 and m >= 3:
            return 'Loyal Customers'
        elif r >= 4 and f <= 2:
            return 'New Customers'
        elif r <= 2 and f >= 4:
            return 'At Risk'
        elif r <= 2 and f <= 2 and m >= 3:
            return 'Cant Lose Them'
        elif r >= 3 and f <= 2 and m <= 2:
            return 'Promising'
        elif r <= 2:
            return 'Lost'
        else:
            return 'Needs Attention'
    
    df['RFM_SEGMENT'] = df.apply(categorize_rfm, axis=1)
    
    print("Distribution des segments RFM:")
    print(df['RFM_SEGMENT'].value_counts())
    
    return df

def perform_clustering(df, n_clusters=None):
    """
    Segmentation par K-Means clustering
    
    Args:
        df: DataFrame avec features client
        n_clusters: Nombre de clusters (par défaut: config.N_CLUSTERS)
        
    Returns:
        DataFrame avec cluster assignments
    """
    print("\n" + "="*80)
    print("CLUSTERING K-MEANS")
    print("="*80)
    
    if n_clusters is None:
        n_clusters = config.N_CLUSTERS
    
    # Features pour le clustering
    clustering_features = [
        'FREQUENCY', 'MONETARY_TOTAL', 'RECENCY', 
        'CBM_TOTAL', 'PRODUCT_DIVERSITY', 'ORDER_RATE'
    ]
    
    X = df[clustering_features].copy()
    X = X.fillna(0).replace([np.inf, -np.inf], 0)
    
    # Standardisation
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # K-Means
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df['CLUSTER'] = kmeans.fit_predict(X_scaled)
    
    # Score de silhouette
    silhouette = silhouette_score(X_scaled, df['CLUSTER'])
    print(f"\n✓ {n_clusters} clusters créés")
    print(f"Silhouette Score: {silhouette:.3f}")
    
    # Analyser les clusters
    print("\nCaractéristiques des clusters:")
    for cluster in range(n_clusters):
        cluster_data = df[df['CLUSTER'] == cluster]
        pct = len(cluster_data) / len(df) * 100
        print(f"\n  Cluster {cluster} ({len(cluster_data)} clients - {pct:.1f}%)")
        print(f"    - Fréquence moy: {cluster_data['FREQUENCY'].mean():.1f}")
        print(f"    - Revenu moy: ${cluster_data['MONETARY_TOTAL'].mean():,.0f}")
        print(f"    - Récence moy: {cluster_data['RECENCY'].mean():.1f} jours")
    
    # Nommage des clusters
    df['SEGMENT_NAME'] = df['CLUSTER'].map(name_clusters(df))
    
    return df

def name_clusters(df):
    """
    Attribuer des noms significatifs aux clusters
    
    Args:
        df: DataFrame avec clusters
        
    Returns:
        Dict mapping cluster -> nom
    """
    cluster_profiles = df.groupby('CLUSTER').agg({
        'FREQUENCY': 'mean',
        'MONETARY_TOTAL': 'mean',
        'RECENCY': 'mean',
        'CBM_TOTAL': 'mean'
    })
    
    names = {}
    for cluster in cluster_profiles.index:
        row = cluster_profiles.loc[cluster]
        
        # Logique de nommage
        if row['MONETARY_TOTAL'] > df['MONETARY_TOTAL'].quantile(0.75):
            if row['FREQUENCY'] > df['FREQUENCY'].quantile(0.75):
                names[cluster] = 'VIP - High Volume'
            else:
                names[cluster] = 'Big Spenders'
        elif row['FREQUENCY'] > df['FREQUENCY'].quantile(0.75):
            names[cluster] = 'Frequent Shippers'
        elif row['RECENCY'] > df['RECENCY'].quantile(0.75):
            names[cluster] = 'At Risk / Inactive'
        else:
            names[cluster] = 'Occasional Customers'
    
    return names

def calculate_business_metrics(df, customer_features):
    """
    Calculer les KPIs business
    
    Args:
        df: DataFrame des transactions
        customer_features: DataFrame des features client
        
    Returns:
        Dict avec les métriques
    """
    print("\n" + "="*80)
    print("MÉTRIQUES BUSINESS")
    print("="*80)
    
    metrics = {}
    
    # Métriques globales
    metrics['total_revenue'] = customer_features['MONETARY_TOTAL'].sum()
    metrics['total_cbm'] = customer_features['CBM_TOTAL'].sum()
    metrics['avg_customer_value'] = customer_features['MONETARY_TOTAL'].mean()
    metrics['avg_order_value'] = df['TOTAL Price'].mean()
    metrics['total_customers'] = len(customer_features)
    metrics['total_transactions'] = len(df)
    
    # Pareto
    sorted_customers = customer_features.sort_values('MONETARY_TOTAL', ascending=False)
    top_20_pct = int(len(sorted_customers) * 0.2)
    metrics['pareto_customers'] = top_20_pct
    metrics['pareto_revenue'] = sorted_customers.head(top_20_pct)['MONETARY_TOTAL'].sum()
    metrics['pareto_pct'] = (metrics['pareto_revenue'] / metrics['total_revenue']) * 100
    
    # Rétention
    active_customers = len(customer_features[customer_features['RECENCY'] <= config.RECENT_DAYS])
    metrics['active_customers'] = active_customers
    metrics['retention_rate'] = (active_customers / len(customer_features)) * 100
    
    # Affichage
    print(f"\n💰 Revenu total: ${metrics['total_revenue']:,.2f}")
    print(f"📦 Volume total: {metrics['total_cbm']:,.2f} CBM")
    print(f"👥 Clients: {metrics['total_customers']:,}")
    print(f"📊 Transactions: {metrics['total_transactions']:,}")
    print(f"\n📈 Pareto: Top {metrics['pareto_pct']:.1f}% du revenu par {top_20_pct} clients ({metrics['pareto_pct']:.1f}%)")
    print(f"🔄 Taux d'activité: {metrics['retention_rate']:.1f}%")
    
    return metrics

def export_results(customer_features, metrics):
    """
    Exporter les résultats vers Excel
    
    Args:
        customer_features: DataFrame des features client
        metrics: Dict des métriques
    """
    print("\n" + "="*80)
    print("EXPORT DES RÉSULTATS")
    print("="*80)
    
    # Fichier principal
    output_cols = [
        'CUSTOMER_NAME', 'FREQUENCY', 'MONETARY_TOTAL', 'MONETARY_AVG',
        'CBM_TOTAL', 'RECENCY', 'TENURE', 'PRODUCT_DIVERSITY',
        'RFM_SCORE', 'RFM_SCORE_NUM', 'RFM_SEGMENT',
        'CLUSTER', 'SEGMENT_NAME'
    ]
    
    output_df = customer_features[output_cols].sort_values('MONETARY_TOTAL', ascending=False)
    
    # Renommer
    output_df.columns = [
        'Client', 'Nb_Commandes', 'Revenu_Total', 'Revenu_Moyen',
        'Volume_Total_CBM', 'Jours_Derniere_Commande', 'Duree_Relation_Jours',
        'Diversite_Produits', 'Score_RFM', 'Score_RFM_Numerique', 'Segment_RFM',
        'Cluster_ID', 'Segment_Nom'
    ]
    
    # Sauvegarder
    filepath = os.path.join(config.OUTPUT_DIR, 'customer_segmentation_results.xlsx')
    output_df.to_excel(filepath, index=False, sheet_name='Segmentation_Clients')
    print(f"✓ Résultats: {filepath}")
    
    # Synthèse par segment
    segment_summary = customer_features.groupby('SEGMENT_NAME').agg({
        'CUSTOMER_NAME': 'count',
        'MONETARY_TOTAL': ['sum', 'mean'],
        'FREQUENCY': 'mean',
        'CBM_TOTAL': 'sum',
        'RECENCY': 'mean'
    }).round(2)
    
    segment_summary.columns = ['Nb_Clients', 'Revenu_Total', 'Revenu_Moyen',
                               'Freq_Moyenne', 'Volume_Total', 'Recence_Moyenne']
    
    filepath2 = os.path.join(config.OUTPUT_DIR, 'segment_summary.xlsx')
    segment_summary.to_excel(filepath2, sheet_name='Synthese_Segments')
    print(f"✓ Synthèse: {filepath2}")
    
    # Métriques
    metrics_df = pd.DataFrame([metrics])
    filepath3 = os.path.join(config.OUTPUT_DIR, 'business_metrics.xlsx')
    metrics_df.to_excel(filepath3, index=False, sheet_name='Metriques')
    print(f"✓ Métriques: {filepath3}")

# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def main():
    """Exécution principale"""
    
    print("\n" + "="*80)
    print("SEGMENTATION CLIENT - ANALYSE COMPLÈTE")
    print("="*80)
    print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Setup
    ensure_output_dir()

    # Permettre de passer le fichier d'entrée en argument:
    #   python segment_clients.py demo_data.xlsx
    if len(sys.argv) > 1:
        config.INPUT_FILE = sys.argv[1]

    # 1. Charger les données
    df = load_data(config.INPUT_FILE)
    
    # 2. Feature engineering
    customer_features = create_customer_features(df)
    
    # 3. Scoring RFM
    customer_features = create_rfm_scores(customer_features)
    
    # 4. Clustering
    customer_features = perform_clustering(customer_features)
    
    # 5. Métriques business
    metrics = calculate_business_metrics(df, customer_features)
    
    # 6. Export
    export_results(customer_features, metrics)
    
    print("\n" + "="*80)
    print("✅ ANALYSE TERMINÉE AVEC SUCCÈS!")
    print("="*80)
    
    return customer_features, metrics

if __name__ == "__main__":
    customer_features, metrics = main()
