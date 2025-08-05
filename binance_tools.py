import os
from binance.client import Client
from binance.exceptions import BinanceAPIException
import json

# Inizializza il client di Binance usando le chiavi dalle variabili d'ambiente
try:
    # Controlla se siamo in modalità testnet
    testnet = os.environ.get('BINANCE_TESTNET', 'False').lower() == 'true'
    
    if testnet:
        # Usa l'endpoint testnet
        client = Client(
            os.environ.get('BINANCE_API_KEY'), 
            os.environ.get('BINANCE_SECRET_KEY'),
            testnet=True
        )
        print("⚠️  MODALITÀ TESTNET ATTIVA - Nessun trading reale verrà eseguito")
    else:
        # Usa l'endpoint di produzione
        client = Client(
            os.environ.get('BINANCE_API_KEY'), 
            os.environ.get('BINANCE_SECRET_KEY')
        )
        print("🔴 MODALITÀ PRODUZIONE ATTIVA - Trading reale abilitato")
        
except Exception as e:
    print(f"Errore durante l'inizializzazione del client Binance: {e}")
    client = None

def get_account_balance(asset: str) -> str:
    """
    Recupera il saldo disponibile per un asset specifico nel conto spot di Binance.
    :param asset: Il simbolo dell'asset da controllare (es. 'USDT', 'BTC').
    :return: Una stringa JSON con i dettagli del saldo o un messaggio di errore.
    """
    if not client:
        return json.dumps({"error": "Il client Binance non è inizializzato."})
    try:
        balance = client.get_asset_balance(asset=asset)
        return json.dumps(balance)
    except BinanceAPIException as e:
        return json.dumps({"error": f"Errore API Binance: {e}"})
    except Exception as e:
        return json.dumps({"error": f"Errore imprevisto: {e}"})

def get_symbol_price(symbol: str) -> str:
    """
    Ottiene il prezzo di mercato più recente per una specifica coppia di trading.
    :param symbol: La coppia di trading (es. 'BTCUSDT').
    :return: Una stringa JSON con il prezzo del simbolo o un messaggio di errore.
    """
    if not client:
        return json.dumps({"error": "Il client Binance non è inizializzato."})
    try:
        ticker = client.get_symbol_ticker(symbol=symbol)
        return json.dumps(ticker)
    except BinanceAPIException as e:
        return json.dumps({"error": f"Errore API Binance: {e}"})
    except Exception as e:
        return json.dumps({"error": f"Errore imprevisto: {e}"})

def place_market_buy_order(symbol: str, quote_order_qty: float) -> str:
    """
    Invia un ordine di acquisto a mercato per un importo specifico della valuta di quotazione.
    :param symbol: La coppia di trading (es. 'BTCUSDT').
    :param quote_order_qty: L'importo della valuta di quotazione da spendere (es. 50 per 50 USDT).
    :return: Una stringa JSON con la conferma dell'ordine o un messaggio di errore.
    """
    if not client:
        return json.dumps({"error": "Il client Binance non è inizializzato."})
    try:
        order = client.order_market_buy(symbol=symbol, quoteOrderQty=quote_order_qty)
        return json.dumps(order)
    except BinanceAPIException as e:
        return json.dumps({"error": f"Errore API Binance: {e}"})
    except Exception as e:
        return json.dumps({"error": f"Errore imprevisto: {e}"})

def place_market_sell_order(symbol: str, quantity: float) -> str:
    """
    Invia un ordine di vendita a mercato per una quantità specifica della valuta di base.
    :param symbol: La coppia di trading (es. 'BTCUSDT').
    :param quantity: La quantità della valuta di base da vendere (es. 0.001 per 0.001 BTC).
    :return: Una stringa JSON con la conferma dell'ordine o un messaggio di errore.
    """
    if not client:
        return json.dumps({"error": "Il client Binance non è inizializzato."})
    try:
        order = client.order_market_sell(symbol=symbol, quantity=quantity)
        return json.dumps(order)
    except Exception as e:
        return json.dumps({"error": f"Errore imprevisto: {e}"})

def get_account_info() -> str:
    """
    Recupera informazioni generali sul conto.
    :return: Una stringa JSON con le informazioni del conto o un messaggio di errore.
    """
    if not client:
        return json.dumps({"error": "Il client Binance non è inizializzato."})
    try:
        account_info = client.get_account()
        # Filtra solo le informazioni essenziali per ridurre il rumore
        filtered_info = {
            "accountType": account_info.get("accountType"),
            "canTrade": account_info.get("canTrade"),
            "canWithdraw": account_info.get("canWithdraw"),
            "canDeposit": account_info.get("canDeposit"),
            "balances": [b for b in account_info.get("balances", []) if float(b["free"]) > 0 or float(b["locked"]) > 0]
        }
        return json.dumps(filtered_info)
    except BinanceAPIException as e:
        return json.dumps({"error": f"Errore API Binance: {e}"})
    except Exception as e:
        return json.dumps({"error": f"Errore imprevisto: {e}"})

def get_24hr_ticker(symbol: str) -> str:
    """
    Ottiene le statistiche di trading delle ultime 24 ore per un simbolo.
    :param symbol: La coppia di trading (es. 'BTCUSDT').
    :return: Una stringa JSON con le statistiche 24h o un messaggio di errore.
    """
    if not client:
        return json.dumps({"error": "Il client Binance non è inizializzato."})
    try:
        ticker = client.get_ticker(symbol=symbol)
        return json.dumps(ticker)
    except BinanceAPIException as e:
        return json.dumps({"error": f"Errore API Binance: {e}"})
    except Exception as e:
        return json.dumps({"error": f"Errore imprevisto: {e}"})