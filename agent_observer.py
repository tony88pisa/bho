#!/usr/bin/env python3
"""
Agent Observer - Sistema di osservabilità avanzata per AutoGen 0.7.1
Implementa il pattern Observer per catturare eventi del sistema multi-agente
Agosto 2025
"""

import asyncio
import logging
import json
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, asdict
from uuid import uuid4
from enum import Enum

# Import AutoGen 0.7.1 components
from autogen_agentchat.messages import (
    BaseMessage,
    TextMessage
)
try:
    from autogen_core.base import MessageContext
except ImportError:
    MessageContext = None

# Compatibilità AutoGen 0.7.1 - usa BaseMessage generico
CoreBaseMessage = BaseMessage

class EventType(Enum):
    """Tipi di eventi del sistema"""
    AGENT_SPEAKS = "AGENT_SPEAKS"
    TOOL_CALL_START = "TOOL_CALL_START"
    TOOL_CALL_RESULT = "TOOL_CALL_RESULT"
    TOOL_CALL_ERROR = "TOOL_CALL_ERROR"
    HANDOFF = "HANDOFF"
    SYSTEM_STATUS = "SYSTEM_STATUS"
    AGENT_STATE_CHANGE = "AGENT_STATE_CHANGE"
    CONVERSATION_START = "CONVERSATION_START"
    CONVERSATION_END = "CONVERSATION_END"
    TRADE_EXECUTED = "TRADE_EXECUTED"
    PNL_UPDATE = "PNL_UPDATE"
    ERROR = "ERROR"
    DEBUG = "DEBUG"

class AgentState(Enum):
    """Stati possibili di un agente"""
    IDLE = "idle"
    THINKING = "thinking"
    TOOL_EXECUTION = "tool_execution"
    RESPONDING = "responding"
    WAITING = "waiting"
    ERROR = "error"

@dataclass
class AgentInfo:
    """Informazioni su un agente"""
    name: str
    type: str
    state: AgentState = AgentState.IDLE
    last_activity: datetime = None
    message_count: int = 0
    tool_calls_count: int = 0
    errors_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'type': self.type,
            'state': self.state.value,
            'last_activity': self.last_activity.isoformat() if self.last_activity else None,
            'message_count': self.message_count,
            'tool_calls_count': self.tool_calls_count,
            'errors_count': self.errors_count
        }

@dataclass
class ObserverEvent:
    """Evento standardizzato per l'osservabilità"""
    event_id: str
    timestamp: datetime
    event_type: EventType
    agent_name: Optional[str] = None
    payload: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': self.event_id,
            'timestamp': self.timestamp.isoformat(),
            'event_type': self.event_type.value,
            'agent_name': self.agent_name,
            'payload': self.payload or {}
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)

