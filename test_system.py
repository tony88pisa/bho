#!/usr/bin/env python3
"""
Test Suite per l'Agente di Trading AutoGen 0.7.1

Questo file contiene test per verificare il corretto funzionamento del sistema.
"""

import os
import sys
import json
import time
import asyncio
from unittest.mock import patch, MagicMock
from dotenv import load_dotenv

# Aggiungi il percorso corrente al PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import binance_tools
from config import config, load_profile

class TestColors:
    """Colori per output dei test."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_test_header(test_name: str):
    """Stampa l'header di un test."""
    print(f"\n{TestColors.BLUE}{TestColors.BOLD}{'='*60}{TestColors.END}")
    print(f"{TestColors.BLUE}{TestColors.BOLD}🧪 TEST: {test_name}{TestColors.END}")
    print(f"{TestColors.BLUE}{TestColors.BOLD}{'='*60}{TestColors.END}\n")

def print_success(message: str):
    """Stampa un messaggio di successo."""
    print(f"{TestColors.GREEN}✅ {message}{TestColors.END}")

def print_error(message: str):
    """Stampa un messaggio di errore."""
    print(f"{TestColors.RED}❌ {message}{TestColors.END}")

def print_warning(message: str):
    """Stampa un messaggio di avvertimento."""
    print(f"{TestColors.YELLOW}⚠️  {message}{TestColors.END}")

def print_info(message: str):
    """Stampa un messaggio informativo."""
    print(f"{TestColors.CYAN}ℹ️  {message}{TestColors.END}")

def test_environment_setup():
    """Testa la configurazione dell'ambiente."""
    print_test_header("Configurazione Ambiente")
    
    # Test caricamento .env
    try:
        load_dotenv()
        print_success("File .env caricato correttamente")
    except Exception as e:
        print_error(f"Errore nel caricamento del file .env: {e}")
        return False
    
    # Test presenza chiavi API
    api_key = os.getenv('BINANCE_API_KEY')
    secret_key = os.getenv('BINANCE_SECRET_KEY')
    
    if api_key and api_key != 'your_binance_api_key_here':
        print_success("Chiave API Binance configurata")
    else:
        print_warning("Chiave API Binance non configurata o usa valore di default")
    
    if secret_key and secret_key != 'your_binance_secret_key_here':
        print_success("Chiave segreta Binance configurata")
    else:
        print_warning("Chiave segreta Binance non configurata o usa valore di default")
    
    # Test modalità testnet
    testnet = os.getenv('BINANCE_TESTNET', 'True').lower() == 'true'
    if testnet:
        print_success("Modalità TESTNET attiva (sicura per i test)")
    else:
        print_warning("Modalità PRODUZIONE attiva (attenzione!)")
    
    return True

def test_binance_tools():
    """Testa gli strumenti Binance con mock."""
    print_test_header("Strumenti Binance")
    
    # Mock delle risposte API
    mock_balance = {"asset": "USDT", "free": "1000.00", "locked": "0.00"}
    mock_price = {"symbol": "BTCUSDT", "price": "65000.00"}
    mock_order = {
        "symbol": "BTCUSDT",
        "orderId": 12345,
        "status": "FILLED",
        "cummulativeQuoteQty": "50.00"
    }
    
    # Test get_account_balance
    try:
        with patch.object(binance_tools, 'client') as mock_client:
            mock_client.get_asset_balance.return_value = mock_balance
            result = binance_tools.get_account_balance("USDT")
            parsed_result = json.loads(result)
            
            if parsed_result.get("asset") == "USDT":
                print_success("get_account_balance funziona correttamente")
            else:
                print_error("get_account_balance restituisce dati incorretti")
    except Exception as e:
        print_error(f"Errore in get_account_balance: {e}")
    
    # Test get_symbol_price
    try:
        with patch.object(binance_tools, 'client') as mock_client:
            mock_client.get_symbol_ticker.return_value = mock_price
            result = binance_tools.get_symbol_price("BTCUSDT")
            parsed_result = json.loads(result)
            
            if parsed_result.get("symbol") == "BTCUSDT":
                print_success("get_symbol_price funziona correttamente")
            else:
                print_error("get_symbol_price restituisce dati incorretti")
    except Exception as e:
        print_error(f"Errore in get_symbol_price: {e}")
    
    # Test place_market_buy_order
    try:
        with patch.object(binance_tools, 'client') as mock_client:
            mock_client.order_market_buy.return_value = mock_order
            result = binance_tools.place_market_buy_order("BTCUSDT", 50.0)
            parsed_result = json.loads(result)
            
            if parsed_result.get("orderId") == 12345:
                print_success("place_market_buy_order funziona correttamente")
            else:
                print_error("place_market_buy_order restituisce dati incorretti")
    except Exception as e:
        print_error(f"Errore in place_market_buy_order: {e}")
    
    return True

