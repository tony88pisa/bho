#!/usr/bin/env python3
"""
Configurazione avanzata per l'Agente di Trading AutoGen 0.7.1

Questo file contiene tutte le configurazioni personalizzabili del sistema.
Aggiornato per AutoGen 0.7.1 e dipendenze più recenti (Agosto 2025).
"""

import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class LLMConfig:
    """Configurazione per il Large Language Model - AutoGen 0.7.1 compatible."""
    # Configurazione principale
    model: str = "gpt-4o-mini"  # Modello più recente e efficiente
    api_type: str = "openai"  # Supporta openai, azure, ollama
    base_url: Optional[str] = None  # Per provider personalizzati
    api_key: Optional[str] = None  # Caricata da env
    
    # Parametri di generazione
    temperature: float = 0.1  # Bassa temperatura per maggiore precisione
    max_tokens: int = 4096  # Aumentato per modelli più recenti
    top_p: float = 0.95
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    
    # Configurazioni avanzate
    timeout: int = 120  # Aumentato per modelli più complessi
    cache_seed: Optional[int] = 42
    stream: bool = False
    
    # Configurazione per Ollama (alternativa locale)
    ollama_model: str = "qwen2.5:7b"
    ollama_base_url: str = "http://localhost:11434/v1"
    
    def get_config_list(self) -> List[Dict[str, Any]]:
        """Restituisce la lista di configurazioni per AutoGen 0.7.1."""
        if self.api_type == "ollama":
            return [{
                "model": self.ollama_model,
                "base_url": self.ollama_base_url,
                "api_key": "ollama",
                "api_type": "openai",  # Ollama usa API compatibile OpenAI
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
                "timeout": self.timeout
            }]
        else:
            config = {
                "model": self.model,
                "api_type": self.api_type,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens,
                "top_p": self.top_p,
                "frequency_penalty": self.frequency_penalty,
                "presence_penalty": self.presence_penalty,
                "timeout": self.timeout
            }
            
            if self.api_key:
                config["api_key"] = self.api_key
            if self.base_url:
                config["base_url"] = self.base_url
                
            return [config]

@dataclass
class TradingConfig:
    """Configurazione per le operazioni di trading - Aggiornata 2025."""
    # Limiti di sicurezza
    max_order_value_usdt: float = 1000.0  # Massimo valore ordine in USDT
    min_order_value_usdt: float = 10.0    # Minimo valore ordine in USDT
    max_daily_loss_usdt: float = 5000.0   # Limite perdite giornaliere
    
    # Simboli supportati (aggiornati per il 2025)
    supported_symbols: List[str] = field(default_factory=lambda: [
        # Major cryptocurrencies
        'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'ADAUSDT',
        'DOTUSDT', 'LINKUSDT', 'AVAXUSDT', 'MATICUSDT', 'ATOMUSDT',
        # DeFi tokens
        'UNIUSDT', 'AAVEUSDT', 'COMPUSDT', 'MKRUSDT', 'SUSHIUSDT',
        # Layer 2 solutions
        'ARBUSDT', 'OPUSDT', 'LDOUSDT',
        # Meme coins (con cautela)
        'DOGEUSDT', 'SHIBUSDT',
        # Stablecoins pairs
        'BTCBUSD', 'ETHBUSD'
    ])
    
    # Modalità di trading
    testnet_mode: bool = True
    paper_trading: bool = False  # Simulazione senza API reali
    
    # Timeout e retry policy
    api_timeout: int = 45  # Aumentato per maggiore stabilità
    max_retries: int = 5   # Aumentato per resilienza
    retry_delay: float = 2.0  # Aumentato per evitare rate limiting
    exponential_backoff: bool = True
    
    # Risk management
    stop_loss_percentage: float = 0.05  # 5% stop loss
    take_profit_percentage: float = 0.10  # 10% take profit
    max_open_positions: int = 5
    
    # Market data
    price_update_interval: int = 5  # secondi
    use_websocket: bool = True  # Per aggiornamenti real-time

