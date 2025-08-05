#!/usr/bin/env python3
"""
Event Bus - Sistema Nervoso per l'Osservabilità degli Agenti

Questo modulo implementa il Livello 2 dell'architettura a tre livelli:
- Cattura eventi dal Core AutoGen (Livello 1)
- Li struttura in formato standardizzato
- Li trasmette via WebSocket ai client frontend (Livello 3)
"""

import asyncio
import json
import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn
from autogen_agentchat.messages import BaseAgentEvent, BaseChatMessage, TextMessage
from autogen_agentchat.messages import ToolCallRequestEvent, ToolCallExecutionEvent


class EventSchema(BaseModel):
    """Schema standardizzato per tutti gli eventi trasmessi via WebSocket"""
    event_id: str
    timestamp: str
    event_type: str
    payload: Dict[str, Any]


class ConnectionManager:
    """Gestisce le connessioni WebSocket attive"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.event_history: List[EventSchema] = []
        self.max_history = 1000  # Mantieni solo gli ultimi 1000 eventi
    
    async def connect(self, websocket: WebSocket):
        """Accetta una nuova connessione WebSocket"""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ Nuovo client connesso. Totale connessioni: {len(self.active_connections)}")
        
        # Invia la cronologia degli eventi al nuovo client
        for event in self.event_history[-50:]:  # Ultimi 50 eventi
            await websocket.send_text(event.model_dump_json())
    
    def disconnect(self, websocket: WebSocket):
        """Rimuove una connessione WebSocket"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            print(f"❌ Client disconnesso. Connessioni rimanenti: {len(self.active_connections)}")
    
    async def broadcast(self, event: EventSchema):
        """Trasmette un evento a tutti i client connessi"""
        # Aggiungi alla cronologia
        self.event_history.append(event)
        if len(self.event_history) > self.max_history:
            self.event_history.pop(0)
        
        # Trasmetti a tutti i client
        message = event.model_dump_json()
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"⚠️ Errore nell'invio a un client: {e}")
                disconnected.append(connection)
        
        # Rimuovi connessioni non valide
        for connection in disconnected:
            self.disconnect(connection)


class AutoGenEventObserver:
    """Observer che cattura gli eventi da AutoGen e li formatta"""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
        self.agent_states: Dict[str, str] = {}  # Traccia lo stato degli agenti
    
    def format_event(self, event: BaseAgentEvent | BaseChatMessage, event_type: str) -> EventSchema:
        """Formatta un evento AutoGen nel nostro schema standardizzato"""
        event_id = str(uuid.uuid4())
        timestamp = datetime.now().isoformat()
        
        # Payload base
        payload = {
            "agent_name": getattr(event, 'source', 'Unknown'),
            "content": getattr(event, 'content', ''),
        }
        
        # Aggiungi dati specifici per tipo di evento
        if hasattr(event, 'tool_calls') and event.tool_calls:
            payload["tool_name"] = event.tool_calls[0].function.name if event.tool_calls else None
            payload["arguments"] = event.tool_calls[0].function.arguments if event.tool_calls else {}
        
        if hasattr(event, 'tool_call_id'):
            payload["tool_call_id"] = event.tool_call_id
        
        return EventSchema(
            event_id=event_id,
            timestamp=timestamp,
            event_type=event_type,
            payload=payload
        )
    
    async def observe_event(self, event: BaseAgentEvent | BaseChatMessage):
        """Osserva e processa un evento da AutoGen"""
        try:
            # Determina il tipo di evento
            if isinstance(event, TextMessage):
                event_type = "AGENT_MESSAGE"
                agent_name = event.source
                self.agent_states[agent_name] = "speaking"
                
            elif hasattr(event, '__class__') and 'ToolCallRequest' in event.__class__.__name__:
                event_type = "TOOL_CALL_START"
                agent_name = getattr(event, 'source', 'Unknown')
                self.agent_states[agent_name] = "calling_tool"
                
            elif hasattr(event, '__class__') and 'ToolCallExecution' in event.__class__.__name__:
                event_type = "TOOL_CALL_RESULT"
                agent_name = getattr(event, 'source', 'Unknown')
                self.agent_states[agent_name] = "processing_result"
                
            elif hasattr(event, '__class__') and 'SpeakerSelected' in event.__class__.__name__:
                event_type = "SPEAKER_SELECTED"
                agent_name = getattr(event, 'selected_speaker', 'Unknown')
                self.agent_states[agent_name] = "selected"
                
            else:
                event_type = "UNKNOWN_EVENT"
                agent_name = getattr(event, 'source', 'Unknown')
            
            # Formatta e trasmetti l'evento
            formatted_event = self.format_event(event, event_type)
            formatted_event.payload["agent_state"] = self.agent_states.get(agent_name, "idle")
            
            await self.connection_manager.broadcast(formatted_event)
            
            print(f"📡 Evento trasmesso: {event_type} da {agent_name}")
            
        except Exception as e:
            print(f"❌ Errore nell'osservazione dell'evento: {e}")


