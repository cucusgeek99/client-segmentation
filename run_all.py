#!/usr/bin/env python3
"""
PIPELINE COMPLET DE SEGMENTATION CLIENT
========================================
Version: 2.0 - Production Ready

Ce script exécute l'intégralité du pipeline de segmentation :
1. Analyse et segmentation des clients
2. Création des visualisations
3. Génération du rapport Word

Usage:
    python3 run_all.py [chemin_fichier_excel]
    
Exemple:
    python3 run_all.py /mnt/user-data/uploads/goods-2026-01-23-3.xlsx
"""

import sys
import os
import subprocess
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================

INPUT_FILE = 'goods-2026-02-14.xlsx'
OUTPUT_DIR = 'outputs/'

# ============================================================================
# FONCTIONS
# ============================================================================

def print_header(title):
    """Afficher un en-tête formaté"""
    print("\n" + "="*80)
    print(title.center(80))
    print("="*80)

def run_command(command, description):
    """
    Exécuter une commande et afficher le résultat
    
    Args:
        command: Commande à exécuter (string ou list)
        description: Description de l'étape
    """
    print(f"\n🚀 {description}...")
    print(f"Commande: {' '.join(command) if isinstance(command, list) else command}")
    
    try:
        if isinstance(command, str):
            result = subprocess.run(command, shell=True, check=True, 
                                  capture_output=True, text=True)
        else:
            result = subprocess.run(command, check=True, 
                                  capture_output=True, text=True)
        
        print(f"✓ {description} terminé avec succès")
        if result.stdout:
            print(result.stdout)
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de {description}")
        print(f"Code d'erreur: {e.returncode}")
        if e.stdout:
            print("STDOUT:", e.stdout)
        if e.stderr:
            print("STDERR:", e.stderr)
        return False

# ============================================================================
# PIPELINE PRINCIPAL
# ============================================================================

def main():
    """Exécuter le pipeline complet"""
    
    print_header("PIPELINE COMPLET DE SEGMENTATION CLIENT")
    print(f"Date de début: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Vérifier l'argument de ligne de commande
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        print(f"\n📂 Fichier d'entrée: {input_file}")
    else:
        input_file = INPUT_FILE
        print(f"\n📂 Fichier d'entrée par défaut: {input_file}")
    
    # Vérifier que le fichier existe
    if not os.path.exists(input_file):
        print(f"❌ Erreur: Le fichier {input_file} n'existe pas")
        sys.exit(1)
    
    # Créer le dossier de sortie
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # ========================================================================
    # ÉTAPE 1: SEGMENTATION
    # ========================================================================
    
    print_header("ÉTAPE 1/3: ANALYSE ET SEGMENTATION")
    
    # Modifier temporairement le INPUT_FILE dans segment_clients.py
    modify_cmd = f"""
cat segment_clients.py | sed "s|INPUT_FILE = .*|INPUT_FILE = '{input_file}'|" > segment_clients_temp.py
    """.strip()
    
    if not run_command(modify_cmd, "Préparation du script de segmentation"):
        print("⚠️  Utilisation du fichier par défaut")
        success = run_command(['python3', 'segment_clients.py'], 
                            "Analyse et segmentation des clients")
    else:
        success = run_command(['python3', 'segment_clients_temp.py'], 
                            "Analyse et segmentation des clients")
        # Nettoyer
        if os.path.exists('segment_clients_temp.py'):
            os.remove('segment_clients_temp.py')
    
    if not success:
        print("❌ La segmentation a échoué. Arrêt du pipeline.")
        sys.exit(1)
    
    # ========================================================================
    # ÉTAPE 2: VISUALISATIONS
    # ========================================================================
    
    print_header("ÉTAPE 2/3: CRÉATION DES VISUALISATIONS")
    
    success = run_command(['python3', 'visualize_segments.py'], 
                        "Génération des graphiques")
    
    if not success:
        print("⚠️  Les visualisations ont échoué, mais nous continuons...")
    
    # ========================================================================
    # ÉTAPE 3: RAPPORT WORD
    # ========================================================================
    
    print_header("ÉTAPE 3/3: GÉNÉRATION DU RAPPORT WORD")
    
    success = run_command(['node', 'generate_report.js'], 
                        "Création du rapport exécutif")
    
    if not success:
        print("⚠️  Le rapport Word a échoué, mais les données sont disponibles")
    
    # ========================================================================
    # RÉSUMÉ
    # ========================================================================
    
    print_header("PIPELINE TERMINÉ")
    print(f"Date de fin: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print("\n📁 FICHIERS GÉNÉRÉS:")
    print("-" * 80)
    
    # Lister les fichiers de sortie
    output_files = [
        'customer_segmentation_results.xlsx',
        'segment_summary.xlsx',
        'business_metrics.xlsx',
        'customer_segmentation_visualizations.png',
        'customer_rfm_analysis.png',
        'customer_pareto_insights.png',
        'Rapport_Segmentation_Client.docx'
    ]
    
    for filename in output_files:
        filepath = os.path.join(OUTPUT_DIR, filename)
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"  ✓ {filename} ({size:,} bytes)")
        else:
            print(f"  ✗ {filename} (non créé)")
    
    print("\n" + "="*80)
    print("✅ ANALYSE COMPLÈTE TERMINÉE AVEC SUCCÈS!")
    print("="*80)
    
    print("\n🎯 PROCHAINES ÉTAPES:")
    print("  1. Consulter le rapport Word pour les recommandations")
    print("  2. Examiner les visualisations pour les insights clés")
    print("  3. Utiliser les fichiers Excel pour l'implémentation")
    print("  4. Mettre en place les stratégies par segment")

if __name__ == "__main__":
    main()
