"""
VISUALISATIONS POUR LA SEGMENTATION CLIENT
==========================================
Version: 2.0 - Production Ready
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.gridspec import GridSpec
import os
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

class Config:
    """Configuration des visualisations"""
    OUTPUT_DIR = 'outputs/'
    DPI = 300
    FIGSIZE_LARGE = (20, 12)
    FIGSIZE_MEDIUM = (18, 10)
    COLORS = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8']
    STYLE = 'seaborn-v0_8-whitegrid'

config = Config()

# ============================================================================
# FONCTIONS DE VISUALISATION
# ============================================================================

def create_main_visualizations(df):
    """
    Créer les visualisations principales
    
    Args:
        df: DataFrame avec résultats de segmentation
    """
    print("\n📊 Création des visualisations principales...")
    
    plt.style.use(config.STYLE)
    sns.set_palette("husl")
    
    fig = plt.figure(figsize=config.FIGSIZE_LARGE)
    gs = GridSpec(3, 3, figure=fig, hspace=0.3, wspace=0.3)
    
    # 1. Distribution des segments
    ax1 = fig.add_subplot(gs[0, 0])
    segment_counts = df['Segment_Nom'].value_counts()
    ax1.pie(segment_counts.values, labels=segment_counts.index, autopct='%1.1f%%',
            colors=config.COLORS, startangle=90)
    ax1.set_title('Distribution des Clients par Segment', fontsize=14, fontweight='bold')
    
    # 2. Revenu par segment
    ax2 = fig.add_subplot(gs[0, 1])
    revenue_by_segment = df.groupby('Segment_Nom')['Revenu_Total'].sum().sort_values(ascending=False)
    bars = ax2.barh(range(len(revenue_by_segment)), revenue_by_segment.values, color=config.COLORS)
    ax2.set_yticks(range(len(revenue_by_segment)))
    ax2.set_yticklabels(revenue_by_segment.index)
    ax2.set_xlabel('Revenu Total ($)', fontsize=11)
    ax2.set_title('Contribution au Revenu par Segment', fontsize=14, fontweight='bold')
    for i, v in enumerate(revenue_by_segment.values):
        ax2.text(v, i, f' ${v:,.0f}', va='center', fontsize=9)
    
    # 3. Fréquence par segment
    ax3 = fig.add_subplot(gs[0, 2])
    freq_by_segment = df.groupby('Segment_Nom')['Nb_Commandes'].mean().sort_values(ascending=False)
    bars = ax3.bar(range(len(freq_by_segment)), freq_by_segment.values, color=config.COLORS)
    ax3.set_xticks(range(len(freq_by_segment)))
    ax3.set_xticklabels(freq_by_segment.index, rotation=45, ha='right', fontsize=9)
    ax3.set_ylabel('Nombre Moyen de Commandes', fontsize=11)
    ax3.set_title('Fréquence Moyenne par Segment', fontsize=14, fontweight='bold')
    for i, v in enumerate(freq_by_segment.values):
        ax3.text(i, v, f'{v:.1f}', ha='center', va='bottom', fontsize=9)
    
    # 4. Scatter: Fréquence vs Revenu
    ax4 = fig.add_subplot(gs[1, :2])
    for i, segment in enumerate(df['Segment_Nom'].unique()):
        segment_data = df[df['Segment_Nom'] == segment]
        ax4.scatter(segment_data['Nb_Commandes'], segment_data['Revenu_Total'],
                   label=segment, alpha=0.6, s=100, color=config.COLORS[i])
    ax4.set_xlabel('Nombre de Commandes', fontsize=11)
    ax4.set_ylabel('Revenu Total ($)', fontsize=11)
    ax4.set_title('Relation Fréquence vs Revenu par Segment', fontsize=14, fontweight='bold')
    ax4.legend(loc='upper left', fontsize=9)
    ax4.grid(True, alpha=0.3)
    
    # 5. Distribution récence
    ax5 = fig.add_subplot(gs[1, 2])
    df.boxplot(column='Jours_Derniere_Commande', by='Segment_Nom', ax=ax5)
    ax5.set_xlabel('Segment', fontsize=11)
    ax5.set_ylabel('Jours depuis dernière commande', fontsize=11)
    ax5.set_title('Récence par Segment', fontsize=14, fontweight='bold')
    plt.sca(ax5)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    ax5.get_figure().suptitle('')
    
    # 6. Top 15 clients
    ax6 = fig.add_subplot(gs[2, :])
    top_15 = df.nlargest(15, 'Revenu_Total')[['Client', 'Revenu_Total', 'Segment_Nom']]
    colors_top15 = [config.COLORS[list(df['Segment_Nom'].unique()).index(seg)] 
                    for seg in top_15['Segment_Nom']]
    bars = ax6.barh(range(len(top_15)), top_15['Revenu_Total'].values, color=colors_top15)
    ax6.set_yticks(range(len(top_15)))
    ax6.set_yticklabels(top_15['Client'].values, fontsize=10)
    ax6.set_xlabel('Revenu Total ($)', fontsize=11)
    ax6.set_title('Top 15 Clients par Revenu', fontsize=14, fontweight='bold')
    ax6.invert_yaxis()
    for i, v in enumerate(top_15['Revenu_Total'].values):
        ax6.text(v, i, f' ${v:,.0f}', va='center', fontsize=9)
    
    filepath = os.path.join(config.OUTPUT_DIR, 'customer_segmentation_visualizations.png')
    plt.savefig(filepath, dpi=config.DPI, bbox_inches='tight')
    plt.close()
    print(f"✓ Sauvegardé: {filepath}")

def create_rfm_analysis(df):
    """
    Créer les visualisations d'analyse RFM
    
    Args:
        df: DataFrame avec résultats
    """
    print("📊 Création de l'analyse RFM...")
    
    fig = plt.figure(figsize=config.FIGSIZE_MEDIUM)
    gs = GridSpec(2, 3, figure=fig, hspace=0.3, wspace=0.3)
    
    # 1. Distribution segments RFM
    ax1 = fig.add_subplot(gs[0, 0])
    rfm_dist = df['Segment_RFM'].value_counts().head(10)
    ax1.barh(range(len(rfm_dist)), rfm_dist.values, color='#4ECDC4')
    ax1.set_yticks(range(len(rfm_dist)))
    ax1.set_yticklabels(rfm_dist.index, fontsize=9)
    ax1.set_xlabel('Nombre de Clients', fontsize=11)
    ax1.set_title('Top 10 Segments RFM', fontsize=13, fontweight='bold')
    ax1.invert_yaxis()
    
    # 2. Score RFM numérique
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.hist(df['Score_RFM_Numerique'], bins=20, color='#FF6B6B', edgecolor='black', alpha=0.7)
    ax2.set_xlabel('Score RFM Numérique', fontsize=11)
    ax2.set_ylabel('Nombre de Clients', fontsize=11)
    ax2.set_title('Distribution des Scores RFM', fontsize=13, fontweight='bold')
    ax2.axvline(df['Score_RFM_Numerique'].median(), color='red', linestyle='--',
               label=f'Médiane: {df["Score_RFM_Numerique"].median():.1f}')
    ax2.legend()
    
    # 3. Durée de relation
    ax3 = fig.add_subplot(gs[0, 2])
    df.boxplot(column='Duree_Relation_Jours', by='Segment_Nom', ax=ax3)
    ax3.set_xlabel('Segment', fontsize=11)
    ax3.set_ylabel('Durée de relation (jours)', fontsize=11)
    ax3.set_title('Ancienneté par Segment', fontsize=13, fontweight='bold')
    plt.sca(ax3)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    ax3.get_figure().suptitle('')
    
    # 4. Diversité produits
    ax4 = fig.add_subplot(gs[1, 0])
    diversity = df.groupby('Segment_Nom')['Diversite_Produits'].mean().sort_values(ascending=False)
    bars = ax4.bar(range(len(diversity)), diversity.values, color='#98D8C8')
    ax4.set_xticks(range(len(diversity)))
    ax4.set_xticklabels(diversity.index, rotation=45, ha='right', fontsize=9)
    ax4.set_ylabel('Diversité Moyenne', fontsize=11)
    ax4.set_title('Diversité des Produits par Segment', fontsize=13, fontweight='bold')
    for i, v in enumerate(diversity.values):
        ax4.text(i, v, f'{v:.1f}', ha='center', va='bottom', fontsize=9)
    
    # 5. Volume CBM
    ax5 = fig.add_subplot(gs[1, 1])
    cbm = df.groupby('Segment_Nom')['Volume_Total_CBM'].mean().sort_values(ascending=False)
    bars = ax5.bar(range(len(cbm)), cbm.values, color='#FFA07A')
    ax5.set_xticks(range(len(cbm)))
    ax5.set_xticklabels(cbm.index, rotation=45, ha='right', fontsize=9)
    ax5.set_ylabel('Volume Moyen (CBM)', fontsize=11)
    ax5.set_title('Volume Moyen par Segment', fontsize=13, fontweight='bold')
    for i, v in enumerate(cbm.values):
        ax5.text(i, v, f'{v:.1f}', ha='center', va='bottom', fontsize=9)
    
    # 6. Corrélation
    ax6 = fig.add_subplot(gs[1, 2])
    corr_cols = ['Nb_Commandes', 'Revenu_Total', 'Volume_Total_CBM', 
                'Diversite_Produits', 'Jours_Derniere_Commande']
    corr_matrix = df[corr_cols].corr()
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0,
               square=True, ax=ax6, cbar_kws={'shrink': 0.8})
    ax6.set_title('Corrélation entre Métriques', fontsize=13, fontweight='bold')
    
    filepath = os.path.join(config.OUTPUT_DIR, 'customer_rfm_analysis.png')
    plt.savefig(filepath, dpi=config.DPI, bbox_inches='tight')
    plt.close()
    print(f"✓ Sauvegardé: {filepath}")

def create_pareto_analysis(df):
    """
    Créer l'analyse Pareto et insights business
    
    Args:
        df: DataFrame avec résultats
    """
    print("📊 Création de l'analyse Pareto...")
    
    fig = plt.figure(figsize=(16, 10))
    gs = GridSpec(2, 2, figure=fig, hspace=0.3, wspace=0.3)
    
    # 1. Courbe de Pareto
    ax1 = fig.add_subplot(gs[0, :])
    df_sorted = df.sort_values('Revenu_Total', ascending=False).reset_index(drop=True)
    df_sorted['Cumulative_Revenue'] = df_sorted['Revenu_Total'].cumsum()
    df_sorted['Cumulative_Pct'] = (df_sorted['Cumulative_Revenue'] / 
                                   df_sorted['Revenu_Total'].sum()) * 100
    
    ax1_twin = ax1.twinx()
    ax1.bar(range(len(df_sorted)), df_sorted['Revenu_Total'], 
           color='#4ECDC4', alpha=0.5, label='Revenu')
    ax1_twin.plot(range(len(df_sorted)), df_sorted['Cumulative_Pct'], 
                 color='#FF6B6B', linewidth=2, label='Cumul %')
    ax1_twin.axhline(y=80, color='red', linestyle='--', label='80%')
    
    ax1.set_xlabel('Clients (classés par revenu)', fontsize=11)
    ax1.set_ylabel('Revenu Total ($)', fontsize=11, color='#4ECDC4')
    ax1_twin.set_ylabel('% Cumulé du Revenu', fontsize=11, color='#FF6B6B')
    ax1.set_title('Principe de Pareto - Distribution des Revenus', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left')
    ax1_twin.legend(loc='upper right')
    
    # Annotation
    top_20_idx = int(len(df_sorted) * 0.2)
    pct_at_20 = df_sorted.loc[top_20_idx, 'Cumulative_Pct']
    ax1.axvline(x=top_20_idx, color='green', linestyle='--', alpha=0.7)
    ax1.text(top_20_idx, ax1.get_ylim()[1]*0.8,
            f'Top 20%\n{pct_at_20:.1f}% du revenu',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8),
            fontsize=10)
    
    # 2. Performance vs moyenne
    ax2 = fig.add_subplot(gs[1, 0])
    metrics = ['Nb_Commandes', 'Revenu_Total', 'Volume_Total_CBM']
    segment_means = df.groupby('Segment_Nom')[metrics].mean()
    overall_means = df[metrics].mean()
    
    x = np.arange(len(metrics))
    width = 0.15
    segments = segment_means.index
    
    for i, segment in enumerate(segments):
        offset = width * (i - len(segments)/2)
        values_normalized = segment_means.loc[segment] / overall_means * 100
        ax2.bar(x + offset, values_normalized, width, label=segment)
    
    ax2.axhline(y=100, color='red', linestyle='--', alpha=0.7, label='Moyenne')
    ax2.set_ylabel('% de la moyenne globale', fontsize=11)
    ax2.set_title('Performance vs Moyenne', fontsize=13, fontweight='bold')
    ax2.set_xticks(x)
    ax2.set_xticklabels(['Commandes', 'Revenu', 'Volume'], fontsize=10)
    ax2.legend(loc='best', fontsize=8)
    ax2.grid(axis='y', alpha=0.3)
    
    # 3. Revenu moyen par commande
    ax3 = fig.add_subplot(gs[1, 1])
    df['Revenu_Par_Commande'] = df['Revenu_Total'] / df['Nb_Commandes']
    avg_revenue = df.groupby('Segment_Nom')['Revenu_Par_Commande'].mean().sort_values(ascending=False)
    bars = ax3.bar(range(len(avg_revenue)), avg_revenue.values, color='#45B7D1')
    ax3.set_xticks(range(len(avg_revenue)))
    ax3.set_xticklabels(avg_revenue.index, rotation=45, ha='right', fontsize=9)
    ax3.set_ylabel('Revenu Moyen par Commande ($)', fontsize=11)
    ax3.set_title('Valeur du Panier par Segment', fontsize=13, fontweight='bold')
    for i, v in enumerate(avg_revenue.values):
        ax3.text(i, v, f'${v:.0f}', ha='center', va='bottom', fontsize=9)
    
    filepath = os.path.join(config.OUTPUT_DIR, 'customer_pareto_insights.png')
    plt.savefig(filepath, dpi=config.DPI, bbox_inches='tight')
    plt.close()
    print(f"✓ Sauvegardé: {filepath}")

# ============================================================================
# FONCTION PRINCIPALE
# ============================================================================

def create_all_visualizations(excel_path=None):
    """
    Créer toutes les visualisations
    
    Args:
        excel_path: Chemin vers le fichier Excel (défaut: customer_segmentation_results.xlsx)
    """
    print("\n" + "="*80)
    print("CRÉATION DES VISUALISATIONS")
    print("="*80)
    
    if excel_path is None:
        excel_path = os.path.join(config.OUTPUT_DIR, 'customer_segmentation_results.xlsx')
    
    # Charger les résultats
    print(f"\n📂 Chargement: {excel_path}")
    df = pd.read_excel(excel_path)
    print(f"✓ {len(df)} clients chargés")
    
    # Créer les visualisations
    create_main_visualizations(df)
    create_rfm_analysis(df)
    create_pareto_analysis(df)
    
    print("\n" + "="*80)
    print("✅ VISUALISATIONS CRÉÉES AVEC SUCCÈS!")
    print("="*80)
    print("\n📁 Fichiers générés:")
    print("  1. customer_segmentation_visualizations.png")
    print("  2. customer_rfm_analysis.png")
    print("  3. customer_pareto_insights.png")

if __name__ == "__main__":
    create_all_visualizations()