class AgentObserver:
    """Observer principale per il sistema multi-agente"""
    
    def __init__(self, event_callback: Optional[Callable] = None):
        self.event_callback = event_callback
        self.agents: Dict[str, AgentInfo] = {}
        self.conversation_history: List[ObserverEvent] = []
        self.active_conversations: Dict[str, datetime] = {}
        self.logger = logging.getLogger(__name__)
        
        # Statistiche del sistema
        self.total_messages = 0
        self.total_tool_calls = 0
        self.total_errors = 0
        self.start_time = datetime.now(timezone.utc)
        
    def register_agent(self, agent_name: str, agent_type: str = "unknown"):
        """Registra un nuovo agente nel sistema"""
        if agent_name not in self.agents:
            self.agents[agent_name] = AgentInfo(
                name=agent_name,
                type=agent_type,
                last_activity=datetime.now(timezone.utc)
            )
            
            # Emetti evento di registrazione
            asyncio.create_task(self._emit_event(
                EventType.AGENT_STATE_CHANGE,
                agent_name=agent_name,
                payload={
                    'new_state': AgentState.IDLE.value,
                    'agent_info': self.agents[agent_name].to_dict(),
                    'action': 'registered'
                }
            ))
            
            self.logger.info(f"🤖 Agente registrato: {agent_name} ({agent_type})")
    
    def update_agent_state(self, agent_name: str, new_state: AgentState):
        """Aggiorna lo stato di un agente"""
        if agent_name in self.agents:
            old_state = self.agents[agent_name].state
            self.agents[agent_name].state = new_state
            self.agents[agent_name].last_activity = datetime.now(timezone.utc)
            
            # Emetti evento di cambio stato
            asyncio.create_task(self._emit_event(
                EventType.AGENT_STATE_CHANGE,
                agent_name=agent_name,
                payload={
                    'old_state': old_state.value,
                    'new_state': new_state.value,
                    'agent_info': self.agents[agent_name].to_dict()
                }
            ))
    
    async def observe_message(self, message: Union[BaseMessage, CoreBaseMessage], context: Optional[MessageContext] = None):
        """Osserva un messaggio del sistema AutoGen"""
        try:
            agent_name = getattr(message, 'source', 'unknown')
            
            # Registra l'agente se non esiste
            if agent_name != 'unknown' and agent_name not in self.agents:
                self.register_agent(agent_name, type(message).__name__)
            
            # Aggiorna statistiche agente
            if agent_name in self.agents:
                self.agents[agent_name].message_count += 1
                self.agents[agent_name].last_activity = datetime.now(timezone.utc)
            
            # Processa diversi tipi di messaggio
            if isinstance(message, TextMessage):
                await self._handle_text_message(message)
            elif isinstance(message, ToolCallMessage):
                await self._handle_tool_call_message(message)
            elif isinstance(message, ToolCallResultMessage):
                await self._handle_tool_result_message(message)
            elif isinstance(message, HandoffMessage):
                await self._handle_handoff_message(message)
            else:
                # Messaggio generico
                await self._emit_event(
                    EventType.DEBUG,
                    agent_name=agent_name,
                    payload={
                        'message_type': type(message).__name__,
                        'content': str(message)[:500]  # Limita la lunghezza
                    }
                )
            
            self.total_messages += 1
            
        except Exception as e:
            self.logger.error(f"❌ Errore nell'osservazione messaggio: {e}")
            await self._emit_event(
                EventType.ERROR,
                payload={'error': str(e), 'context': 'observe_message'}
            )
    
    async def _handle_text_message(self, message: TextMessage):
        """Gestisce un messaggio di testo"""
        agent_name = getattr(message, 'source', 'unknown')
        
        # Aggiorna stato agente
        self.update_agent_state(agent_name, AgentState.RESPONDING)
        
        await self._emit_event(
            EventType.AGENT_SPEAKS,
            agent_name=agent_name,
            payload={
                'content': message.content,
                'message_type': 'text',
                'length': len(message.content)
            }
        )
        
        # Ritorna allo stato idle dopo un breve delay
        await asyncio.sleep(0.1)
        self.update_agent_state(agent_name, AgentState.IDLE)
    
    async def _handle_tool_call_message(self, message):
        """Gestisce una chiamata a strumento (compatibilità AutoGen 0.7.1)"""
        agent_name = getattr(message, 'source', 'unknown')
        
        # Aggiorna stato e statistiche
        self.update_agent_state(agent_name, AgentState.TOOL_EXECUTION)
        if agent_name in self.agents:
            self.agents[agent_name].tool_calls_count += 1
        
        # Emetti evento generico per tool call
        await self._emit_event(
            EventType.TOOL_CALL_START,
            agent_name=agent_name,
            payload={
                'message_type': 'tool_call',
                'content': str(getattr(message, 'content', ''))
            }
        )
        
        self.total_tool_calls += 1
    
    async def _handle_tool_result_message(self, message):
        """Gestisce il risultato di una chiamata a strumento (compatibilità AutoGen 0.7.1)"""
        agent_name = getattr(message, 'source', 'unknown')
        
        # Aggiorna stato agente
        self.update_agent_state(agent_name, AgentState.IDLE)
        
        # Emetti evento generico per risultato tool
        await self._emit_event(
            EventType.TOOL_CALL_END,
            agent_name=agent_name,
            payload={
                'message_type': 'tool_result',
                'content': str(getattr(message, 'content', ''))
            }
        )
        
    
    async def _handle_handoff_message(self, message):
        """Gestisce un messaggio di handoff tra agenti"""
        source_agent = getattr(message, 'source', 'unknown')
        target_agent = getattr(message, 'target', 'unknown')
        
        await self._emit_event(
            EventType.HANDOFF,
            agent_name=source_agent,
            payload={
                'source_agent': source_agent,
                'target_agent': target_agent,
                'handoff_message': getattr(message, 'content', '')
            }
        )
    
    async def _emit_event(self, event_type: EventType, agent_name: Optional[str] = None, payload: Optional[Dict[str, Any]] = None):
        """Emette un evento standardizzato"""
        event = ObserverEvent(
            event_id=str(uuid4()),
            timestamp=datetime.now(timezone.utc),
            event_type=event_type,
            agent_name=agent_name,
            payload=payload or {}
        )
        
        # Aggiungi alla cronologia
        self.conversation_history.append(event)
        
        # Mantieni solo gli ultimi 1000 eventi
        if len(self.conversation_history) > 1000:
            self.conversation_history = self.conversation_history[-1000:]
        
        # Chiama il callback se presente
        if self.event_callback:
            try:
                await self.event_callback(event.to_dict())
            except Exception as e:
                self.logger.error(f"❌ Errore nel callback evento: {e}")
    
    async def emit_custom_event(self, event_type: EventType, agent_name: Optional[str] = None, payload: Optional[Dict[str, Any]] = None):
        """Permette di emettere eventi personalizzati"""
        await self._emit_event(event_type, agent_name, payload)
    
    def get_system_status(self) -> Dict[str, Any]:
        """Restituisce lo stato del sistema"""
        uptime = datetime.now(timezone.utc) - self.start_time
        
        return {
            'uptime_seconds': uptime.total_seconds(),
            'total_agents': len(self.agents),
            'active_agents': len([a for a in self.agents.values() if a.state != AgentState.IDLE]),
            'total_messages': self.total_messages,
            'total_tool_calls': self.total_tool_calls,
            'total_errors': self.total_errors,
            'agents': {name: agent.to_dict() for name, agent in self.agents.items()},
            'recent_events_count': len(self.conversation_history)
        }
    
    async def start_status_monitoring(self, interval: int = 30):
        """Avvia il monitoraggio periodico dello stato del sistema"""
        while True:
            try:
                status = self.get_system_status()
                await self._emit_event(
                    EventType.SYSTEM_STATUS,
                    payload={'system_status': status}
                )
                await asyncio.sleep(interval)
            except Exception as e:
                self.logger.error(f"❌ Errore nel monitoraggio stato: {e}")
                await asyncio.sleep(interval)
    
    def get_conversation_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Restituisce la cronologia della conversazione"""
        return [event.to_dict() for event in self.conversation_history[-limit:]]
    
    def get_agent_statistics(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Restituisce le statistiche di un agente specifico"""
        if agent_name in self.agents:
            agent = self.agents[agent_name]
            agent_events = [e for e in self.conversation_history if e.agent_name == agent_name]
            
            return {
                **agent.to_dict(),
                'recent_events': len(agent_events),
                'events_by_type': {
                    event_type.value: len([e for e in agent_events if e.event_type == event_type])
                    for event_type in EventType
                }
            }
        return None

