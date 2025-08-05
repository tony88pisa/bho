# AutoGen Trading Bot con Osservabilità 3D

Sistema di trading algoritmico avanzato per criptovalute con visualizzazione in tempo reale degli agenti AutoGen.

## 🚀 Caratteristiche Principali

### Core Trading
- **🧠 Ragionamento ReAct**: Ciclo Pensiero → Azione → Osservazione per decisioni trasparenti
- **🔒 Privacy Totale**: LLM eseguito localmente, chiavi API mai condivise
- **💰 Zero Costi di Inferenza**: Nessun costo per token con modello locale
- **🛡️ Sicurezza Avanzata**: Gestione sicura delle chiavi API e whitelist IP
- **⚡ Specializzato per Codice**: Utilizza DeepSeek-Coder per precisione massima
- **🔄 Modalità Testnet**: Testing sicuro senza rischi finanziari

### Osservabilità Avanzata (NUOVO! 🎯)
- **Event Bus in Tempo Reale**: Sistema nervoso per catturare tutti gli eventi degli agenti
- **Visualizzazione 3D**: "Neuralscape" per vedere gli agenti in azione
- **Mission Control 2D**: Dashboard di controllo e monitoraggio
- **WebSocket Communication**: Comunicazione bidirezionale in tempo reale
- **Agent State Tracking**: Tracciamento completo degli stati degli agenti

## 🏗️ Architettura a Tre Livelli

```
┌─────────────────────────────────────────────────────────────┐
│                    Livello 3: Frontend                     │
│  ┌─────────────────┐    ┌─────────────────────────────────┐ │
│  │  Mission Control│    │      Neuralscape 3D            │ │
│  │     (2D)        │    │   (Visualizzazione Agenti)     │ │
│  └─────────────────┘    └─────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │ WebSocket
┌─────────────────────────────────────────────────────────────┐
│                 Livello 2: Event Bus                       │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │  FastAPI + WebSocket Server + Event Observer           │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │ Event Stream
┌─────────────────────────────────────────────────────────────┐
│                Livello 1: AutoGen Core                     │
│  ┌─────────────────┐    ┌─────────────────────────────────┐ │
│  │  Trading Agents │    │     Binance Integration         │ │
│  │   (Wrapped)     │    │        (Tools)                  │ │
│  └─────────────────┘    └─────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Prerequisiti

### 1. Ollama e Modello LLM
```bash
# Installa Ollama
# Visita: https://ollama.ai/download

# Scarica il modello DeepSeek-Coder-V2-Lite-Instruct
ollama pull deepseek-coder-v2-lite-instruct

# Verifica che il modello sia installato
ollama list
```

### 2. Account Binance e Chiavi API
1. Crea un account su [Binance](https://www.binance.com)
2. Genera una nuova chiave API:
   - Vai su Account → API Management
   - Crea una nuova chiave API
   - **IMPORTANTE**: Abilita solo "Spot & Margin Trading"
   - **MAI abilitare "Enable Withdrawals"**
   - Configura whitelist IP per il tuo indirizzo

## 🚀 Installazione e Avvio

### Metodo 1: Avvio Sistema Completo (Raccomandato)

```bash
# 1. Installa le dipendenze
pip install -r requirements.txt

# 2. Configura l'ambiente (vedi sezione Configurazione)
# Crea file .env con le tue credenziali

# 3. Avvia tutto il sistema
python start_system.py
```

Questo script avvierà automaticamente:
- ✅ Event Bus (Backend)
- ✅ AutoGen Trading Bot
- ✅ Frontend React (opzionale)

### Metodo 2: Avvio Componenti Separati

#### Backend (Event Bus)
```bash
python event_bus.py
# Dashboard: http://localhost:8001
```

#### Trading Bot
```bash
python main.py
```

#### Frontend (opzionale)
```bash
cd frontend
npm install
npm start
# Interfaccia: http://localhost:3000
```

## ⚙️ Configurazione

### 1. File .env
Crea un file `.env` nella directory principale:
```env
BINANCE_API_KEY=your_api_key_here
BINANCE_SECRET_KEY=your_secret_key_here
BINANCE_TESTNET=true
OLLAMA_BASE_URL=http://localhost:11434/v1
MODEL_NAME=qwen2.5:7b
```

### 2. Ollama Setup
```bash
# Installa Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Scarica il modello (supporta tools)
ollama pull qwen2.5:7b

# Avvia il server
ollama serve
```

## 🎮 Utilizzo del Sistema

### 🚀 Avvio Rapido
```bash
python start_system.py
```

### 🎛️ Interfacce Disponibili

#### 1. Console Trading Bot
- **Accesso**: Terminale principale
- **Funzione**: Interazione diretta con gli agenti
- **Comandi**:
  - `"Mostra il mio portfolio"` - Visualizza saldo e posizioni
  - `"Analizza BTC/USDT"` - Analisi tecnica del pair
  - `"Compra 20 USDT di BTC"` - Ordine di acquisto (solo testnet)
  - `"Vendi 0.001 BTC"` - Ordine di vendita (solo testnet)
  - `"Mostra ordini aperti"` - Lista ordini attivi
  - `"exit"` - Termina il bot

#### 2. Event Bus Dashboard
- **Accesso**: http://localhost:8001
- **Funzione**: Monitoraggio eventi in tempo reale
- **Caratteristiche**:
  - 📡 Stream eventi live
  - 📊 Statistiche connessioni
  - 🔍 Log dettagliati

#### 3. Neuralscape 3D (Frontend)
- **Accesso**: http://localhost:3000
- **Funzione**: Visualizzazione 3D degli agenti
- **Caratteristiche**:
  - 🎯 Agenti in spazio 3D
  - 🔗 Connessioni tra agenti
  - 📈 Stati in tempo reale
  - 🎛️ Controlli interattivi

### 🧪 Test del Sistema

#### Test Completo
```bash
python test_integration.py
```

#### Test Componenti Singoli
```bash
# Test sistema base
python test_system.py

