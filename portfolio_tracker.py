#!/usr/bin/env python3
"""
Portfolio Tracker - Modulo per il tracking del portafoglio e calcolo P&L in tempo reale
Compatibile con AutoGen 0.7.1 e architettura event-driven
Agosto 2025
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from decimal import Decimal, ROUND_HALF_UP
import json
# Import rimosso - BinanceTools non disponibile

@dataclass
class Position:
    """Rappresenta una posizione nel portafoglio"""
    symbol: str
    total_quantity: Decimal
    average_cost: Decimal
    realized_pnl: Decimal = Decimal('0')
    last_price: Decimal = Decimal('0')
    
    @property
    def unrealized_pnl(self) -> Decimal:
        """Calcola il P&L non realizzato"""
        if self.last_price > 0 and self.total_quantity > 0:
            return (self.last_price - self.average_cost) * self.total_quantity
        return Decimal('0')
    
    @property
    def market_value(self) -> Decimal:
        """Valore di mercato corrente della posizione"""
        return self.last_price * self.total_quantity
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte la posizione in dizionario per serializzazione"""
        return {
            'symbol': self.symbol,
            'total_quantity': float(self.total_quantity),
            'average_cost': float(self.average_cost),
            'realized_pnl': float(self.realized_pnl),
            'last_price': float(self.last_price),
            'unrealized_pnl': float(self.unrealized_pnl),
            'market_value': float(self.market_value)
        }

