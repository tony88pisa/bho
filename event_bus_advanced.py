#!/usr/bin/env python3
"""
Event Bus Avanzato - Sistema di comunicazione real-time per AutoGen 0.7.1
Implementa FastAPI con WebSocket per visualizzazione 3D e dashboard P&L
Agosto 2025
"""

import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, asdict
from uuid import uuid4
from enum import Enum
import weakref

# FastAPI e WebSocket
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

# Import dei moduli locali
from agent_observer import AgentObserver, EventType, ObserverEvent
from portfolio_tracker import PortfolioTracker

class ConnectionType(Enum):
    """Tipi di connessione WebSocket"""
    MISSION_CONTROL = "mission_control"  # Dashboard 2D principale
    NEURALSCAPE = "neuralscape"          # Visualizzazione 3D
    PNL_DASHBOARD = "pnl_dashboard"       # Dashboard finanziario
    MOBILE_CLIENT = "mobile_client"       # Client mobile
    API_CLIENT = "api_client"             # Client API generico

@dataclass
class WebSocketConnection:
    """Rappresenta una connessione WebSocket attiva"""
    websocket: WebSocket
    connection_id: str
    connection_type: ConnectionType
    client_info: Dict[str, Any]
    connected_at: datetime
    last_ping: datetime
    subscribed_events: Set[EventType]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'connection_id': self.connection_id,
            'connection_type': self.connection_type.value,
            'client_info': self.client_info,
            'connected_at': self.connected_at.isoformat(),
            'last_ping': self.last_ping.isoformat(),
            'subscribed_events': [e.value for e in self.subscribed_events]
        }

