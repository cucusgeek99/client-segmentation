#!/usr/bin/env python3
"""
SCRIPT DE TEST D'INSTALLATION
==============================

Vérifie que toutes les dépendances sont correctement installées.
"""

import sys

def test_imports():
    """Tester les imports Python"""
    print("\n" + "="*60)
    print("TEST DES BIBLIOTHÈQUES PYTHON")
    print("="*60)
    
    required = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'matplotlib': 'matplotlib.pyplot',
        'seaborn': 'seaborn',
        'sklearn': 'scikit-learn',
        'openpyxl': 'openpyxl'
    }
    
    failed = []
    
    for name, package in required.items():
        try:
            module = __import__(name)
            version = getattr(module, '__version__', 'N/A')
            print(f"✓ {package:20s} v{version}")
        except ImportError:
            print(f"✗ {package:20s} MANQUANT")
            failed.append(package)
    
    return failed

def test_node():
    """Tester Node.js et docx"""
    import subprocess
    
    print("\n" + "="*60)
    print("TEST DE NODE.JS")
    print("="*60)
    
    try:
        result = subprocess.run(['node', '--version'], 
                              capture_output=True, text=True)
        print(f"✓ Node.js version: {result.stdout.strip()}")
        
        result = subprocess.run(['npm', 'list', '-g', 'docx'], 
                              capture_output=True, text=True)
        if 'docx@' in result.stdout:
            print(f"✓ docx installé")
            return True
        else:
            print(f"✗ docx manquant")
            return False
            
    except FileNotFoundError:
        print("✗ Node.js non trouvé")
        return False

def test_files():
    """Vérifier la présence des scripts"""
    import os
    
    print("\n" + "="*60)
    print("TEST DES FICHIERS")
    print("="*60)
    
    required_files = [
        'segment_clients.py',
        'visualize_segments.py',
        'generate_report.js',
        'run_all.py',
        'README.md'
    ]
    
    failed = []
    for filename in required_files:
        if os.path.exists(filename):
            print(f"✓ {filename}")
        else:
            print(f"✗ {filename} MANQUANT")
            failed.append(filename)
    
    return failed

def main():
    """Test principal"""
    print("\n" + "="*60)
    print("VÉRIFICATION DE L'INSTALLATION")
    print("="*60)
    
    # Tests
    python_failed = test_imports()
    node_ok = test_node()
    files_failed = test_files()
    
    # Résumé
    print("\n" + "="*60)
    print("RÉSUMÉ")
    print("="*60)
    
    if not python_failed and node_ok and not files_failed:
        print("\n✅ INSTALLATION COMPLÈTE ET FONCTIONNELLE!")
        print("\nVous pouvez maintenant lancer:")
        print("  python3 run_all.py")
        return 0
    else:
        print("\n⚠️  INSTALLATION INCOMPLÈTE")
        
        if python_failed:
            print("\n📦 Packages Python manquants:")
            for package in python_failed:
                print(f"  pip install --break-system-packages {package}")
        
        if not node_ok:
            print("\n📦 Installation Node.js requise:")
            print("  npm install -g docx")
        
        if files_failed:
            print("\n📁 Fichiers manquants:")
            for filename in files_failed:
                print(f"  - {filename}")
        
        return 1

if __name__ == "__main__":
    sys.exit(main())
