#!/usr/bin/env python3
"""
AutoGen Trading Bot - Sistema di Trading Algoritmico Avanzato
Architettura August 2025 con visualizzazione 3D e osservabilità completa
Compatibile con AutoGen 0.7.1
"""

import asyncio
import os
import threading
import logging
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import json

# AutoGen 0.7.1 imports
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo

# Import moduli locali - Architettura August 2025
from config import config
from agent_observer import AgentObserver, EventType
from event_bus_advanced import EventBusAdvanced
from portfolio_tracker import PortfolioTracker
from autogen_integration import AutoGenEventBusIntegration
from dotenv import load_dotenv
from binance_tools import get_account_balance, get_symbol_price, place_market_buy_order, place_market_sell_order, get_account_info, get_24hr_ticker

# Configurazione logging avanzata con supporto UTF-8
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot_advanced.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# Configura stream handlers per UTF-8
for handler in logging.getLogger().handlers:
    if hasattr(handler, 'stream'):
        handler.stream.reconfigure(encoding='utf-8')

logger = logging.getLogger(__name__)

# 1. Carica le variabili d'ambiente dal file .env
load_dotenv()

# Configurazione già importata come istanza globale
logger.info(f"🔧 Configurazione caricata: {config.trading.max_open_positions} posizioni max")

async def create_trading_tools():
    """Crea gli strumenti di trading come funzioni async"""
    
    async def get_account_balance_async(asset: str) -> str:
        """Recupera il saldo disponibile per un asset specifico (es. 'USDT')."""
        return get_account_balance(asset)
    
    async def get_symbol_price_async(symbol: str) -> str:
        """Ottiene il prezzo di mercato più recente per una coppia di trading (es. 'BTCUSDT')."""
        return get_symbol_price(symbol)
    
    async def place_market_buy_order_async(symbol: str, quote_amount: float) -> str:
        """Invia un ordine di acquisto a mercato per un importo specifico della valuta di quotazione."""
        return place_market_buy_order(symbol, quote_amount)
    
    async def place_market_sell_order_async(symbol: str, base_amount: float) -> str:
        """Invia un ordine di vendita a mercato per una quantità specifica della valuta di base."""
        return place_market_sell_order(symbol, base_amount)
    
    async def get_account_info_async() -> str:
        """Recupera informazioni generali sul conto inclusi tutti i saldi."""
        return get_account_info()
    
    async def get_24hr_ticker_async(symbol: str) -> str:
        """Ottiene le statistiche di trading delle ultime 24 ore per un simbolo."""
        return get_24hr_ticker(symbol)
    
    return [
        get_account_balance_async,
        get_symbol_price_async,
        place_market_buy_order_async,
        place_market_sell_order_async,
        get_account_info_async,
        get_24hr_ticker_async
    ]

async def start_event_bus_server():
    """Avvia il server Event Bus in un thread separato"""
    def run_server():
        start_event_bus(host="localhost", port=8001)
    
    thread = threading.Thread(target=run_server, daemon=True)
    thread.start()
    print("🚀 Event Bus avviato su http://localhost:8001")
    
    # Aspetta un momento per assicurarsi che il server sia avviato
    await asyncio.sleep(2)


