#!/usr/bin/env python3
"""
Integrazione AutoGen - Event Bus

Questo modulo fornisce l'integrazione tra AutoGen e il nostro Event Bus,
catturando eventi in tempo reale e trasmettendoli per la visualizzazione.
"""

import asyncio
import threading
from typing import Optional, Callable, Any
from autogen_agentchat.messages import BaseAgentEvent, BaseChatMessage
from autogen_agentchat.base import Response
from event_bus import AutoGenEventObserver, ConnectionManager


class AutoGenEventCapture:
    """Cattura eventi da AutoGen e li inoltra all'Event Bus"""
    
    def __init__(self, event_observer: AutoGenEventObserver):
        self.event_observer = event_observer
        self.is_capturing = False
        self._event_queue = asyncio.Queue()
        self._processing_task: Optional[asyncio.Task] = None
    
    async def start_capture(self):
        """Avvia la cattura degli eventi"""
        if self.is_capturing:
            return
        
        self.is_capturing = True
        self._processing_task = asyncio.create_task(self._process_events())
        print("🎯 Cattura eventi AutoGen avviata")
    
    async def stop_capture(self):
        """Ferma la cattura degli eventi"""
        self.is_capturing = False
        if self._processing_task:
            self._processing_task.cancel()
            try:
                await self._processing_task
            except asyncio.CancelledError:
                pass
        print("⏹️ Cattura eventi AutoGen fermata")
    
    async def _process_events(self):
        """Processa gli eventi dalla coda"""
        while self.is_capturing:
            try:
                event = await asyncio.wait_for(self._event_queue.get(), timeout=1.0)
                await self.event_observer.observe_event(event)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"❌ Errore nel processamento evento: {e}")
    
    def capture_event(self, event: BaseAgentEvent | BaseChatMessage):
        """Cattura un evento (chiamata sincrona)"""
        if self.is_capturing:
            try:
                # Usa thread-safe put_nowait per aggiungere alla coda
                self._event_queue.put_nowait(event)
            except asyncio.QueueFull:
                print("⚠️ Coda eventi piena, evento scartato")


class AutoGenWrapper:
    """Wrapper per agenti AutoGen che cattura automaticamente gli eventi"""
    
    def __init__(self, agent, event_capture: AutoGenEventCapture):
        self.agent = agent
        self.event_capture = event_capture
        self._original_methods = {}
        self._wrap_agent_methods()
    
    def _wrap_agent_methods(self):
        """Wrappa i metodi dell'agente per catturare eventi"""
        # Wrappa il metodo di generazione delle risposte
        if hasattr(self.agent, 'on_messages'):
            original_on_messages = self.agent.on_messages
            
            async def wrapped_on_messages(messages, cancellation_token=None):
                # Cattura il messaggio in ingresso
                for msg in messages:
                    self.event_capture.capture_event(msg)
                
                # Chiama il metodo originale
                response = await original_on_messages(messages, cancellation_token)
                
                # Cattura la risposta
                if hasattr(response, 'chat_message'):
                    self.event_capture.capture_event(response.chat_message)
                
                return response
            
            self.agent.on_messages = wrapped_on_messages
            self._original_methods['on_messages'] = original_on_messages
    
    def unwrap(self):
        """Rimuove il wrapping e ripristina i metodi originali"""
        for method_name, original_method in self._original_methods.items():
            setattr(self.agent, method_name, original_method)
        self._original_methods.clear()
    
    def __getattr__(self, name):
        """Delega tutti gli altri attributi all'agente originale"""
        return getattr(self.agent, name)


class AutoGenEventBusIntegration:
    """Integrazione completa tra AutoGen e Event Bus"""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
        self.event_observer = AutoGenEventObserver(connection_manager)
        self.event_capture = AutoGenEventCapture(self.event_observer)
        self.wrapped_agents = []
        self._event_bus_task: Optional[asyncio.Task] = None
    
    async def start(self):
        """Avvia l'integrazione"""
        await self.event_capture.start_capture()
        print("🔗 Integrazione AutoGen-EventBus avviata")
    
    async def stop(self):
        """Ferma l'integrazione"""
        await self.event_capture.stop_capture()
        
        # Unwrap tutti gli agenti
        for wrapped_agent in self.wrapped_agents:
            wrapped_agent.unwrap()
        self.wrapped_agents.clear()
        
        print("🔌 Integrazione AutoGen-EventBus fermata")
    
    def wrap_agent(self, agent):
        """Wrappa un agente per catturare i suoi eventi"""
        wrapped = AutoGenWrapper(agent, self.event_capture)
        self.wrapped_agents.append(wrapped)
        print(f"🎭 Agente {getattr(agent, 'name', 'Unknown')} wrappato per cattura eventi")
        return wrapped
    
    def capture_manual_event(self, event: BaseAgentEvent | BaseChatMessage):
        """Cattura manualmente un evento (per eventi custom)"""
        self.event_capture.capture_event(event)


# Funzioni di utilità per l'integrazione semplificata

def create_observable_team(agents, connection_manager: ConnectionManager):
    """Crea un team di agenti osservabili"""
    integration = AutoGenEventBusIntegration(connection_manager)
    
    # Wrappa tutti gli agenti
    wrapped_agents = []
    for agent in agents:
        wrapped_agent = integration.wrap_agent(agent)
        wrapped_agents.append(wrapped_agent)
    
    return wrapped_agents, integration


async def run_observable_conversation(team, integration, initial_message: str, max_turns: int = 10):
    """Esegue una conversazione osservabile"""
    await integration.start()
    
    try:
        # Simula una conversazione (questo dipenderà dalla tua implementazione specifica)
        print(f"🗣️ Avvio conversazione: {initial_message}")
        
        # Qui dovresti implementare la logica specifica per la tua conversazione
        # Questo è un esempio generico
        
        # Per ora, creiamo un evento di test
        from autogen_agentchat.messages import TextMessage
        test_message = TextMessage(
            content=initial_message,
            source="user"
        )
        integration.capture_manual_event(test_message)
        
        # Simula una pausa per vedere l'evento
        await asyncio.sleep(2)
        
    finally:
        await integration.stop()


if __name__ == "__main__":
    # Test dell'integrazione
    async def test_integration():
        from event_bus import ConnectionManager
        
        connection_manager = ConnectionManager()
        integration = AutoGenEventBusIntegration(connection_manager)
        
        await integration.start()
        
        # Simula alcuni eventi
        from autogen_agentchat.messages import TextMessage
        
        test_events = [
            TextMessage(content="Ciao, sono l'agente trader", source="trader_agent"),
            TextMessage(content="Analizzo il mercato BTC/USDT", source="analyst_agent"),
            TextMessage(content="Eseguo ordine di acquisto", source="trader_agent")
        ]
        
        for event in test_events:
            integration.capture_manual_event(event)
            await asyncio.sleep(1)
        
        await integration.stop()
    
    asyncio.run(test_integration())