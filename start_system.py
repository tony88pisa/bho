#!/usr/bin/env python3
"""
Script di Avvio Sistema Completo

Questo script coordina l'avvio di tutti i componenti del sistema:
1. Event Bus (Backend)
2. AutoGen Trading Bot
3. Frontend React (opzionale)
"""

import asyncio
import subprocess
import threading
import time
import os
import sys
from pathlib import Path


def print_banner():
    """Stampa il banner di avvio"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║        🚀 AutoGen Trading Bot con Osservabilità 3D          ║
    ║                                                              ║
    ║  Sistema di Trading Algoritmico Multi-Agente                ║
    ║  con Visualizzazione in Tempo Reale                         ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def check_dependencies():
    """Verifica che tutte le dipendenze siano installate"""
    print("🔍 Verifica dipendenze...")
    
    # Verifica Python packages
    required_packages = [
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('websockets', 'websockets'),
        ('autogen_agentchat', 'autogen_agentchat'),
        ('python-binance', 'binance'),
        ('python-dotenv', 'dotenv')
    ]
    
    missing_packages = []
    for package_name, import_name in required_packages:
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"❌ Pacchetti mancanti: {', '.join(missing_packages)}")
        print("💡 Esegui: pip install -r requirements.txt")
        return False
    
    print("✅ Tutte le dipendenze Python sono installate")
    return True


def check_environment():
    """Verifica la configurazione dell'ambiente"""
    print("🔍 Verifica configurazione ambiente...")
    
    env_file = Path('.env')
    if not env_file.exists():
        print("❌ File .env non trovato")
        print("💡 Crea un file .env con le tue credenziali Binance")
        return False
    
    # Verifica Ollama
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        if response.status_code == 200:
            print("✅ Ollama server raggiungibile")
        else:
            print("⚠️ Ollama server non risponde correttamente")
    except Exception:
        print("⚠️ Ollama server non raggiungibile")
        print("💡 Assicurati che Ollama sia avviato")
    
    print("✅ Configurazione ambiente verificata")
    return True


def start_event_bus():
    """Avvia l'Event Bus in un processo separato"""
    print("🚀 Avvio Event Bus...")
    
    try:
        process = subprocess.Popen(
            [sys.executable, 'event_bus.py'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Aspetta che il server si avvii
        time.sleep(3)
        
        if process.poll() is None:
            print("✅ Event Bus avviato con successo")
            print("📡 Dashboard: http://localhost:8001")
            print("🔌 WebSocket: ws://localhost:8001/ws")
            return process
        else:
            stdout, stderr = process.communicate()
            print(f"❌ Errore nell'avvio Event Bus: {stderr}")
            return None
            
    except Exception as e:
        print(f"❌ Errore nell'avvio Event Bus: {e}")
        return None


def start_frontend():
    """Avvia il frontend React (opzionale)"""
    frontend_dir = Path('frontend')
    
    if not frontend_dir.exists():
        print("⚠️ Directory frontend non trovata")
        return None
    
    print("🎨 Avvio Frontend React...")
    
    try:
        # Verifica se node_modules esiste
        node_modules = frontend_dir / 'node_modules'
        if not node_modules.exists():
            print("📦 Installazione dipendenze npm...")
            install_process = subprocess.run(
                ['npm', 'install'],
                cwd=frontend_dir,
                capture_output=True,
                text=True
            )
            
            if install_process.returncode != 0:
                print(f"❌ Errore installazione npm: {install_process.stderr}")
                return None
        
        # Avvia il server di sviluppo
        process = subprocess.Popen(
            ['npm', 'start'],
            cwd=frontend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        print("✅ Frontend React avviato")
        print("🎛️ Interfaccia: http://localhost:3000")
        return process
        
    except FileNotFoundError:
        print("❌ npm non trovato. Installa Node.js")
        return None
    except Exception as e:
        print(f"❌ Errore nell'avvio frontend: {e}")
        return None


async def start_trading_bot():
    """Avvia il bot di trading AutoGen"""
    print("🤖 Avvio AutoGen Trading Bot...")
    
    try:
        # Importa e avvia il bot
        from main import main
        await main()
        
    except Exception as e:
        print(f"❌ Errore nell'avvio trading bot: {e}")
        raise


def cleanup_processes(processes):
    """Termina tutti i processi avviati"""
    print("\n🧹 Pulizia processi...")
    
    for name, process in processes.items():
        if process and process.poll() is None:
            print(f"⏹️ Terminazione {name}...")
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
    
    print("✅ Pulizia completata")


async def main():
    """Funzione principale"""
    print_banner()
    
    # Verifica prerequisiti
    if not check_dependencies():
        return
    
    if not check_environment():
        return
    
    processes = {}
    
    try:
        # 1. Avvia Event Bus
        event_bus_process = start_event_bus()
        if event_bus_process:
            processes['Event Bus'] = event_bus_process
        
        # 2. Avvia Frontend (opzionale)
        print("\n❓ Vuoi avviare anche il frontend React? (y/n): ", end="")
        choice = input().lower().strip()
        
        if choice in ['y', 'yes', 's', 'si']:
            frontend_process = start_frontend()
            if frontend_process:
                processes['Frontend'] = frontend_process
        
        print("\n" + "="*60)
        print("🎯 SISTEMA AVVIATO CON SUCCESSO!")
        print("="*60)
        
        if 'Event Bus' in processes:
            print("📡 Event Bus Dashboard: http://localhost:8001")
        
        if 'Frontend' in processes:
            print("🎛️ Frontend Neuralscape: http://localhost:3000")
        
        print("\n🤖 Avvio Trading Bot...")
        print("💡 Premi Ctrl+C per terminare tutto il sistema")
        print("="*60)
        
        # 3. Avvia Trading Bot (principale)
        await start_trading_bot()
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Interruzione richiesta dall'utente")
    except Exception as e:
        print(f"\n❌ Errore critico: {e}")
    finally:
        cleanup_processes(processes)
        print("\n👋 Sistema terminato. Arrivederci!")


if __name__ == "__main__":
    # Cambia directory al percorso dello script
    script_dir = Path(__file__).parent
    os.chdir(script_dir)
    
    # Avvia il sistema
    asyncio.run(main())