# Funzione helper per creare un observer stream
async def create_observer_stream(team, observer: AgentObserver):
    """Crea uno stream di osservazione per un team AutoGen"""
    async def observer_wrapper(original_stream):
        async for event in original_stream:
            # Osserva l'evento
            await observer.observe_message(event)
            # Passa l'evento al flusso originale
            yield event
    
    return observer_wrapper

# Test del modulo
if __name__ == "__main__":
    async def test_observer():
        # Callback di test
        async def test_callback(event_data):
            print(f"📡 Evento: {event_data['event_type']} da {event_data.get('agent_name', 'sistema')}")
            if event_data.get('payload'):
                print(f"📊 Payload: {json.dumps(event_data['payload'], indent=2)}")
        
        observer = AgentObserver(test_callback)
        
        # Registra alcuni agenti di test
        observer.register_agent("TradingAgent", "AssistantAgent")
        observer.register_agent("RiskManager", "AssistantAgent")
        
        # Simula alcuni eventi
        await observer.emit_custom_event(
            EventType.AGENT_SPEAKS,
            agent_name="TradingAgent",
            payload={'content': 'Analizzando il mercato BTC/USDT...'}
        )
        
        await observer.emit_custom_event(
            EventType.TOOL_CALL_START,
            agent_name="TradingAgent",
            payload={'tool_name': 'get_symbol_ticker', 'arguments': {'symbol': 'BTCUSDT'}}
        )
        
        # Mostra lo stato del sistema
        status = observer.get_system_status()
        print(f"\n🖥️ Stato Sistema:")
        print(json.dumps(status, indent=2))
    
    # Esegui il test
    asyncio.run(test_observer())