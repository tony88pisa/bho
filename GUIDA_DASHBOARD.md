# 📊 Guida alla Trading Dashboard

## Come Accedere alla Dashboard

1. **Avvia il sistema**: Assicurati che il backend e frontend siano in esecuzione
2. **Apri il browser**: Vai su `http://localhost:3001`
3. **Clicca su Dashboard**: Premi il pulsante "Dashboard" nell'header in alto a destra

## Cosa Vedrai nella Dashboard

### 🤖 Header della Dashboard
- **Titolo**: AutoGen Trading Dashboard
- **Indicatore WebSocket**: Mostra lo stato della connessione (Verde = Connesso)
- **Guida integrata**: Spiegazione rapida del funzionamento

### 💰 Riepilogo Portfolio
Quattro card che mostrano:
- **Valore Totale Portfolio**: Somma di tutti i fondi gestiti dagli agenti
- **P&L Totale**: Profitti e perdite aggregate
- **Agenti Attivi**: Numero di agenti AI attualmente operativi
- **Trade Totali**: Numero totale di operazioni eseguite

### 🤖 Stato Agenti AI
Card individuali per ogni agente che mostrano:
- **Nome e Status**: TradingAssistant, MarketAnalyst, RiskManager
- **Azione Corrente**: Cosa sta facendo l'agente in questo momento
- **Ultima Decisione**: Ultima operazione o analisi completata
- **Confidenza**: Livello di fiducia dell'agente (barra di progresso)
- **Portfolio Individuale**: Valore e P&L specifico dell'agente

### 📊 Trade Recenti
Tabella con gli ultimi 10 ordini eseguiti:
- **Agente**: Chi ha eseguito il trade
- **Simbolo**: Coppia di trading (es. BTCUSDT)
- **Tipo**: BUY o SELL
- **Quantità e Prezzo**: Dettagli dell'operazione
- **P&L**: Profitto/perdita dell'operazione
- **Stato**: executed, pending, failed
- **Tempo**: Quando è stato eseguito

### 📈 Dati di Mercato
Card con i prezzi attuali delle principali criptovalute:
- **Prezzo corrente**
- **Variazione 24h** (verde = positiva, rosso = negativa)
- **Volume di trading**

## Indicatori di Stato

### Colori degli Agenti
- 🟢 **Verde**: Agente attivo
- 🟡 **Giallo**: Agente in fase di analisi
- 🔴 **Rosso**: Agente in errore
- ⚪ **Grigio**: Agente inattivo

### Connessione WebSocket
- 🟢 **Verde pulsante**: Connesso e ricevendo dati in tempo reale
- 🟡 **Giallo pulsante**: Connessione in corso
- 🟠 **Arancione**: Disconnesso
- 🔴 **Rosso**: Errore di connessione

## Risoluzione Problemi

### Dashboard Non Si Apre
1. Verifica che il frontend sia in esecuzione su porta 3001
2. Controlla che non ci siano errori nel terminale
3. Ricarica la pagina del browser

### Dati Non Aggiornati
1. Controlla l'indicatore WebSocket (deve essere verde)
2. Verifica che il backend sia in esecuzione su porta 8001
3. Controlla i log del backend per errori

### Dashboard Vuota o Errori
1. Assicurati che tutti i servizi siano avviati correttamente
2. Verifica la connessione tra frontend e backend
3. Controlla i log di entrambi i servizi

## Note Importanti

- La dashboard mostra dati **simulati** quando non ci sono API keys reali configurate
- I dati vengono aggiornati in **tempo reale** tramite WebSocket
- Gli agenti AI operano **autonomamente** basandosi sui loro algoritmi
- Il sistema è progettato per funzionare **24/7** una volta configurato

---

*Per supporto tecnico, consulta i log del sistema o la documentazione completa nel README.md*