class EventBusAdvanced:
    """Event Bus avanzato con supporto WebSocket e API REST"""
    
    def __init__(self, host: str = "localhost", port: int = 8001):
        self.host = host
        self.port = port
        self.app = FastAPI(
            title="AutoGen Trading Bot - Event Bus",
            description="Sistema di comunicazione real-time per visualizzazione avanzata",
            version="2.0.0"
        )
        
        # Configurazione CORS per sviluppo
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # In produzione, specificare domini esatti
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Connessioni WebSocket attive
        self.connections: Dict[str, WebSocketConnection] = {}
        
        # Observer e Portfolio Tracker
        self.observer: Optional[AgentObserver] = None
        self.portfolio_tracker: Optional[PortfolioTracker] = None
        
        # Buffer eventi per nuove connessioni
        self.event_buffer: List[Dict[str, Any]] = []
        self.max_buffer_size = 1000
        
        # Statistiche
        self.total_events_sent = 0
        self.total_connections = 0
        self.start_time = datetime.now(timezone.utc)
        
        # Logger
        self.logger = logging.getLogger(__name__)
        
        # Setup routes
        self._setup_routes()
        
        # Task di pulizia periodica
        self._cleanup_task = None
    
    def _setup_routes(self):
        """Configura le route dell'API"""
        
        @self.app.get("/")
        async def root():
            return {
                "service": "AutoGen Trading Bot - Event Bus",
                "version": "2.0.0",
                "status": "running",
                "uptime_seconds": (datetime.now(timezone.utc) - self.start_time).total_seconds(),
                "active_connections": len(self.connections),
                "total_events_sent": self.total_events_sent
            }
        
        @self.app.get("/health")
        async def health_check():
            return {
                "status": "healthy",
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "connections": len(self.connections),
                "observer_active": self.observer is not None,
                "portfolio_tracker_active": self.portfolio_tracker is not None
            }
        
        @self.app.get("/connections")
        async def get_connections():
            """Restituisce informazioni sulle connessioni attive"""
            return {
                "total_connections": len(self.connections),
                "connections": [conn.to_dict() for conn in self.connections.values()],
                "connections_by_type": {
                    conn_type.value: len([
                        c for c in self.connections.values() 
                        if c.connection_type == conn_type
                    ]) for conn_type in ConnectionType
                }
            }
        
        @self.app.get("/system-status")
        async def get_system_status():
            """Restituisce lo stato completo del sistema"""
            status = {
                "event_bus": {
                    "uptime_seconds": (datetime.now(timezone.utc) - self.start_time).total_seconds(),
                    "active_connections": len(self.connections),
                    "total_events_sent": self.total_events_sent,
                    "event_buffer_size": len(self.event_buffer)
                }
            }
            
            if self.observer:
                status["observer"] = self.observer.get_system_status()
            
            if self.portfolio_tracker:
                status["portfolio"] = {
                    "total_positions": len(self.portfolio_tracker.positions),
                    "total_trades": len(self.portfolio_tracker.trade_history),
                    "total_pnl": self.portfolio_tracker.get_total_pnl(),
                    "unrealized_pnl": self.portfolio_tracker.get_unrealized_pnl()
                }
            
            return status
        
        @self.app.get("/events/recent")
        async def get_recent_events(limit: int = 100):
            """Restituisce gli eventi recenti"""
            if self.observer:
                return {
                    "events": self.observer.get_conversation_history(limit),
                    "total_events": len(self.observer.conversation_history)
                }
            return {"events": self.event_buffer[-limit:], "total_events": len(self.event_buffer)}
        
        @self.app.get("/portfolio/summary")
        async def get_portfolio_summary():
            """Restituisce il riassunto del portfolio"""
            if not self.portfolio_tracker:
                raise HTTPException(status_code=404, detail="Portfolio tracker non attivo")
            
            return {
                "positions": [pos.to_dict() for pos in self.portfolio_tracker.positions.values()],
                "recent_trades": [trade.to_dict() for trade in self.portfolio_tracker.trade_history[-10:]],
                "total_pnl": self.portfolio_tracker.get_total_pnl(),
                "unrealized_pnl": self.portfolio_tracker.get_unrealized_pnl(),
                "realized_pnl": self.portfolio_tracker.get_realized_pnl()
            }
        
        @self.app.websocket("/ws/{connection_type}")
        async def websocket_endpoint(websocket: WebSocket, connection_type: str):
            """Endpoint WebSocket principale"""
            await self._handle_websocket_connection(websocket, connection_type)
    
    async def _handle_websocket_connection(self, websocket: WebSocket, connection_type_str: str):
        """Gestisce una nuova connessione WebSocket"""
        try:
            # Valida il tipo di connessione
            try:
                connection_type = ConnectionType(connection_type_str)
            except ValueError:
                await websocket.close(code=4000, reason=f"Tipo connessione non valido: {connection_type_str}")
                return
            
            # Accetta la connessione
            await websocket.accept()
            
            # Crea l'oggetto connessione
            connection_id = str(uuid4())
            connection = WebSocketConnection(
                websocket=websocket,
                connection_id=connection_id,
                connection_type=connection_type,
                client_info={},
                connected_at=datetime.now(timezone.utc),
                last_ping=datetime.now(timezone.utc),
                subscribed_events=set(EventType)  # Sottoscritto a tutti gli eventi di default
            )
            
            # Registra la connessione
            self.connections[connection_id] = connection
            self.total_connections += 1
            
            self.logger.info(f"🔌 Nuova connessione WebSocket: {connection_type.value} ({connection_id})")
            
            # Invia eventi di benvenuto
            await self._send_welcome_messages(connection)
            
            # Invia eventi dal buffer per nuove connessioni
            if self.event_buffer:
                for event in self.event_buffer[-50:]:  # Ultimi 50 eventi
                    await self._send_to_connection(connection, event)
            
            # Loop di gestione messaggi
            try:
                # In _handle_websocket_connection, after sending welcome, add receive loop
                while True:
                    try:
                        message = await websocket.receive_text()
                        data = json.loads(message)
                        if data['type'] == 'USER_COMMAND':
                            # Pass to AutoGen or orchestrator
                            if self.orchestrator:
                                await self.orchestrator.handle_user_command(data['payload']['content'])
                            else:
                                logger.warning('No orchestrator set for handling user command')
                    except WebSocketDisconnect:
                        break
                    except Exception as e:
                        logger.error(f'Error handling client message: {e}')
                    
            except WebSocketDisconnect:
                self.logger.info(f"🔌 Connessione WebSocket chiusa: {connection_type.value} ({connection_id})")
            except Exception as e:
                self.logger.error(f"❌ Errore WebSocket {connection_id}: {e}")
            finally:
                # Rimuovi la connessione
                if connection_id in self.connections:
                    del self.connections[connection_id]
                
        except Exception as e:
            self.logger.error(f"❌ Errore nella gestione connessione WebSocket: {e}")
    
    async def _send_welcome_messages(self, connection: WebSocketConnection):
        """Invia messaggi di benvenuto a una nuova connessione"""
        welcome_event = {
            "event_id": str(uuid4()),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event_type": "CONNECTION_ESTABLISHED",
            "payload": {
                "connection_id": connection.connection_id,
                "connection_type": connection.connection_type.value,
                "server_time": datetime.now(timezone.utc).isoformat(),
                "available_events": [e.value for e in EventType]
            }
        }
        
        await self._send_to_connection(connection, welcome_event)
        
        # Invia stato del sistema se disponibile
        if self.observer:
            system_status = self.observer.get_system_status()
            status_event = {
                "event_id": str(uuid4()),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "event_type": EventType.SYSTEM_STATUS.value,
                "payload": {"system_status": system_status}
            }
            await self._send_to_connection(connection, status_event)
    
    async def _handle_client_message(self, connection: WebSocketConnection, message: Dict[str, Any]):
        """Gestisce un messaggio dal client"""
        message_type = message.get("type")
        
        if message_type == "ping":
            # Risposta al ping
            await self._send_to_connection(connection, {
                "type": "pong",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        elif message_type == "subscribe":
            # Sottoscrizione a eventi specifici
            event_types = message.get("event_types", [])
            connection.subscribed_events = {
                EventType(et) for et in event_types if et in [e.value for e in EventType]
            }
            
            await self._send_to_connection(connection, {
                "type": "subscription_updated",
                "subscribed_events": [e.value for e in connection.subscribed_events]
            })
        
        elif message_type == "client_info":
            # Aggiorna informazioni client
            connection.client_info.update(message.get("info", {}))
        
        elif message_type == "request_data":
            # Richiesta dati specifici
            data_type = message.get("data_type")
            await self._handle_data_request(connection, data_type, message.get("params", {}))
    
    async def _handle_data_request(self, connection: WebSocketConnection, data_type: str, params: Dict[str, Any]):
        """Gestisce richieste di dati specifici"""
        try:
            if data_type == "system_status" and self.observer:
                status = self.observer.get_system_status()
                await self._send_to_connection(connection, {
                    "type": "data_response",
                    "data_type": data_type,
                    "data": status
                })
            
            elif data_type == "portfolio_summary" and self.portfolio_tracker:
                summary = {
                    "positions": [pos.to_dict() for pos in self.portfolio_tracker.positions.values()],
                    "recent_trades": [trade.to_dict() for trade in self.portfolio_tracker.trade_history[-10:]],
                    "total_pnl": self.portfolio_tracker.get_total_pnl()
                }
                await self._send_to_connection(connection, {
                    "type": "data_response",
                    "data_type": data_type,
                    "data": summary
                })
            
            elif data_type == "conversation_history" and self.observer:
                limit = params.get("limit", 100)
                history = self.observer.get_conversation_history(limit)
                await self._send_to_connection(connection, {
                    "type": "data_response",
                    "data_type": data_type,
                    "data": history
                })
        
        except Exception as e:
            self.logger.error(f"❌ Errore nella richiesta dati {data_type}: {e}")
    
    async def _send_to_connection(self, connection: WebSocketConnection, data: Dict[str, Any]):
        """Invia dati a una connessione specifica"""
        try:
            await connection.websocket.send_text(json.dumps(data, ensure_ascii=False))
        except Exception as e:
            self.logger.error(f"❌ Errore invio dati a {connection.connection_id}: {e}")
    
    async def broadcast_event(self, event_data: Dict[str, Any]):
        """Trasmette un evento a tutte le connessioni appropriate"""
        if not self.connections:
            return
        
        event_type_str = event_data.get("event_type")
        if not event_type_str:
            return
        
        try:
            event_type = EventType(event_type_str)
        except ValueError:
            return
        
        # Aggiungi al buffer
        self.event_buffer.append(event_data)
        if len(self.event_buffer) > self.max_buffer_size:
            self.event_buffer = self.event_buffer[-self.max_buffer_size:]
        
        # Invia a connessioni appropriate
        disconnected_connections = []
        
        for connection_id, connection in self.connections.items():
            try:
                # Controlla se la connessione è sottoscritta a questo tipo di evento
                if event_type in connection.subscribed_events:
                    await self._send_to_connection(connection, event_data)
                    self.total_events_sent += 1
            
            except Exception as e:
                self.logger.error(f"❌ Errore invio evento a {connection_id}: {e}")
                disconnected_connections.append(connection_id)
        
        # Rimuovi connessioni disconnesse
        for conn_id in disconnected_connections:
            if conn_id in self.connections:
                del self.connections[conn_id]
    
    def set_observer(self, observer: AgentObserver):
        """Imposta l'observer del sistema"""
        self.observer = observer
        # Configura il callback per ricevere eventi
        observer.event_callback = self.broadcast_event
        self.logger.info("🔍 Observer collegato all'Event Bus")
    
    def set_portfolio_tracker(self, portfolio_tracker: PortfolioTracker):
        """Imposta il portfolio tracker"""
        self.portfolio_tracker = portfolio_tracker
        # Configura il callback per ricevere eventi di trading
        portfolio_tracker.event_callback = self.broadcast_event
        self.logger.info("💰 Portfolio Tracker collegato all'Event Bus")
    
    async def start_cleanup_task(self):
        """Avvia il task di pulizia periodica"""
        async def cleanup_loop():
            while True:
                try:
                    await asyncio.sleep(60)  # Ogni minuto
                    
                    # Rimuovi connessioni inattive
                    current_time = datetime.now(timezone.utc)
                    inactive_connections = []
                    
                    for conn_id, conn in self.connections.items():
                        time_since_ping = (current_time - conn.last_ping).total_seconds()
                        if time_since_ping > 300:  # 5 minuti di inattività
                            inactive_connections.append(conn_id)
                    
                    for conn_id in inactive_connections:
                        if conn_id in self.connections:
                            self.logger.info(f"🧹 Rimozione connessione inattiva: {conn_id}")
                            del self.connections[conn_id]
                    
                    # Log statistiche periodiche
                    if len(self.connections) > 0:
                        self.logger.info(
                            f"📊 Connessioni attive: {len(self.connections)}, "
                            f"Eventi inviati: {self.total_events_sent}"
                        )
                
                except Exception as e:
                    self.logger.error(f"❌ Errore nel task di pulizia: {e}")
        
        self._cleanup_task = asyncio.create_task(cleanup_loop())
    
    async def start_server(self):
        """Avvia il server Event Bus"""
        self.logger.info(f"🚀 Avvio Event Bus su {self.host}:{self.port}")
        
        # Avvia task di pulizia
        await self.start_cleanup_task()
        
        # Configura e avvia il server
        config = uvicorn.Config(
            app=self.app,
            host=self.host,
            port=self.port,
            log_level="info",
            access_log=False  # Disabilita log di accesso per ridurre verbosità
        )
        
        server = uvicorn.Server(config)
        await server.serve()
    
    async def stop_server(self):
        """Ferma il server Event Bus"""
        if self._cleanup_task:
            self._cleanup_task.cancel()
        
        # Chiudi tutte le connessioni WebSocket
        for connection in list(self.connections.values()):
            try:
                await connection.websocket.close()
            except Exception:
                pass
        
        self.connections.clear()
        self.logger.info("\ud83d\ude51 Event Bus fermato")

# Add REST endpoint for initial state
@self.app.get("/api/initial_state")
async def get_initial_state():
    initial_state = {
        "agents": self.observer.get_agents() if self.observer else [],
        "messages": self.observer.conversation_history[-50:] if self.observer else [],
        "portfolio": self.portfolio_tracker.get_portfolio_summary() if self.portfolio_tracker else {}
    }
    return initial_state
# Test del modulo
if __name__ == "__main__":
    async def test_event_bus():
        # Crea Event Bus
        event_bus = EventBusAdvanced()
        
        # Crea Observer
        observer = AgentObserver()
        event_bus.set_observer(observer)
        
        # Crea Portfolio Tracker
        portfolio_tracker = PortfolioTracker()
        event_bus.set_portfolio_tracker(portfolio_tracker)
        
        # Simula alcuni eventi
        await observer.emit_custom_event(
            EventType.AGENT_SPEAKS,
            agent_name="TestAgent",
            payload={'content': 'Test message from agent'}
        )
        
        print("🧪 Test Event Bus completato")
        print(f"📊 Eventi nel buffer: {len(event_bus.event_buffer)}")
    
    # Esegui il test
    asyncio.run(test_event_bus())