# Inizializza FastAPI e il ConnectionManager
app = FastAPI(title="AutoGen Event Bus", description="Sistema di osservabilità in tempo reale per agenti AutoGen")
connection_manager = ConnectionManager()
event_observer = AutoGenEventObserver(connection_manager)

# Configura CORS per permettere connessioni dal frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In produzione, specifica domini specifici
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Endpoint WebSocket per la comunicazione in tempo reale"""
    await connection_manager.connect(websocket)
    try:
        while True:
            # Ricevi comandi dal client (per controllo bidirezionale)
            data = await websocket.receive_text()
            command = json.loads(data)
            
            # Gestisci comandi dal frontend
            if command.get("command") == "PING":
                await websocket.send_text(json.dumps({"response": "PONG"}))
            elif command.get("command") == "GET_AGENT_STATES":
                await websocket.send_text(json.dumps({
                    "response": "AGENT_STATES",
                    "data": event_observer.agent_states
                }))
            
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)


@app.get("/")
async def get_dashboard():
    """Serve una dashboard di test semplice"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AutoGen Event Bus - Dashboard</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background: #1a1a1a; color: #fff; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { text-align: center; margin-bottom: 30px; }
            .status { padding: 10px; border-radius: 5px; margin: 10px 0; }
            .connected { background: #2d5a2d; }
            .disconnected { background: #5a2d2d; }
            .events { height: 400px; overflow-y: auto; border: 1px solid #444; padding: 10px; background: #2a2a2a; }
            .event { margin: 5px 0; padding: 8px; border-left: 3px solid #4CAF50; background: #333; }
            .event.tool-call { border-left-color: #FF9800; }
            .event.message { border-left-color: #2196F3; }
            .timestamp { color: #888; font-size: 0.8em; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 AutoGen Event Bus</h1>
                <p>Sistema di Osservabilità in Tempo Reale</p>
            </div>
            
            <div id="status" class="status disconnected">
                ❌ Disconnesso
            </div>
            
            <h3>📡 Eventi in Tempo Reale</h3>
            <div id="events" class="events">
                <p>In attesa di eventi...</p>
            </div>
        </div>
        
        <script>
            const ws = new WebSocket('ws://localhost:8001/ws');
            const statusDiv = document.getElementById('status');
            const eventsDiv = document.getElementById('events');
            
            ws.onopen = function(event) {
                statusDiv.className = 'status connected';
                statusDiv.innerHTML = '✅ Connesso al Event Bus';
                eventsDiv.innerHTML = '';
            };
            
            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                
                if (data.event_type) {
                    const eventDiv = document.createElement('div');
                    eventDiv.className = 'event ' + (data.event_type.includes('TOOL') ? 'tool-call' : 'message');
                    
                    eventDiv.innerHTML = `
                        <div class="timestamp">${new Date(data.timestamp).toLocaleTimeString()}</div>
                        <strong>${data.event_type}</strong> - ${data.payload.agent_name}<br>
                        ${data.payload.content || data.payload.tool_name || 'N/A'}
                    `;
                    
                    eventsDiv.insertBefore(eventDiv, eventsDiv.firstChild);
                    
                    // Mantieni solo gli ultimi 50 eventi
                    while (eventsDiv.children.length > 50) {
                        eventsDiv.removeChild(eventsDiv.lastChild);
                    }
                }
            };
            
            ws.onclose = function(event) {
                statusDiv.className = 'status disconnected';
                statusDiv.innerHTML = '❌ Connessione persa';
            };
            
            // Ping periodico per mantenere la connessione
            setInterval(() => {
                if (ws.readyState === WebSocket.OPEN) {
                    ws.send(JSON.stringify({command: 'PING'}));
                }
            }, 30000);
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.get("/health")
async def health_check():
    """Endpoint per verificare lo stato del server"""
    return {
        "status": "healthy",
        "active_connections": len(connection_manager.active_connections),
        "events_in_history": len(connection_manager.event_history)
    }


def start_event_bus(host: str = "localhost", port: int = 8001):
    """Avvia il server Event Bus"""
    print(f"[*] Avvio Event Bus su http://{host}:{port}")
    print(f"[*] Dashboard disponibile su http://{host}:{port}")
    print(f"[*] WebSocket endpoint: ws://{host}:{port}/ws")
    
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    start_event_bus()