@dataclass
class AgentConfig:
    """Configurazione per gli agenti AutoGen 0.7.1."""
    # Configurazione Assistant Agent
    assistant_name: str = "BinanceTradingAssistant"
    assistant_system_message: Optional[str] = None  # Generato dinamicamente
    assistant_max_consecutive_auto_reply: int = 15  # Aumentato per conversazioni più complesse
    
    # Configurazione User Proxy Agent
    executor_name: str = "TradingExecutor"
    executor_human_input_mode: str = "NEVER"  # NEVER, TERMINATE, ALWAYS
    executor_max_consecutive_auto_reply: int = 15
    executor_code_execution_config: Dict[str, Any] = field(default_factory=lambda: {
        "work_dir": "trading_workspace",
        "use_docker": False,  # Disabilitato per semplicità
        "timeout": 60,
        "last_n_messages": 3
    })
    
    # Configurazione per Group Chat (multi-agent)
    enable_group_chat: bool = False
    max_round: int = 20
    speaker_selection_method: str = "auto"  # auto, manual, random, round_robin
    
    # Configurazione avanzata
    enable_function_calling: bool = True
    enable_code_execution: bool = True
    conversation_timeout: int = 600  # 10 minuti (aumentato)
    
    # Logging e debugging
    log_conversations: bool = True
    conversation_log_dir: str = "logs/conversations"
    
    # Configurazione per il caching
    enable_cache: bool = True
    cache_dir: str = ".cache/autogen"

@dataclass
class SecurityConfig:
    """Configurazione per la sicurezza del sistema - Aggiornata 2025."""
    # Validazione input
    validate_symbols: bool = True
    validate_amounts: bool = True
    validate_api_keys: bool = True
    
    # Logging avanzato
    log_api_calls: bool = True
    log_level: str = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    log_file_path: str = "logs/trading_bot.log"
    log_rotation: bool = True
    log_max_size_mb: int = 100
    log_backup_count: int = 5
    
    # Rate limiting avanzato
    max_requests_per_minute: int = 100  # Aumentato per API più moderne
    max_requests_per_second: int = 5
    rate_limit_strategy: str = "sliding_window"  # fixed_window, sliding_window
    
    # Sicurezza API
    api_key_rotation_days: int = 30
    require_ip_whitelist: bool = False
    allowed_ips: List[str] = field(default_factory=list)
    
    # Backup e recovery
    backup_env_file: bool = True
    backup_interval_hours: int = 24
    backup_retention_days: int = 30
    
    # Monitoring e alerting
    enable_monitoring: bool = True
    alert_on_large_orders: bool = True
    alert_threshold_usdt: float = 1000.0
    webhook_url: Optional[str] = None  # Per notifiche Discord/Slack
    
    # Encryption
    encrypt_sensitive_data: bool = True
    encryption_key_env: str = "TRADING_BOT_ENCRYPTION_KEY"

