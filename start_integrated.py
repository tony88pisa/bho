#!/usr/bin/env python3
"""
Script di Avvio Integrato

Avvia Event Bus e Trading Bot nello stesso processo per garantire
la corretta comunicazione tra i componenti.
"""

import asyncio
import threading
import uvicorn
from event_bus import app, connection_manager, event_observer
from main import main as trading_main


def print_banner():
    """Stampa il banner di avvio"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║        🚀 AutoGen Trading Bot - Versione Integrata          ║
    ║                                                              ║
    ║  Sistema di Trading Algoritmico Multi-Agente                ║
    ║  con Visualizzazione in Tempo Reale                         ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def start_event_bus_server():
    """Avvia il server Event Bus in un thread separato"""
    def run_server():
        uvicorn.run(
            app,
            host="localhost",
            port=8001,
            log_level="info"
        )
    
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    print("✅ Event Bus avviato su http://localhost:8001")
    return server_thread


async def start_trading_bot_with_events():
    """Avvia il trading bot con integrazione eventi"""
    print("🤖 Avvio Trading Bot con Event Bus integrato...")
    
    # Importa le classi necessarie
    from autogen_integration import AutoGenEventBusIntegration
    from autogen_agentchat.agents import AssistantAgent
    from autogen_agentchat.teams import RoundRobinGroupChat
    from autogen_ext.models.openai import OpenAIChatCompletionClient
    from autogen_agentchat.ui import Console
    from binance_tools import (
        get_account_balance, get_symbol_price, place_market_buy_order,
        place_market_sell_order, get_account_info, get_24hr_ticker
    )
    from config import config
    
    # Funzioni asincrone per AutoGen
    async def get_account_balance_async(asset: str = "USDT") -> str:
        return get_account_balance(asset)
    
    async def get_symbol_price_async(symbol: str = "BTCUSDT") -> str:
        return get_symbol_price(symbol)
    
    async def place_market_buy_order_async(symbol: str, quantity: float) -> str:
        return place_market_buy_order(symbol, quantity)
    
    async def place_market_sell_order_async(symbol: str, quantity: float) -> str:
        return place_market_sell_order(symbol, quantity)
    
    async def get_account_info_async() -> str:
        return get_account_info()
    
    async def get_24hr_ticker_async(symbol: str = "BTCUSDT") -> str:
        return get_24hr_ticker(symbol)
    
    # Strumenti di trading
    trading_tools = [
        get_account_balance_async,
        get_symbol_price_async,
        place_market_buy_order_async,
        place_market_sell_order_async,
        get_account_info_async,
        get_24hr_ticker_async
    ]
    
    # Configurazione del client LLM per Ollama
    from autogen_ext.models.openai._openai_client import ModelInfo
    
    model_info = ModelInfo(
        family="qwen2.5",
        vision=False,
        function_calling=True,
        json_output=True
    )
    
    model_client = OpenAIChatCompletionClient(
        model=config.llm.ollama_model,
        base_url=config.llm.ollama_base_url,
        api_key="ollama",
        model_info=model_info
    )
    
    # Crea l'agente assistente
    assistant = AssistantAgent(
        name="TradingAssistant",
        model_client=model_client,
        tools=trading_tools,
        system_message=config.get_system_message()
    )
    
    # Crea integrazione Event Bus
    integration = AutoGenEventBusIntegration(connection_manager)
    
    # Wrappa l'agente per l'osservabilità
    observable_assistant = integration.wrap_agent(assistant)
    
    # Crea il team
    team = RoundRobinGroupChat([observable_assistant])
    
    # Avvia l'integrazione
    await integration.start()
    
    print("\n🤖 AutoGen Trading Bot Attivo con Osservabilità Integrata!")
    print("📡 Event Bus: http://localhost:8001")
    print("🎛️ Dashboard: http://localhost:8001")
    print("=" * 60)
    
    try:
        # Avvia la conversazione con cattura eventi
        task = "Ciao! Sono pronto ad aiutarti con il trading su Binance. Cosa vorresti fare oggi?"
        
        async for message in team.run_stream(task=task):
            # Cattura ogni messaggio/evento dal stream
            integration.capture_manual_event(message)
            
            # Stampa il messaggio per debug
            print(f"📨 Evento catturato: {type(message).__name__}")
            if hasattr(message, 'content'):
                print(f"   Contenuto: {message.content[:100]}...")
            
            # Simula una pausa per permettere la visualizzazione
            await asyncio.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n👋 Arrivederci! Trading bot terminato.")
    except Exception as e:
        print(f"\n❌ Errore: {e}")
        raise
    finally:
        await integration.stop()


async def main():
    """Funzione principale"""
    print_banner()
    
    # Avvia Event Bus in background
    server_thread = start_event_bus_server()
    
    # Aspetta che il server si avvii
    await asyncio.sleep(3)
    
    try:
        # Avvia il trading bot
        await start_trading_bot_with_events()
    except KeyboardInterrupt:
        print("\n👋 Sistema terminato dall'utente")
    except Exception as e:
        print(f"\n❌ Errore nel sistema: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())