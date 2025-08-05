#!/usr/bin/env python3
"""
Esempi di utilizzo dell'Agente di Trading AutoGen 0.7.1

Questo file dimostra come utilizzare l'agente di trading in modalità programmatica
invece che interattiva.
"""

import os
import asyncio
from dotenv import load_dotenv
import binance_tools
import time
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_agentchat.conditions import TextMentionTermination
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Funzioni asincrone per i tool
async def async_get_account_balance(asset: str):
    """Recupera il saldo disponibile per un asset specifico (es. 'USDT')."""
    return binance_tools.get_account_balance(asset)

async def async_get_symbol_price(symbol: str):
    """Ottiene il prezzo di mercato più recente per una coppia di trading (es. 'BTCUSDT')."""
    return binance_tools.get_symbol_price(symbol)

async def async_place_market_buy_order(symbol: str, quote_order_qty: float):
    """Invia un ordine di acquisto a mercato per un importo specifico della valuta di quotazione (es. 50 per 50 USDT)."""
    return binance_tools.place_market_buy_order(symbol, quote_order_qty)

async def async_place_market_sell_order(symbol: str, quantity: float):
    """Invia un ordine di vendita a mercato per una quantità specifica della valuta di base (es. 0.001 per 0.001 BTC)."""
    return binance_tools.place_market_sell_order(symbol, quantity)

async def async_get_account_info():
    """Recupera informazioni generali sul conto inclusi tutti i saldi."""
    return binance_tools.get_account_info()

async def async_get_24hr_ticker(symbol: str):
    """Ottiene le statistiche di trading delle ultime 24 ore per un simbolo (es. 'BTCUSDT')."""
    return binance_tools.get_24hr_ticker(symbol)

async def setup_agent():
    """Configura e inizializza l'agente di trading."""
    
    # Carica le variabili d'ambiente
    load_dotenv()
    
    # Configurazione del client LLM per Ollama
    from autogen_ext.models.openai._openai_client import ModelInfo
    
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
    
    # Inizializza l'agente
    assistant = AssistantAgent(
        name="BinanceTradingAssistant",
        model_client=model_client,
        system_message="""Sei un assistente di trading esperto e autonomo per l'exchange Binance. Il tuo obiettivo è assistere l'utente con le sue richieste di trading utilizzando gli strumenti forniti.

DEVI operare seguendo un ciclo rigoroso:
1. PENSIERO: Analizza la richiesta dell'utente e crea un piano dettagliato passo dopo passo per soddisfarla. Verbalizza questo piano.
2. AZIONE: Esegui il piano un passo alla volta, utilizzando solo gli strumenti disponibili.
3. OSSERVAZIONE: Dopo ogni azione, analizza il risultato (l'output dello strumento) e usalo per informare il tuo prossimo passo di pensiero. Se si verifica un errore, analizzalo e adatta il tuo piano di conseguenza.

Hai accesso ai seguenti strumenti. Devi usare la firma esatta della funzione per ogni chiamata:
- async_get_account_balance(asset: str): Recupera il saldo disponibile per un asset specifico.
- async_get_symbol_price(symbol: str): Ottiene il prezzo di mercato più recente per una coppia di trading.
- async_place_market_buy_order(symbol: str, quote_order_qty: float): Invia un ordine di acquisto a mercato per un importo specifico della valuta di quotazione (es. USDT).
- async_place_market_sell_order(symbol: str, quantity: float): Invia un ordine di vendita a mercato per una quantità specifica della valuta di base (es. BTC).
- async_get_account_info(): Recupera informazioni generali sul conto.
- async_get_24hr_ticker(symbol: str): Ottiene le statistiche di trading delle ultime 24 ore per un simbolo.

REGOLE E VINCOLI:
- Verifica SEMPRE di avere fondi sufficienti prima di tentare un'operazione di acquisto.
- Non fare supposizioni sui prezzi degli asset; ottieni SEMPRE il prezzo più recente utilizzando lo strumento appropriato.
- Comunica in modo chiaro e conciso. Riporta l'esito di ogni azione all'utente.
- Se l'utente chiede informazioni generali sul mercato o sui prezzi, usa gli strumenti appropriati per fornire dati aggiornati.
- Una volta che il compito richiesto è stato completato con successo e non sono necessarie ulteriori azioni, rispondi ESCLUSIVAMENTE con la parola 'TERMINATE'.
""",
        tools=[
            async_get_account_balance,
            async_get_symbol_price,
            async_place_market_buy_order,
            async_place_market_sell_order,
            async_get_account_info,
            async_get_24hr_ticker
        ]
    )
    
    return assistant

