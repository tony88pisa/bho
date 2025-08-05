#!/usr/bin/env python3
"""
Script di Installazione Automatica per l'Agente di Trading AutoGen

Questo script automatizza l'installazione e la configurazione del sistema.
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path

class Colors:
    """Colori per output colorato."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(title: str):
    """Stampa un header colorato."""
    print(f"\n{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}🚀 {title}{Colors.END}")
    print(f"{Colors.BLUE}{Colors.BOLD}{'='*60}{Colors.END}\n")

def print_success(message: str):
    """Stampa un messaggio di successo."""
    print(f"{Colors.GREEN}✅ {message}{Colors.END}")

def print_error(message: str):
    """Stampa un messaggio di errore."""
    print(f"{Colors.RED}❌ {message}{Colors.END}")

def print_warning(message: str):
    """Stampa un messaggio di avvertimento."""
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.END}")

def print_info(message: str):
    """Stampa un messaggio informativo."""
    print(f"{Colors.CYAN}ℹ️  {message}{Colors.END}")

def run_command(command: str, description: str = "") -> bool:
    """Esegue un comando e restituisce True se ha successo."""
    try:
        if description:
            print_info(f"{description}...")
        
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=300  # 5 minuti timeout
        )
        
        if result.returncode == 0:
            if description:
                print_success(f"{description} completato")
            return True
        else:
            print_error(f"Comando fallito: {command}")
            if result.stderr:
                print(f"Errore: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print_error(f"Timeout per comando: {command}")
        return False
    except Exception as e:
        print_error(f"Errore nell'esecuzione di '{command}': {e}")
        return False

def check_python_version() -> bool:
    """Verifica la versione di Python."""
    print_header("VERIFICA VERSIONE PYTHON")
    
    version = sys.version_info
    print_info(f"Versione Python: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print_success("Versione Python compatibile")
        return True
    else:
        print_error("Richiesta Python 3.8 o superiore")
        return False

def check_pip() -> bool:
    """Verifica che pip sia disponibile."""
    print_header("VERIFICA PIP")
    
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print_success(f"Pip disponibile: {result.stdout.strip()}")
            return True
        else:
            print_error("Pip non disponibile")
            return False
    except Exception as e:
        print_error(f"Errore nella verifica di pip: {e}")
        return False

def install_dependencies() -> bool:
    """Installa le dipendenze Python."""
    print_header("INSTALLAZIONE DIPENDENZE")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print_error("File requirements.txt non trovato")
        return False
    
    # Aggiorna pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", 
                      "Aggiornamento pip"):
        print_warning("Aggiornamento pip fallito, continuo comunque")
    
    # Installa dipendenze
    return run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installazione dipendenze Python"
    )

def check_ollama() -> bool:
    """Verifica se Ollama è installato e in esecuzione."""
    print_header("VERIFICA OLLAMA")
    
    # Controlla se ollama è nel PATH
    if shutil.which("ollama") is None:
        print_error("Ollama non trovato nel PATH")
        print_info("Scarica Ollama da: https://ollama.ai/")
        return False
    
    print_success("Ollama trovato nel sistema")
    
    # Verifica se il servizio è in esecuzione
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print_success("Servizio Ollama in esecuzione")
            return True
        else:
            print_warning("Servizio Ollama non risponde")
            print_info("Avvia Ollama con: ollama serve")
            return False
    except ImportError:
        print_warning("Requests non disponibile per testare Ollama")
        return True
    except Exception:
        print_warning("Impossibile connettersi a Ollama")
        print_info("Avvia Ollama con: ollama serve")
        return False

def install_ollama_model() -> bool:
    """Installa il modello DeepSeek-Coder-V2-Lite-Instruct."""
    print_header("INSTALLAZIONE MODELLO OLLAMA")
    
    model_name = "deepseek-coder-v2-lite-instruct"
    
    # Verifica se il modello è già installato
    try:
        import requests
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [model.get('name', '') for model in models]
            
            if any(model_name in name for name in model_names):
                print_success(f"Modello {model_name} già installato")
                return True
    except Exception:
        pass
    
    # Installa il modello
    print_info(f"Installazione modello {model_name} (può richiedere diversi minuti)...")
    return run_command(
        f"ollama pull {model_name}",
        f"Download modello {model_name}"
    )