def test_configuration():
    """Testa il sistema di configurazione."""
    print_test_header("Sistema di Configurazione")
    
    # Test configurazione di base
    try:
        print_info(f"Modello LLM: {config.llm.model_name}")
        print_info(f"Endpoint: {config.llm.base_url}")
        print_info(f"Modalità testnet: {config.trading.testnet_mode}")
        print_success("Configurazione di base caricata")
    except Exception as e:
        print_error(f"Errore nella configurazione di base: {e}")
        return False
    
    # Test validazione parametri
    try:
        valid, msg = config.validate_trading_params("BTCUSDT", 50.0)
        if valid:
            print_success(f"Validazione parametri corretta: {msg}")
        else:
            print_error(f"Validazione parametri fallita: {msg}")
        
        # Test con parametri invalidi
        valid, msg = config.validate_trading_params("INVALIDUSDT", 50.0)
        if not valid:
            print_success(f"Validazione simbolo invalido corretta: {msg}")
        else:
            print_error("Validazione dovrebbe fallire per simbolo invalido")
        
    except Exception as e:
        print_error(f"Errore nella validazione parametri: {e}")
        return False
    
    # Test profili
    try:
        original_max = config.trading.max_order_value_usdt
        load_profile("conservative")
        if config.trading.max_order_value_usdt != original_max:
            print_success("Caricamento profilo 'conservative' riuscito")
        else:
            print_warning("Profilo 'conservative' non ha modificato la configurazione")
    except Exception as e:
        print_error(f"Errore nel caricamento profilo: {e}")
        return False
    
    return True

def test_ollama_connection():
    """Testa la connessione a Ollama."""
    print_test_header("Connessione Ollama")
    
    try:
        import requests
        
        # Test connessione base
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print_success("Ollama è in esecuzione")
            
            # Controlla se il modello è disponibile
            models = response.json().get('models', [])
            model_names = [model.get('name', '') for model in models]
            
            target_model = config.llm.model_name
            if any(target_model in name for name in model_names):
                print_success(f"Modello {target_model} trovato")
            else:
                print_warning(f"Modello {target_model} non trovato")
                print_info(f"Modelli disponibili: {', '.join(model_names)}")
                print_info(f"Per installare il modello: ollama pull {target_model}")
        else:
            print_error(f"Ollama non risponde (status: {response.status_code})")
            return False
            
    except requests.exceptions.ConnectionError:
        print_error("Impossibile connettersi a Ollama")
        print_info("Assicurati che Ollama sia in esecuzione: ollama serve")
        return False
    except Exception as e:
        print_error(f"Errore nella connessione a Ollama: {e}")
        return False
    
    return True