# Test Event Bus
python event_bus.py
# Poi visita: http://localhost:8001

# Test Frontend
cd frontend && npm start
# Poi visita: http://localhost:3000
```

### Esempi di Comandi

#### 📊 Controllo Saldi e Informazioni
```
"Mostrami il mio saldo in USDT"
"Quali sono le informazioni del mio conto?"
"Mostrami tutti i miei saldi"
```

#### 💹 Analisi Mercato
```
"Qual è il prezzo attuale di Bitcoin?"
"Mostrami le statistiche 24h per ETHUSDT"
"Controlla il prezzo di ADAUSDT"
```

#### 🛒 Trading (Solo in Testnet per Default)
```
"Compra 25$ di ETH"
"Controlla il mio saldo in USDT, poi compra 50$ di BTC"
"Vendi 0.001 BTC"
```

## 🔧 Architettura del Sistema

### Componenti Principali

1. **AssistantAgent** (Cervello)
   - Alimentato da DeepSeek-Coder-V2-Lite-Instruct
   - Esegue ragionamento ReAct
   - Pianifica e decide le azioni

2. **UserProxyAgent** (Esecutore)
   - Esegue le chiamate API
   - Gestisce l'interazione con Binance
   - Modalità completamente autonoma

3. **Binance Tools** (Strumenti)
   - `get_account_balance()`: Controllo saldi
   - `get_symbol_price()`: Prezzi di mercato
   - `place_market_buy_order()`: Ordini di acquisto
   - `place_market_sell_order()`: Ordini di vendita
   - `get_account_info()`: Informazioni conto
   - `get_24hr_ticker()`: Statistiche 24h

### Flusso ReAct

```
👤 Utente: "Compra 50$ di BTC"
     ↓
🧠 PENSIERO: "Devo verificare il saldo USDT, ottenere il prezzo BTC, poi eseguire l'ordine"
     ↓
⚡ AZIONE: get_account_balance('USDT')
     ↓
👁️ OSSERVAZIONE: {"asset": "USDT", "free": "150.75"}
     ↓
🧠 PENSIERO: "Ho fondi sufficienti, ora ottengo il prezzo BTC"
     ↓
⚡ AZIONE: place_market_buy_order('BTCUSDT', 50)
     ↓
👁️ OSSERVAZIONE: {"orderId": 12345, "status": "FILLED"}
     ↓
✅ COMPLETATO: "Ordine eseguito con successo!"
```

## 🛡️ Sicurezza

### Misure di Sicurezza Implementate

1. **Gestione Chiavi API**
   - Chiavi memorizzate in variabili d'ambiente
   - File `.env` escluso da Git
   - Principio del minimo privilegio

2. **Modalità Testnet**
   - Default su testnet per testing sicuro
   - Nessun rischio finanziario durante i test

3. **Validazione Input**
   - Controllo fondi prima degli acquisti
   - Gestione errori API robusta
   - Logging dettagliato delle operazioni

### ⚠️ Avvertenze Importanti

- **MAI condividere le chiavi API**
- **Testa sempre in modalità testnet prima**
- **Usa whitelist IP per le chiavi API**
- **Non abilitare mai i prelievi sulle chiavi API**
- **Monitora sempre le operazioni**

## 🔧 Troubleshooting

### Problemi Comuni

#### Ollama non risponde
```bash
# Verifica che Ollama sia in esecuzione
ollama list

# Riavvia Ollama se necessario
ollama serve
```

#### Errori API Binance
```
# Verifica le chiavi nel file .env
# Controlla che la whitelist IP sia configurata
# Assicurati che i permessi API siano corretti
```

#### Modello non trovato
```bash
# Scarica nuovamente il modello
ollama pull deepseek-coder-v2-lite-instruct
```

## 🚀 Espansioni Future

### Funzionalità Pianificate

1. **Ordini Avanzati**
   - Ordini limite
   - Stop-loss
   - OCO (One-Cancels-Other)

2. **Analisi Tecnica**
   - Integrazione TA-Lib
   - Indicatori personalizzati
   - Segnali automatici

3. **Multi-Agente**
   - Agente Analista specializzato
   - Pattern Planner-Executor-Critic
   - Gestione portfolio avanzata

4. **Strategie Automatiche**
   - Dollar-Cost Averaging (DCA)
   - Grid Trading
   - Arbitraggio

## 📚 Risorse

- [Documentazione AutoGen](https://microsoft.github.io/autogen/)
- [API Binance](https://binance-docs.github.io/apidocs/)
- [Ollama](https://ollama.ai/)
- [DeepSeek-Coder](https://github.com/deepseek-ai/DeepSeek-Coder)

## 📄 Licenza

Questo progetto è rilasciato sotto licenza MIT. Vedi il file LICENSE per i dettagli.

---

**⚠️ Disclaimer**: Questo software è fornito a scopo educativo. Il trading di criptovalute comporta rischi significativi. Usa sempre la modalità testnet per i test e investi solo quello che puoi permetterti di perdere.