def setup_environment() -> bool:
    """Configura il file .env se non esiste."""
    print_header("CONFIGURAZIONE AMBIENTE")
    
    env_file = Path(".env")
    if env_file.exists():
        print_success("File .env già esistente")
        return True
    
    # Crea file .env di esempio
    env_content = """# Configurazione Binance API
# IMPORTANTE: Sostituisci questi valori con le tue chiavi API reali
# Assicurati di abilitare solo "Spot & Margin Trading" nelle impostazioni API

BINANCE_API_KEY=your_binance_api_key_here
BINANCE_SECRET_KEY=your_binance_secret_key_here

# Modalità Testnet (True per test, False per produzione)
# RACCOMANDATO: Lascia True per i test iniziali
BINANCE_TESTNET=True

# Configurazioni opzionali
# OLLAMA_BASE_URL=http://localhost:11434
# LOG_LEVEL=INFO
"""
    
    try:
        with open(env_file, 'w', encoding='utf-8') as f:
            f.write(env_content)
        print_success("File .env creato")
        print_warning("IMPORTANTE: Modifica il file .env con le tue chiavi API")
        return True
    except Exception as e:
        print_error(f"Errore nella creazione del file .env: {e}")
        return False

def create_directories() -> bool:
    """Crea le directory necessarie."""
    print_header("CREAZIONE DIRECTORY")
    
    directories = [
        "logs",
        "test_coding",
        "backups"
    ]
    
    for directory in directories:
        try:
            Path(directory).mkdir(exist_ok=True)
            print_success(f"Directory '{directory}' creata")
        except Exception as e:
            print_error(f"Errore nella creazione di '{directory}': {e}")
            return False
    
    return True

def run_tests() -> bool:
    """Esegue i test del sistema."""
    print_header("ESECUZIONE TEST")
    
    test_file = Path("test_system.py")
    if not test_file.exists():
        print_warning("File test_system.py non trovato, salto i test")
        return True
    
    return run_command(
        f"{sys.executable} test_system.py",
        "Esecuzione test del sistema"
    )

def print_final_instructions():
    """Stampa le istruzioni finali."""
    print_header("INSTALLAZIONE COMPLETATA")
    
    print(f"{Colors.GREEN}{Colors.BOLD}🎉 Installazione completata con successo!{Colors.END}\n")
    
    print(f"{Colors.CYAN}📋 PROSSIMI PASSI:{Colors.END}")
    print("   1. Modifica il file .env con le tue chiavi API Binance")
    print("   2. Assicurati che Ollama sia in esecuzione: ollama serve")
    print("   3. Testa il sistema: python test_system.py")
    print("   4. Avvia l'agente: python main.py")
    print("   5. Oppure prova le demo: python example_usage.py")
    
    print(f"\n{Colors.YELLOW}⚠️  SICUREZZA:{Colors.END}")
    print("   • Usa sempre la modalità TESTNET per i primi test")
    print("   • Non condividere mai le tue chiavi API")
    print("   • Abilita solo 'Spot & Margin Trading' nelle impostazioni API")
    print("   • Considera l'IP Whitelisting per maggiore sicurezza")
    
    print(f"\n{Colors.BLUE}📚 DOCUMENTAZIONE:{Colors.END}")
    print("   • README.md - Guida rapida")
    print("   • config.py - Configurazioni avanzate")
    print("   • example_usage.py - Esempi di utilizzo")

def main():
    """Funzione principale di installazione."""
    print(f"{Colors.PURPLE}{Colors.BOLD}")
    print("🤖 INSTALLAZIONE AGENTE TRADING AUTOGEN")
    print("=" * 60)
    print(f"{Colors.END}")
    
    print_info(f"Sistema operativo: {platform.system()} {platform.release()}")
    print_info(f"Architettura: {platform.machine()}")
    print_info(f"Directory di lavoro: {os.getcwd()}")
    
    # Lista dei passi di installazione
    steps = [
        ("Verifica versione Python", check_python_version),
        ("Verifica pip", check_pip),
        ("Installazione dipendenze", install_dependencies),
        ("Verifica Ollama", check_ollama),
        ("Installazione modello Ollama", install_ollama_model),
        ("Configurazione ambiente", setup_environment),
        ("Creazione directory", create_directories),
        ("Esecuzione test", run_tests)
    ]
    
    failed_steps = []
    
    for step_name, step_func in steps:
        try:
            if not step_func():
                failed_steps.append(step_name)
        except KeyboardInterrupt:
            print(f"\n{Colors.YELLOW}Installazione interrotta dall'utente{Colors.END}")
            sys.exit(1)
        except Exception as e:
            print_error(f"Errore critico in '{step_name}': {e}")
            failed_steps.append(step_name)
    
    # Riassunto
    if failed_steps:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️  INSTALLAZIONE COMPLETATA CON AVVERTIMENTI{Colors.END}")
        print(f"\n{Colors.RED}Passi falliti:{Colors.END}")
        for step in failed_steps:
            print(f"   • {step}")
        print(f"\n{Colors.CYAN}Risolvi questi problemi prima di utilizzare il sistema.{Colors.END}")
    else:
        print_final_instructions()
    
    return len(failed_steps) == 0

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Installazione interrotta{Colors.END}")
        sys.exit(1)
    except Exception as e:
        print_error(f"Errore critico: {e}")
        sys.exit(1)