async def test_autogen_071():
    """Testa l'importazione e configurazione di AutoGen 0.7.1."""
    print_test_header("AutoGen 0.7.1")
    
    try:
        from autogen_agentchat.agents import AssistantAgent
        from autogen_ext.models.openai import OpenAIChatCompletionClient
        from autogen_ext.models.openai._openai_client import ModelInfo
        print_success("AutoGen 0.7.1 importato correttamente")
        
        # Test configurazione client con model_info per modelli non-OpenAI
        model_info = ModelInfo(
            family="qwen2.5",
            vision=False,
            function_calling=True,
            json_output=True
        )
        
        model_client = OpenAIChatCompletionClient(
            model=config.llm.model_name,
            base_url=config.llm.base_url,
            api_key="ollama",
            model_info=model_info
        )
        print_success("Client modello creato")
        
        # Test creazione agente
        assistant = AssistantAgent(
            name="TestAssistant",
            model_client=model_client,
            system_message="You are a test agent for the trading system."
        )
        print_success("Agente AssistantAgent creato correttamente")
        
        # Test semplice senza eseguire chat effettiva
        print_success("Test AutoGen 0.7.1 completato")
        
        # Chiudi il client
        await model_client.close()
        
    except ImportError as e:
        print_error(f"Errore nell'importazione di AutoGen 0.7.1: {e}")
        print_info("Installa AutoGen 0.7.1: pip install autogen-agentchat autogen-ext")
        return False
    except Exception as e:
        print_error(f"Errore nella configurazione AutoGen 0.7.1: {e}")
        return False
    
    return True

async def run_all_tests():
    """Esegue tutti i test del sistema."""
    print(f"{TestColors.PURPLE}{TestColors.BOLD}")
    print("🚀 AVVIO TEST SUITE AGENTE TRADING AUTOGEN 0.7.1")
    print("=" * 60)
    print(f"{TestColors.END}")
    
    # Test sincroni
    sync_tests = [
        ("Configurazione Ambiente", test_environment_setup),
        ("Strumenti Binance", test_binance_tools),
        ("Sistema Configurazione", test_configuration),
        ("Connessione Ollama", test_ollama_connection)
    ]
    
    results = []
    
    # Esegui test sincroni
    for test_name, test_func in sync_tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print_error(f"Errore critico in {test_name}: {e}")
            results.append((test_name, False))
    
    # Esegui test asincrono AutoGen
    try:
        result = await test_autogen_071()
        results.append(("AutoGen 0.7.1", result))
    except Exception as e:
        print_error(f"Errore critico in AutoGen 0.7.1: {e}")
        results.append(("AutoGen 0.7.1", False))
    
    # Riassunto risultati
    print(f"\n{TestColors.PURPLE}{TestColors.BOLD}📊 RIASSUNTO RISULTATI{TestColors.END}")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        if result:
            print_success(f"{test_name}: PASSATO")
            passed += 1
        else:
            print_error(f"{test_name}: FALLITO")
    
    print(f"\n{TestColors.BOLD}Risultato finale: {passed}/{total} test passati{TestColors.END}")
    
    if passed == total:
        print(f"{TestColors.GREEN}{TestColors.BOLD}🎉 TUTTI I TEST PASSATI! Il sistema è pronto per l'uso.{TestColors.END}")
    else:
        print(f"{TestColors.YELLOW}{TestColors.BOLD}⚠️  Alcuni test sono falliti. Controlla la configurazione.{TestColors.END}")
    
    # Suggerimenti
    print(f"\n{TestColors.CYAN}💡 PROSSIMI PASSI:{TestColors.END}")
    if passed == total:
        print("   1. Esegui 'python main.py' per avviare l'agente")
        print("   2. Oppure 'python example_usage.py' per le demo")
    else:
        print("   1. Risolvi i problemi evidenziati nei test")
        print("   2. Assicurati che Ollama sia in esecuzione")
        print("   3. Verifica le chiavi API nel file .env")
        print("   4. Installa le dipendenze mancanti")
        print("   5. Installa AutoGen 0.7.1: pip install autogen-agentchat autogen-ext")
    
    return passed == total

async def main():
    """Funzione principale asincrona."""
    success = await run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)