@dataclass
class TradeRecord:
    """Record di un'operazione di trading"""
    timestamp: datetime
    symbol: str
    side: str  # 'BUY' or 'SELL'
    quantity: Decimal
    price: Decimal
    commission: Decimal = Decimal('0')
    trade_id: Optional[str] = None
    
    @property
    def total_value(self) -> Decimal:
        """Valore totale dell'operazione"""
        return self.quantity * self.price
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte il trade in dizionario per serializzazione"""
        return {
            'timestamp': self.timestamp.isoformat(),
            'symbol': self.symbol,
            'side': self.side,
            'quantity': float(self.quantity),
            'price': float(self.price),
            'commission': float(self.commission),
            'trade_id': self.trade_id,
            'total_value': float(self.total_value)
        }

class PortfolioTracker:
    """Tracker del portafoglio con calcolo P&L in tempo reale"""
    
    def __init__(self, event_callback=None):
        self.binance_tools = None  # Compatibilità - da implementare se necessario
        self.event_callback = event_callback  # Callback per emettere eventi
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[TradeRecord] = []
        self.total_realized_pnl = Decimal('0')
        self.logger = logging.getLogger(__name__)
        
        # Statistiche del portafoglio
        self.initial_balance = Decimal('0')
        self.current_balance = Decimal('0')
        
    async def initialize(self):
        """Inizializza il tracker recuperando la cronologia delle operazioni"""
        try:
            self.logger.info("🔄 Inizializzazione PortfolioTracker...")
            
            # Recupera il saldo iniziale
            account_info = await self.binance_tools.get_account_info_async()
            if account_info:
                for balance in account_info.get('balances', []):
                    if balance['asset'] == 'USDT':
                        self.current_balance = Decimal(balance['free']) + Decimal(balance['locked'])
                        self.initial_balance = self.current_balance
                        break
            
            # Recupera la cronologia delle operazioni per i simboli supportati
            from config import config
            supported_symbols = config.get('supported_symbols', [])
            
            for symbol in supported_symbols:
                await self._load_trade_history(symbol)
            
            # Aggiorna i prezzi correnti
            await self._update_current_prices()
            
            # Emetti evento di inizializzazione
            await self._emit_pnl_update()
            
            self.logger.info(f"✅ PortfolioTracker inizializzato con {len(self.positions)} posizioni")
            
        except Exception as e:
            self.logger.error(f"❌ Errore nell'inizializzazione PortfolioTracker: {e}")
    
    async def _load_trade_history(self, symbol: str):
        """Carica la cronologia delle operazioni per un simbolo"""
        try:
            # Recupera le operazioni degli ultimi 30 giorni
            trades = await self.binance_tools.get_trade_history_async(symbol)
            
            if trades:
                for trade in trades:
                    trade_record = TradeRecord(
                        timestamp=datetime.fromtimestamp(trade['time'] / 1000, tz=timezone.utc),
                        symbol=trade['symbol'],
                        side='BUY' if trade['isBuyer'] else 'SELL',
                        quantity=Decimal(trade['qty']),
                        price=Decimal(trade['price']),
                        commission=Decimal(trade['commission']),
                        trade_id=str(trade['id'])
                    )
                    
                    self.trade_history.append(trade_record)
                    await self._process_trade(trade_record, emit_event=False)
                
                self.logger.info(f"📊 Caricati {len(trades)} trade per {symbol}")
                
        except Exception as e:
            self.logger.error(f"❌ Errore nel caricamento cronologia per {symbol}: {e}")
    
    async def _process_trade(self, trade: TradeRecord, emit_event: bool = True):
        """Processa un'operazione di trading e aggiorna il portafoglio"""
        try:
            base_asset = trade.symbol.replace('USDT', '')
            
            if base_asset not in self.positions:
                self.positions[base_asset] = Position(
                    symbol=base_asset,
                    total_quantity=Decimal('0'),
                    average_cost=Decimal('0')
                )
            
            position = self.positions[base_asset]
            
            if trade.side == 'BUY':
                # Calcola il nuovo costo medio
                total_cost = (position.total_quantity * position.average_cost) + (trade.quantity * trade.price)
                position.total_quantity += trade.quantity
                
                if position.total_quantity > 0:
                    position.average_cost = total_cost / position.total_quantity
                    
            elif trade.side == 'SELL':
                if position.total_quantity > 0:
                    # Calcola il P&L realizzato
                    realized_pnl = (trade.price - position.average_cost) * trade.quantity
                    position.realized_pnl += realized_pnl
                    self.total_realized_pnl += realized_pnl
                    
                    # Aggiorna la quantità
                    position.total_quantity -= trade.quantity
                    
                    # Se la posizione è chiusa, resetta il costo medio
                    if position.total_quantity <= 0:
                        position.total_quantity = Decimal('0')
                        position.average_cost = Decimal('0')
            
            # Emetti evento se richiesto
            if emit_event:
                await self._emit_trade_executed(trade)
                await self._emit_pnl_update()
                
        except Exception as e:
            self.logger.error(f"❌ Errore nel processare trade: {e}")
    
    async def _update_current_prices(self):
        """Aggiorna i prezzi correnti per tutte le posizioni"""
        try:
            for asset, position in self.positions.items():
                if position.total_quantity > 0:
                    symbol = f"{asset}USDT"
                    ticker = await self.binance_tools.get_symbol_ticker_async(symbol)
                    
                    if ticker and 'price' in ticker:
                        position.last_price = Decimal(ticker['price'])
                        
        except Exception as e:
            self.logger.error(f"❌ Errore nell'aggiornamento prezzi: {e}")
    
    async def process_new_trade(self, trade_data: Dict[str, Any]):
        """Processa una nuova operazione di trading"""
        try:
            trade = TradeRecord(
                timestamp=datetime.now(timezone.utc),
                symbol=trade_data.get('symbol', ''),
                side=trade_data.get('side', ''),
                quantity=Decimal(str(trade_data.get('quantity', 0))),
                price=Decimal(str(trade_data.get('price', 0))),
                commission=Decimal(str(trade_data.get('commission', 0))),
                trade_id=trade_data.get('trade_id')
            )
            
            self.trade_history.append(trade)
            await self._process_trade(trade)
            
        except Exception as e:
            self.logger.error(f"❌ Errore nel processare nuovo trade: {e}")
    
    async def _emit_trade_executed(self, trade: TradeRecord):
        """Emette un evento TRADE_EXECUTED"""
        if self.event_callback:
            event_data = {
                'event_id': f"trade_{trade.trade_id}_{int(datetime.now().timestamp())}",
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'event_type': 'TRADE_EXECUTED',
                'payload': {
                    'trade_details': trade.to_dict()
                }
            }
            
            await self.event_callback(event_data)
    
    async def _emit_pnl_update(self):
        """Emette un evento PNL_UPDATE"""
        if self.event_callback:
            # Aggiorna i prezzi prima di calcolare il P&L
            await self._update_current_prices()
            
            total_unrealized_pnl = sum(pos.unrealized_pnl for pos in self.positions.values())
            total_market_value = sum(pos.market_value for pos in self.positions.values())
            
            event_data = {
                'event_id': f"pnl_update_{int(datetime.now().timestamp())}",
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'event_type': 'PNL_UPDATE',
                'payload': {
                    'pnl_data': {
                        'realized': float(self.total_realized_pnl),
                        'unrealized': float(total_unrealized_pnl),
                        'total': float(self.total_realized_pnl + total_unrealized_pnl),
                        'portfolio_value': float(total_market_value),
                        'initial_balance': float(self.initial_balance),
                        'current_balance': float(self.current_balance)
                    },
                    'positions': [pos.to_dict() for pos in self.positions.values() if pos.total_quantity > 0]
                }
            }
            
            await self.event_callback(event_data)
    
    def get_portfolio_summary(self) -> Dict[str, Any]:
        """Restituisce un riepilogo del portafoglio"""
        total_unrealized_pnl = sum(pos.unrealized_pnl for pos in self.positions.values())
        total_market_value = sum(pos.market_value for pos in self.positions.values())
        
        return {
            'total_realized_pnl': float(self.total_realized_pnl),
            'total_unrealized_pnl': float(total_unrealized_pnl),
            'total_pnl': float(self.total_realized_pnl + total_unrealized_pnl),
            'portfolio_value': float(total_market_value),
            'initial_balance': float(self.initial_balance),
            'current_balance': float(self.current_balance),
            'positions_count': len([pos for pos in self.positions.values() if pos.total_quantity > 0]),
            'trades_count': len(self.trade_history)
        }
    
    async def start_price_monitoring(self, interval: int = 30):
        """Avvia il monitoraggio periodico dei prezzi"""
        while True:
            try:
                await self._emit_pnl_update()
                await asyncio.sleep(interval)
            except Exception as e:
                self.logger.error(f"❌ Errore nel monitoraggio prezzi: {e}")
                await asyncio.sleep(interval)

# Test del modulo
if __name__ == "__main__":
    async def test_portfolio_tracker():
        from binance_tools import BinanceTools
        
        # Callback di test per gli eventi
        async def test_callback(event_data):
            print(f"📡 Evento: {event_data['event_type']}")
            print(f"📊 Payload: {json.dumps(event_data['payload'], indent=2)}")
        
        binance_tools = BinanceTools()
        tracker = PortfolioTracker(binance_tools, test_callback)
        
        await tracker.initialize()
        
        # Mostra il riepilogo
        summary = tracker.get_portfolio_summary()
        print(f"\n📈 Riepilogo Portafoglio:")
        print(json.dumps(summary, indent=2))
    
    # Esegui il test
    asyncio.run(test_portfolio_tracker())