async def run_command(assistant, command, description=""):
    """Esegue un comando specifico con l'agente."""
    print(f"\n{'='*60}")
    print(f"🎯 {description if description else 'Eseguendo comando'}")
    print(f"📝 Comando: {command}")
    print(f"{'='*60}\n")
    
    try:
        # Crea un team con l'assistente
        termination = TextMentionTermination("TERMINATE")
        team = RoundRobinGroupChat([assistant], termination_condition=termination)
        
        # Esegui il comando
        result = await Console(team.run_stream(task=command))
        
    except Exception as e:
        print(f"❌ Errore durante l'esecuzione: {e}")
    
    print(f"\n{'='*60}\n")
    await asyncio.sleep(2)  # Pausa tra i comandi

async def demo_market_analysis():
    """Dimostra le capacità di analisi del mercato."""
    print("\n🔍 DEMO: Analisi del Mercato")
    print("============================\n")
    
    assistant = await setup_agent()
    
    commands = [
        ("Qual è il prezzo attuale di Bitcoin?", "Controllo prezzo BTC"),
        ("Mostrami le statistiche 24h per ETHUSDT", "Statistiche ETH 24h"),
        ("Controlla il prezzo di ADAUSDT", "Prezzo ADA"),
        ("Mostrami le statistiche 24h per BNBUSDT", "Statistiche BNB 24h")
    ]
    
    for command, description in commands:
        await run_command(assistant, command, description)

async def demo_account_management():
    """Dimostra le capacità di gestione del conto."""
    print("\n👤 DEMO: Gestione del Conto")
    print("============================\n")
    
    assistant = await setup_agent()
    
    commands = [
        ("Mostrami le informazioni del mio conto", "Informazioni conto"),
        ("Controlla il mio saldo in USDT", "Saldo USDT"),
        ("Mostrami il mio saldo in BTC", "Saldo BTC"),
        ("Controlla tutti i miei saldi disponibili", "Tutti i saldi")
    ]
    
    for command, description in commands:
        await run_command(assistant, command, description)

async def demo_trading_simulation():
    """Dimostra le capacità di trading (solo in testnet)."""
    print("\n💰 DEMO: Simulazione Trading (TESTNET)")
    print("=======================================\n")
    
    # Verifica che siamo in modalità testnet
    if os.environ.get('BINANCE_TESTNET', 'True').lower() != 'true':
        print("⚠️  ATTENZIONE: Non in modalità testnet. Demo saltata per sicurezza.")
        return
    
    assistant = await setup_agent()
    
    commands = [
        ("Controlla il mio saldo in USDT, poi dimmi se posso comprare 10$ di BTC", "Verifica fondi per BTC"),
        ("Mostrami il prezzo attuale di Ethereum e dimmi quanto ETH posso comprare con 25$", "Calcolo acquisto ETH"),
        # Nota: I comandi di trading effettivi sono commentati per sicurezza
        # ("Compra 10$ di BTC", "Acquisto BTC"),
        # ("Compra 25$ di ETH", "Acquisto ETH")
    ]
    
    for command, description in commands:
        await run_command(assistant, command, description)

async def demo_complex_scenarios():
    """Dimostra scenari complessi che richiedono multiple azioni."""
    print("\n🧠 DEMO: Scenari Complessi")
    print("===========================\n")
    
    assistant = await setup_agent()
    
    commands = [
        ("Analizza il mercato: mostrami i prezzi di BTC, ETH e BNB, poi dimmi quale ha avuto la migliore performance nelle ultime 24h", "Analisi comparativa mercato"),
        ("Controlla i miei saldi, poi dimmi quale criptovaluta posso comprare con 50$ e quale sarebbe la migliore scelta basata sulle performance 24h", "Strategia di investimento"),
        ("Mostrami un report completo del mio portafoglio: saldi, valore totale stimato in USDT e suggerimenti", "Report portafoglio")
    ]
    
    for command, description in commands:
        await run_command(assistant, command, description)

async def main():
    """Funzione principale per eseguire tutte le demo."""
    print("🤖 Demo Agente di Trading AutoGen 0.7.1")
    print("========================================\n")
    
    # Verifica prerequisiti
    if not os.environ.get('BINANCE_API_KEY') or not os.environ.get('BINANCE_SECRET_KEY'):
        print("❌ ERRORE: Chiavi API non configurate nel file .env")
        return
    
    print("✅ Chiavi API configurate")
    print(f"🔧 Modalità: {'TESTNET' if os.environ.get('BINANCE_TESTNET', 'True').lower() == 'true' else 'PRODUZIONE'}")
    
    try:
        # Esegui le demo
        await demo_market_analysis()
        await demo_account_management()
        await demo_trading_simulation()
        await demo_complex_scenarios()
        
        print("\n🎉 Tutte le demo completate con successo!")
        print("\n💡 Suggerimenti:")
        print("   - Modifica i comandi in questo file per testare scenari personalizzati")
        print("   - Usa 'python main.py' per la modalità interattiva")
        print("   - Ricorda di testare sempre in modalità testnet prima del trading reale")
        
    except Exception as e:
        print(f"❌ Errore durante l'esecuzione delle demo: {e}")
        print("💡 Assicurati che Ollama sia in esecuzione e che il modello sia installato")

if __name__ == "__main__":
    asyncio.run(main())