async def main():
    """Funzione principale del trading bot con architettura August 2025"""
    # Componenti del sistema
    observer: Optional[AgentObserver] = None
    event_bus: Optional[EventBusAdvanced] = None
    portfolio_tracker: Optional[PortfolioTracker] = None
    integration: Optional[AutoGenEventBusIntegration] = None
    
    try:
        logger.info("🚀 Avvio AutoGen Trading Bot - Architettura August 2025")
        logger.info("🎯 Sistema di visualizzazione 3D e osservabilità avanzata")
        
        # 1. Inizializza Portfolio Tracker
        logger.info("💼 Inizializzazione Portfolio Tracker...")
        portfolio_tracker = PortfolioTracker()
        
        # 2. Inizializza Agent Observer
        logger.info("🔍 Inizializzazione Agent Observer...")
        observer = AgentObserver()
        
        # 3. Inizializza Event Bus Avanzato
        logger.info("📡 Inizializzazione Event Bus Avanzato...")
        event_bus = EventBusAdvanced(host="localhost", port=8001)
        
        # 4. Collega i componenti
        event_bus.set_observer(observer)
        event_bus.set_portfolio_tracker(portfolio_tracker)
        
        # 5. Avvia Event Bus in background
        logger.info("🌐 Avvio Event Bus Server...")
        event_bus_task = asyncio.create_task(event_bus.start_server())
        
        # Attendi un momento per l'avvio del server
        await asyncio.sleep(2)
        
        # 6. Configurazione del client LLM aggiornata per AutoGen 0.7.1
        use_ollama = os.getenv('USE_OLLAMA', 'false').lower() == 'true'
        openai_key = os.getenv('OPENAI_API_KEY')
        
        if use_ollama or not openai_key:
            logger.info(f"🤖 Configurazione LLM: Ollama - {config.llm.ollama_model}")
            # Usa Ollama
            model_info = ModelInfo(
                family="qwen",
                vision=False,
                function_calling=True,
                json_output=True
            )
            
            model_client = OpenAIChatCompletionClient(
                 model=config.llm.ollama_model,
                 base_url=config.llm.ollama_base_url,
                 api_key="ollama",  # Ollama non richiede una vera API key
                 model_info=model_info,
                 timeout=config.llm.timeout,
                 max_tokens=config.llm.max_tokens
             )
        else:
            logger.info(f"🤖 Configurazione LLM: OpenAI - {config.llm.model}")
            # Usa OpenAI
            model_info = ModelInfo(
                family=config.llm.model.split('-')[0] if '-' in config.llm.model else "gpt",
                vision=False,
                function_calling=True,
                json_output=True
            )
            
            model_client = OpenAIChatCompletionClient(
                model=config.llm.model,
                base_url=config.llm.base_url,
                api_key=openai_key,
                model_info=model_info,
                timeout=config.llm.timeout,
            max_tokens=config.llm.max_tokens
        )
        
        logger.info("🔧 Creazione strumenti di trading...")
        # Creazione degli strumenti di trading
        trading_tools = await create_trading_tools()
        
        logger.info("🤖 Creazione agente assistente...")
        # Creazione dell'agente assistente con configurazione avanzata
        assistant = AssistantAgent(
            name=config.agent.assistant_name,
            model_client=model_client,
            tools=trading_tools,
            system_message="""
            Sei un assistente di trading esperto con capacità di osservabilità avanzata.
            
            ARCHITETTURA AUGUST 2025:
            - Sistema di visualizzazione 3D in tempo reale
            - Osservabilità completa di tutti gli eventi
            - Portfolio tracking con P&L real-time
            - Event Bus per comunicazione multi-canale
            
            RESPONSABILITÀ:
            - Analizzare i mercati delle criptovalute con dati real-time
            - Fornire consigli di trading basati su analisi tecnica avanzata
            - Eseguire operazioni di trading con tracciamento completo
            - Gestire il rischio con monitoraggio continuo
            - Emettere eventi per la visualizzazione 3D
            
            REGOLE IMPORTANTI:
            - Ogni azione genera eventi osservabili
            - Usa sempre gli strumenti per dati aggiornati
            - Rispetta i limiti di rischio configurati
            - Fornisci spiegazioni dettagliate per ogni decisione
            - Mantieni traccia del P&L in tempo reale
            
            STRUMENTI DISPONIBILI:
            - get_account_info: Informazioni account Binance
            - get_symbol_ticker: Dati ticker per simboli
            - get_symbol_price: Prezzo corrente di un simbolo
            - place_market_buy_order: Ordine di acquisto a mercato
            - place_market_sell_order: Ordine di vendita a mercato
            - get_account_balance: Saldo account per asset specifico
            
            Rispondi sempre in italiano con dettagli tecnici appropriati.
            """,
            description="Assistente di trading specializzato per Binance con capacità di analisi avanzate"
        )
        
        # 7. Registra l'agente nell'observer
        observer.register_agent(config.agent.assistant_name, "AssistantAgent")
        logger.info("🎯 Agente TradingAssistant registrato con osservabilità")
        
        # 8. Crea integrazione AutoGen con observer
        from event_bus import ConnectionManager
        connection_manager = ConnectionManager()
        integration = AutoGenEventBusIntegration(connection_manager)
        
        # 9. Wrappa l'agente per l'osservabilità
        observable_assistant = integration.wrap_agent(assistant)
        
        # 10. Avvia monitoraggio stato sistema
        logger.info("📊 Avvio monitoraggio stato sistema...")
        monitoring_task = asyncio.create_task(observer.start_status_monitoring(30))
        
        # 11. Emetti evento di avvio sistema
        await observer.emit_custom_event(
            EventType.SYSTEM_STATUS,
            payload={
                "status": "system_started",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "components": {
                    "observer": True,
                    "event_bus": True,
                    "portfolio_tracker": True,
                    "trading_agent": True
                },
                "config": {
                    "paper_trading": config.trading.paper_trading,
                    "min_order_value": config.trading.min_order_value_usdt,
                    "max_order_value": config.trading.max_order_value_usdt
                }
            }
        )
        
        logger.info("👥 Creazione team di chat...")
        # Creazione del team di chat osservabile
        team = RoundRobinGroupChat(
            participants=[observable_assistant],
            max_turns=config.agent.max_round
        )
        
        # Avvia l'integrazione
        await integration.start()
        
        # Stampa informazioni di stato
        print("\n" + "=" * 80)
        print("🎮 AUTOGEN TRADING BOT - ARCHITETTURA AUGUST 2025")
        print("=" * 80)
        print("🏗️ Componenti Attivi:")
        print("   ✅ Agent Observer - Sistema di osservabilità avanzata")
        print("   ✅ Event Bus Advanced - Comunicazione real-time WebSocket")
        print("   ✅ Portfolio Tracker - Monitoraggio P&L in tempo reale")
        print("   ✅ Trading Assistant - Agente con capacità avanzate")
        print("\n🌐 Interfacce Disponibili:")
        print("   🖥️ Mission Control 2D: http://localhost:8001")
        print("   🎯 Neuralscape 3D: http://localhost:8001/ws/neuralscape")
        print("   💰 P&L Dashboard: http://localhost:8001/ws/pnl_dashboard")
        print("   📊 System Status: http://localhost:8001/system-status")
        print("\n📊 Stato Sistema:")
        print(f"   • Modalità: {config.trading.paper_trading and 'PAPER TRADING' or 'PRODUZIONE'}")
        print(f"   • Limite ordini: {config.trading.min_order_value_usdt} - {config.trading.max_order_value_usdt} USDT")
        print(f"   • Simboli supportati: {len(config.trading.supported_symbols)} coppie")
        print(f"   • Stop Loss: {config.trading.stop_loss_percentage}% | Take Profit: {config.trading.take_profit_percentage}%")
        
        print("\n🎯 Comandi Disponibili:")
        examples = [
            "Mostra il mio saldo USDT",
            "Qual è il prezzo attuale di BTCUSDT?",
            "Analizza il mercato per ETHUSDT con visualizzazione 3D",
            "Mostra il mio portfolio e P&L",
            "Compra 50 USDT di BTC" + (" (PAPER TRADING)" if config.trading.paper_trading else " (ATTENZIONE: REALE!)"),
            "Mostra lo stato degli agenti",
            "Mostra statistiche di performance"
        ]
        
        for i, example in enumerate(examples, 1):
            print(f"   {i}. {example}")
        
        print("\n" + "=" * 80)
        print("💬 Digita 'exit' per uscire o inizia a fare domande sul trading.")
        print("=" * 80)
        
        # Messaggio iniziale del sistema
        initial_task = f"""
Ciao! Sono il tuo assistente di trading AutoGen 2025 con architettura avanzata! 🚀

Sono configurato per operare in modalità {config.trading.paper_trading and 'PAPER TRADING (sicura)' or 'PRODUZIONE (reale)'}.

Nuove capacità August 2025:
• Visualizzazione 3D in tempo reale (Neuralscape)
• Osservabilità completa di tutti gli eventi
• Portfolio tracking con P&L real-time
• Event Bus avanzato per comunicazione multi-canale
• Monitoraggio stato sistema continuo

Posso aiutarti con:
• Analisi di mercato in tempo reale
• Gestione del portafoglio con tracking avanzato
• Esecuzione ordini intelligenti con osservabilità
• Monitoraggio rischi continuo
• Strategie di trading con visualizzazione 3D

Cosa vorresti fare oggi? Sono qui per aiutarti a navigare i mercati delle criptovalute con la massima osservabilità!
"""
        
        # Emetti evento di inizio conversazione
        await observer.emit_custom_event(
            EventType.CONVERSATION_START,
            agent_name=config.agent.assistant_name,
            payload={"interface": "console", "timestamp": datetime.now(timezone.utc).isoformat()}
        )
        
        logger.info("🎮 Avvio interfaccia console...")
        # Avvio dell'interfaccia console
        await Console(team.run_stream(task=initial_task))
        
    except KeyboardInterrupt:
        logger.info("👋 Interruzione utente ricevuta")
        print("\n👋 Arrivederci! Trading bot terminato dall'utente.")
        
        # Emetti evento di arresto
        if observer:
            await observer.emit_custom_event(
                EventType.CONVERSATION_END,
                payload={"reason": "user_interrupt", "timestamp": datetime.now(timezone.utc).isoformat()}
            )
        
    except Exception as e:
        logger.error(f"❌ Errore critico: {e}", exc_info=True)
        print(f"\n❌ Errore critico: {e}")
        print("🔍 Controlla i log per dettagli completi.")
        print("🔧 Verifica la configurazione e riprova.")
        
        # Emetti evento di errore
        if observer:
            await observer.emit_custom_event(
                EventType.ERROR,
                payload={"error": str(e), "context": "main_function", "timestamp": datetime.now(timezone.utc).isoformat()}
            )
        raise
        
    finally:
        logger.info("🧹 Pulizia risorse...")
        
        # Ferma i task in background
        if 'monitoring_task' in locals():
            monitoring_task.cancel()
        
        if 'event_bus_task' in locals():
            event_bus_task.cancel()
        
        # Ferma Event Bus
        if event_bus:
            await event_bus.stop_server()
        
        # Chiudi integrazione
        if integration:
            try:
                await integration.stop()
                logger.info("✅ Integrazione fermata correttamente")
            except:
                logger.warning("⚠️ Errore durante la pulizia dell'integrazione")
        
        print("\n🔒 Sistema terminato in sicurezza.")
        logger.info("🏁 Shutdown completato - Architettura August 2025")

# 5. Esempi di comandi predefiniti
def run_example_commands():
    """Esegue alcuni comandi di esempio per dimostrare le capacità dell'agente."""
    examples = [
        "Mostrami il mio saldo in USDT",
        "Qual è il prezzo attuale di Bitcoin?",
        "Mostrami le informazioni del mio conto",
        "Controlla il mio saldo in USDT, poi compra 25$ di ETH",
        "Mostrami le statistiche 24h per BTCUSDT"
    ]
    
    print("🎯 Esempi di comandi che puoi usare:")
    for i, example in enumerate(examples, 1):
        print(f"   {i}. {example}")
    print()

if __name__ == "__main__":
    # Mostra esempi di comandi
    run_example_commands()
    
    # Avvia l'applicazione principale
    asyncio.run(main())