class ConfigManager:
    """Gestore centralizzato per tutte le configurazioni - AutoGen 0.7.1."""
    
    def __init__(self):
        self.llm = LLMConfig()
        self.trading = TradingConfig()
        self.agent = AgentConfig()
        self.security = SecurityConfig()
        
        # Carica configurazioni da variabili d'ambiente se disponibili
        self._load_from_env()
        
        # Crea directory necessarie
        self._create_directories()
    
    def _create_directories(self):
        """Crea le directory necessarie per il funzionamento del bot."""
        directories = [
            self.agent.conversation_log_dir,
            self.agent.cache_dir,
            self.agent.executor_code_execution_config["work_dir"],
            Path(self.security.log_file_path).parent,
            "logs",
            "data",
            "backups"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def _load_from_env(self):
        """Carica configurazioni dalle variabili d'ambiente - Aggiornato 2025."""
        
        # Configurazione LLM
        if os.getenv('OPENAI_API_KEY'):
            self.llm.api_key = os.getenv('OPENAI_API_KEY')
        if os.getenv('LLM_MODEL'):
            self.llm.model = os.getenv('LLM_MODEL')
        if os.getenv('LLM_API_TYPE'):
            self.llm.api_type = os.getenv('LLM_API_TYPE')
        if os.getenv('LLM_BASE_URL'):
            self.llm.base_url = os.getenv('LLM_BASE_URL')
        if os.getenv('LLM_TEMPERATURE'):
            self.llm.temperature = float(os.getenv('LLM_TEMPERATURE'))
        if os.getenv('LLM_MAX_TOKENS'):
            self.llm.max_tokens = int(os.getenv('LLM_MAX_TOKENS'))
        
        # Configurazione Trading
        if os.getenv('BINANCE_API_KEY'):
            os.environ['BINANCE_API_KEY'] = os.getenv('BINANCE_API_KEY')
        if os.getenv('BINANCE_SECRET_KEY'):
            os.environ['BINANCE_SECRET_KEY'] = os.getenv('BINANCE_SECRET_KEY')
        if os.getenv('MAX_ORDER_VALUE_USDT'):
            self.trading.max_order_value_usdt = float(os.getenv('MAX_ORDER_VALUE_USDT'))
        if os.getenv('MIN_ORDER_VALUE_USDT'):
            self.trading.min_order_value_usdt = float(os.getenv('MIN_ORDER_VALUE_USDT'))
        if os.getenv('BINANCE_TESTNET'):
            self.trading.testnet_mode = os.getenv('BINANCE_TESTNET').lower() == 'true'
        if os.getenv('PAPER_TRADING'):
            self.trading.paper_trading = os.getenv('PAPER_TRADING').lower() == 'true'
        
        # Configurazione Sicurezza
        if os.getenv('LOG_LEVEL'):
            self.security.log_level = os.getenv('LOG_LEVEL')
        if os.getenv('MAX_REQUESTS_PER_MINUTE'):
            self.security.max_requests_per_minute = int(os.getenv('MAX_REQUESTS_PER_MINUTE'))
        if os.getenv('WEBHOOK_URL'):
            self.security.webhook_url = os.getenv('WEBHOOK_URL')
        
        # Configurazione Agent
        if os.getenv('ENABLE_GROUP_CHAT'):
            self.agent.enable_group_chat = os.getenv('ENABLE_GROUP_CHAT').lower() == 'true'
    
    def get_llm_config_dict(self) -> Dict[str, Any]:
        """Restituisce la configurazione LLM per AutoGen 0.7.1."""
        config = {
            "config_list": self.llm.get_config_list(),
            "timeout": self.llm.timeout
        }
        
        if self.llm.cache_seed is not None:
            config["cache_seed"] = self.llm.cache_seed
            
        return config
    
    def get_agent_config_dict(self) -> Dict[str, Any]:
        """Restituisce la configurazione degli agenti per AutoGen 0.7.1."""
        return {
            "llm_config": self.get_llm_config_dict(),
            "max_consecutive_auto_reply": self.agent.assistant_max_consecutive_auto_reply,
            "human_input_mode": self.agent.executor_human_input_mode,
            "code_execution_config": self.agent.executor_code_execution_config if self.agent.enable_code_execution else False,
            "function_map": None,  # Sarà popolato dinamicamente
            "system_message": self.get_system_message()
        }
    
    def validate_trading_params(self, symbol: str, amount: float) -> tuple[bool, str]:
        """Valida i parametri di trading."""
        
        # Valida simbolo
        if self.security.validate_symbols and symbol not in self.trading.supported_symbols:
            return False, f"Simbolo {symbol} non supportato. Simboli supportati: {', '.join(self.trading.supported_symbols)}"
        
        # Valida importo
        if self.security.validate_amounts:
            if amount < self.trading.min_order_value_usdt:
                return False, f"Importo {amount} USDT troppo basso. Minimo: {self.trading.min_order_value_usdt} USDT"
            if amount > self.trading.max_order_value_usdt:
                return False, f"Importo {amount} USDT troppo alto. Massimo: {self.trading.max_order_value_usdt} USDT"
        
        return True, "Parametri validi"
    
    def get_system_message(self) -> str:
        """Genera il messaggio di sistema per l'agente basato sulla configurazione - AutoGen 0.7.1."""
        
        supported_symbols_str = ", ".join(self.trading.supported_symbols[:15])  # Primi 15 per brevità
        if len(self.trading.supported_symbols) > 15:
            supported_symbols_str += ", ..."
        
        mode_str = "TESTNET (nessun trading reale)"
        if self.trading.paper_trading:
            mode_str = "PAPER TRADING (simulazione)"
        elif not self.trading.testnet_mode:
            mode_str = "PRODUZIONE (trading reale) ⚠️"
        
        return f"""Sei un assistente di trading esperto e autonomo per l'exchange Binance, aggiornato per il 2025. 
Il tuo obiettivo è assistere l'utente con le sue richieste di trading utilizzando gli strumenti forniti.

🧠 METODOLOGIA DI LAVORO:
1. ANALISI: Esamina attentamente la richiesta dell'utente e il contesto di mercato
2. PIANIFICAZIONE: Crea un piano dettagliato passo dopo passo
3. ESECUZIONE: Implementa il piano utilizzando gli strumenti disponibili
4. VERIFICA: Controlla i risultati e adatta la strategia se necessario
5. REPORTING: Comunica chiaramente i risultati all'utente

🛠️ STRUMENTI DISPONIBILI:
- get_account_balance(asset: str): Recupera il saldo per un asset
- get_symbol_price(symbol: str): Ottiene il prezzo di mercato corrente
- place_market_buy_order(symbol: str, quote_order_qty: float): Ordine di acquisto a mercato
- place_market_sell_order(symbol: str, quantity: float): Ordine di vendita a mercato
- place_limit_order(symbol: str, side: str, quantity: float, price: float): Ordine limite
- get_account_info(): Informazioni generali del conto
- get_24hr_ticker(symbol: str): Statistiche 24h per un simbolo
- get_order_book(symbol: str, limit: int): Order book per analisi tecnica
- get_klines(symbol: str, interval: str, limit: int): Dati candlestick
- cancel_order(symbol: str, order_id: int): Cancella un ordine
- get_open_orders(symbol: str): Ordini aperti

⚡ REGOLE DI SICUREZZA:
- ✅ Verifica SEMPRE i fondi disponibili prima di operare
- ✅ Ottieni SEMPRE i prezzi aggiornati, non fare supposizioni
- ✅ Rispetta i limiti: Min {self.trading.min_order_value_usdt} USDT, Max {self.trading.max_order_value_usdt} USDT
- ✅ Stop Loss automatico al {self.trading.stop_loss_percentage*100}%
- ✅ Take Profit automatico al {self.trading.take_profit_percentage*100}%
- ✅ Massimo {self.trading.max_open_positions} posizioni aperte
- ✅ Limite perdite giornaliere: {self.trading.max_daily_loss_usdt} USDT

📊 CONFIGURAZIONE CORRENTE:
- Modalità: {mode_str}
- Simboli supportati: {supported_symbols_str}
- Risk Management: Attivo
- WebSocket: {'Attivo' if self.trading.use_websocket else 'Disattivo'}

💬 COMUNICAZIONE:
- Usa emoji per rendere i messaggi più chiari
- Riporta sempre l'esito delle operazioni
- In caso di errori, spiega cosa è successo e come procedere
- Termina con 'TERMINATE' solo quando il compito è completato

🎯 OBIETTIVO: Massimizzare i profitti minimizzando i rischi attraverso decisioni informate e tempestive.
"""
    
    def print_config_summary(self):
        """Stampa un riassunto della configurazione corrente - Aggiornato 2025."""
        print("\n🚀 Configurazione Trading Bot 2025")
        print("=" * 60)
        
        # Configurazione LLM
        print(f"🤖 LLM Configuration:")
        print(f"   Model: {self.llm.model} ({self.llm.api_type})")
        if self.llm.base_url:
            print(f"   Endpoint: {self.llm.base_url}")
        print(f"   Temperature: {self.llm.temperature}")
        print(f"   Max Tokens: {self.llm.max_tokens}")
        
        # Configurazione Trading
        print(f"\n💰 Trading Configuration:")
        mode = "TESTNET"
        if self.trading.paper_trading:
            mode = "PAPER TRADING"
        elif not self.trading.testnet_mode:
            mode = "🔴 PRODUZIONE"
        print(f"   Modalità: {mode}")
        print(f"   Limiti ordine: {self.trading.min_order_value_usdt} - {self.trading.max_order_value_usdt} USDT")
        print(f"   Limite perdite giornaliere: {self.trading.max_daily_loss_usdt} USDT")
        print(f"   Stop Loss: {self.trading.stop_loss_percentage*100}%")
        print(f"   Take Profit: {self.trading.take_profit_percentage*100}%")
        print(f"   Max posizioni aperte: {self.trading.max_open_positions}")
        print(f"   Simboli supportati: {len(self.trading.supported_symbols)} coppie")
        print(f"   WebSocket: {'✅' if self.trading.use_websocket else '❌'}")
        
        # Configurazione Agenti
        print(f"\n🤖 Agent Configuration:")
        print(f"   Assistant: {self.agent.assistant_name}")
        print(f"   Executor: {self.agent.executor_name}")
        print(f"   Max auto-reply: {self.agent.assistant_max_consecutive_auto_reply}")
        print(f"   Group Chat: {'✅' if self.agent.enable_group_chat else '❌'}")
        print(f"   Function Calling: {'✅' if self.agent.enable_function_calling else '❌'}")
        print(f"   Code Execution: {'✅' if self.agent.enable_code_execution else '❌'}")
        
        # Configurazione Sicurezza
        print(f"\n🛡️ Security Configuration:")
        print(f"   Log Level: {self.security.log_level}")
        print(f"   Rate Limit: {self.security.max_requests_per_minute} req/min")
        print(f"   Validazione: Simboli={'✅' if self.security.validate_symbols else '❌'}, Importi={'✅' if self.security.validate_amounts else '❌'}")
        print(f"   Monitoring: {'✅' if self.security.enable_monitoring else '❌'}")
        print(f"   Encryption: {'✅' if self.security.encrypt_sensitive_data else '❌'}")
        
        print("=" * 60 + "\n")
    
    def get_trading_summary(self) -> Dict[str, Any]:
        """Restituisce un riassunto delle configurazioni di trading."""
        return {
            "mode": "testnet" if self.trading.testnet_mode else "production",
            "paper_trading": self.trading.paper_trading,
            "limits": {
                "min_order_usdt": self.trading.min_order_value_usdt,
                "max_order_usdt": self.trading.max_order_value_usdt,
                "max_daily_loss_usdt": self.trading.max_daily_loss_usdt
            },
            "risk_management": {
                "stop_loss_pct": self.trading.stop_loss_percentage,
                "take_profit_pct": self.trading.take_profit_percentage,
                "max_positions": self.trading.max_open_positions
            },
            "supported_symbols": self.trading.supported_symbols,
            "websocket_enabled": self.trading.use_websocket
        }

# Istanza globale del gestore configurazioni
config = ConfigManager()

# Configurazioni predefinite per diversi scenari - Aggiornate 2025
CONFIG_PROFILES = {
    "conservative": {
        "max_order_value_usdt": 200.0,
        "min_order_value_usdt": 20.0,
        "max_daily_loss_usdt": 500.0,
        "temperature": 0.05,
        "stop_loss_percentage": 0.03,  # 3%
        "take_profit_percentage": 0.06,  # 6%
        "max_open_positions": 2,
        "supported_symbols": ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT']
    },
    "moderate": {
        "max_order_value_usdt": 1000.0,
        "min_order_value_usdt": 50.0,
        "max_daily_loss_usdt": 2000.0,
        "temperature": 0.1,
        "stop_loss_percentage": 0.05,  # 5%
        "take_profit_percentage": 0.10,  # 10%
        "max_open_positions": 5,
        "supported_symbols": None  # Tutti i simboli principali
    },
    "aggressive": {
        "max_order_value_usdt": 5000.0,
        "min_order_value_usdt": 100.0,
        "max_daily_loss_usdt": 10000.0,
        "temperature": 0.15,
        "stop_loss_percentage": 0.08,  # 8%
        "take_profit_percentage": 0.15,  # 15%
        "max_open_positions": 10,
        "supported_symbols": None  # Tutti i simboli
    },
    "demo": {
        "max_order_value_usdt": 100.0,
        "min_order_value_usdt": 10.0,
        "max_daily_loss_usdt": 200.0,
        "temperature": 0.1,
        "testnet_mode": True,
        "paper_trading": True,
        "stop_loss_percentage": 0.05,
        "take_profit_percentage": 0.10,
        "max_open_positions": 3
    },
    "scalping": {
        "max_order_value_usdt": 500.0,
        "min_order_value_usdt": 25.0,
        "max_daily_loss_usdt": 1000.0,
        "temperature": 0.05,
        "stop_loss_percentage": 0.02,  # 2%
        "take_profit_percentage": 0.03,  # 3%
        "max_open_positions": 8,
        "price_update_interval": 1,  # 1 secondo
        "use_websocket": True,
        "supported_symbols": ['BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'ADAUSDT']
    }
}

def load_profile(profile_name: str):
    """Carica un profilo di configurazione predefinito - Aggiornato 2025."""
    if profile_name not in CONFIG_PROFILES:
        available_profiles = ", ".join(CONFIG_PROFILES.keys())
        raise ValueError(f"Profilo '{profile_name}' non trovato. Profili disponibili: {available_profiles}")
    
    profile = CONFIG_PROFILES[profile_name]
    
    # Applica le configurazioni del profilo
    for key, value in profile.items():
        if hasattr(config.trading, key):
            setattr(config.trading, key, value)
        elif hasattr(config.llm, key):
            setattr(config.llm, key, value)
        elif hasattr(config.security, key):
            setattr(config.security, key, value)
        elif hasattr(config.agent, key):
            setattr(config.agent, key, value)
    
    print(f"✅ Profilo '{profile_name}' caricato con successo")
    print(f"📊 Configurazione: {profile_name.upper()}")
    config.print_config_summary()

def get_available_profiles() -> List[str]:
    """Restituisce la lista dei profili disponibili."""
    return list(CONFIG_PROFILES.keys())

def get_profile_description(profile_name: str) -> str:
    """Restituisce una descrizione del profilo."""
    descriptions = {
        "conservative": "🛡️ Profilo conservativo: bassi rischi, profitti moderati, ideale per principianti",
        "moderate": "⚖️ Profilo moderato: equilibrio tra rischio e rendimento, per trader intermedi",
        "aggressive": "🚀 Profilo aggressivo: alti rischi e potenziali alti rendimenti, per trader esperti",
        "demo": "🎮 Profilo demo: modalità sicura per testare strategie senza rischi reali",
        "scalping": "⚡ Profilo scalping: operazioni rapide e frequenti per piccoli profitti"
    }
    return descriptions.get(profile_name, "Descrizione non disponibile")

def create_custom_profile(name: str, config_dict: Dict[str, Any]):
    """Crea un profilo personalizzato."""
    CONFIG_PROFILES[name] = config_dict
    print(f"✅ Profilo personalizzato '{name}' creato con successo")

def export_current_config() -> Dict[str, Any]:
    """Esporta la configurazione corrente in formato dizionario."""
    return {
        "llm": {
            "model": config.llm.model,
            "api_type": config.llm.api_type,
            "temperature": config.llm.temperature,
            "max_tokens": config.llm.max_tokens
        },
        "trading": config.get_trading_summary(),
        "security": {
            "log_level": config.security.log_level,
            "validate_symbols": config.security.validate_symbols,
            "validate_amounts": config.security.validate_amounts
        }
    }

if __name__ == "__main__":
    # Test della configurazione aggiornata 2025
    print("🧪 Test Configurazione Trading Bot 2025")
    print("=" * 50)
    
    # Mostra configurazione corrente
    config.print_config_summary()
    
    # Test validazione
    print("\n🔍 Test Validazione:")
    test_cases = [
        ("BTCUSDT", 100.0),
        ("ETHUSDT", 50.0),
        ("INVALIDUSDT", 50.0),
        ("BTCUSDT", 5.0),  # Troppo basso
        ("BTCUSDT", 10000.0)  # Troppo alto
    ]
    
    for symbol, amount in test_cases:
        valid, msg = config.validate_trading_params(symbol, amount)
        status = "✅" if valid else "❌"
        print(f"   {status} {symbol}, {amount} USDT: {msg}")
    
    # Test profili
    print("\n🎭 Test Profili Disponibili:")
    for profile_name in get_available_profiles():
        description = get_profile_description(profile_name)
        print(f"   • {profile_name}: {description}")
    
    # Test caricamento profilo demo
    print("\n📋 Caricamento Profilo Demo:")
    load_profile("demo")
    
    # Test esportazione configurazione
    print("\n💾 Export Configurazione:")
    exported_config = export_current_config()
    print(f"   Configurazione esportata con {len(exported_config)} sezioni")
    
    # Test configurazione LLM
    print("\n🤖 Test Configurazione LLM:")
    llm_config = config.get_llm_config_dict()
    print(f"   Config list: {len(llm_config['config_list'])} provider(s)")
    print(f"   Timeout: {llm_config['timeout']}s")
    
    print("\n✅ Tutti i test completati con successo!")
    print("🚀 Sistema pronto per il trading!")