#!/usr/bin/env python3
"""
Test di Integrazione Sistema Completo

Questo script testa l'integrazione tra tutti i componenti:
- Event Bus
- AutoGen Integration
- WebSocket Communication
- Agent Observability
"""

import asyncio
import json
import time
from typing import List
import websockets
from autogen_agentchat.messages import TextMessage
from event_bus import ConnectionManager, AutoGenEventObserver
from autogen_integration import AutoGenEventBusIntegration


class MockAgent:
    """Agente mock per i test"""
    
    def __init__(self, name: str):
        self.name = name
        self.state = "idle"
    
    async def on_messages(self, messages, cancellation_token=None):
        """Simula la risposta di un agente"""
        await asyncio.sleep(0.5)  # Simula processing
        
        response_content = f"Risposta da {self.name}: Ho processato {len(messages)} messaggi"
        
        # Simula una risposta
        class MockResponse:
            def __init__(self, content):
                self.chat_message = TextMessage(content=content, source=self.name)
        
        return MockResponse(response_content)


async def test_event_bus_basic():
    """Test base dell'Event Bus"""
    print("🧪 Test Event Bus Base...")
    
    connection_manager = ConnectionManager()
    event_observer = AutoGenEventObserver(connection_manager)
    
    # Crea eventi di test
    test_events = [
        TextMessage(content="Ciao, sono il trader", source="trader_agent"),
        TextMessage(content="Analizzo BTC/USDT", source="analyst_agent"),
        TextMessage(content="Eseguo ordine", source="trader_agent")
    ]
    
    # Processa eventi
    for event in test_events:
        await event_observer.observe_event(event)
    
    # Verifica cronologia
    assert len(connection_manager.event_history) == 3
    print("✅ Event Bus base funziona correttamente")


async def test_autogen_integration():
    """Test integrazione AutoGen"""
    print("🧪 Test Integrazione AutoGen...")
    
    connection_manager = ConnectionManager()
    integration = AutoGenEventBusIntegration(connection_manager)
    
    # Crea agenti mock
    trader_agent = MockAgent("TraderAgent")
    analyst_agent = MockAgent("AnalystAgent")
    
    # Wrappa agenti
    wrapped_trader = integration.wrap_agent(trader_agent)
    wrapped_analyst = integration.wrap_agent(analyst_agent)
    
    await integration.start()
    
    try:
        # Simula conversazione
        test_messages = [
            TextMessage(content="Analizza il mercato", source="user")
        ]
        
        # Test trader
        response = await wrapped_trader.on_messages(test_messages)
        assert response is not None
        
        # Test analyst
        response = await wrapped_analyst.on_messages(test_messages)
        assert response is not None
        
        # Verifica eventi catturati
        await asyncio.sleep(1)  # Aspetta processing
        assert len(connection_manager.event_history) > 0
        
        print("✅ Integrazione AutoGen funziona correttamente")
        
    finally:
        await integration.stop()


async def test_websocket_communication():
    """Test comunicazione WebSocket"""
    print("🧪 Test Comunicazione WebSocket...")
    
    # Avvia Event Bus in background
    import threading
    from event_bus import start_event_bus
    
    def run_event_bus():
        start_event_bus(host="localhost", port=8002)  # Porta diversa per test
    
    server_thread = threading.Thread(target=run_event_bus, daemon=True)
    server_thread.start()
    
    # Aspetta che il server si avvii
    await asyncio.sleep(3)
    
    try:
        # Test connessione WebSocket
        uri = "ws://localhost:8002/ws"
        async with websockets.connect(uri) as websocket:
            print("✅ Connessione WebSocket stabilita")
            
            # Test ping
            ping_message = json.dumps({"command": "PING"})
            await websocket.send(ping_message)
            
            response = await asyncio.wait_for(websocket.recv(), timeout=5)
            response_data = json.loads(response)
            
            assert response_data.get("response") == "PONG"
            print("✅ Ping/Pong WebSocket funziona")
            
    except Exception as e:
        print(f"❌ Errore test WebSocket: {e}")
        raise


async def test_end_to_end():
    """Test end-to-end completo"""
    print("🧪 Test End-to-End Completo...")
    
    # Avvia sistema completo
    import threading
    from event_bus import start_event_bus
    
    def run_event_bus():
        start_event_bus(host="localhost", port=8003)  # Porta diversa per test
    
    server_thread = threading.Thread(target=run_event_bus, daemon=True)
    server_thread.start()
    
    await asyncio.sleep(3)
    
    # Crea integrazione
    connection_manager = ConnectionManager()
    integration = AutoGenEventBusIntegration(connection_manager)
    
    # Crea agenti
    agents = [
        MockAgent("TraderAgent"),
        MockAgent("AnalystAgent"),
        MockAgent("RiskManager")
    ]
    
    wrapped_agents = [integration.wrap_agent(agent) for agent in agents]
    
    await integration.start()
    
    # Client WebSocket per monitorare eventi
    events_received = []
    
    async def websocket_client():
        uri = "ws://localhost:8003/ws"
        try:
            async with websockets.connect(uri) as websocket:
                while True:
                    message = await websocket.recv()
                    event_data = json.loads(message)
                    if event_data.get("event_type"):
                        events_received.append(event_data)
        except Exception:
            pass
    
    # Avvia client WebSocket
    websocket_task = asyncio.create_task(websocket_client())
    
    try:
        # Simula conversazione multi-agente
        test_messages = [
            TextMessage(content="Analizza BTC/USDT", source="user")
        ]
        
        # Ogni agente processa il messaggio
        for agent in wrapped_agents:
            response = await agent.on_messages(test_messages)
            await asyncio.sleep(0.5)  # Pausa tra agenti
        
        # Aspetta che gli eventi siano processati
        await asyncio.sleep(2)
        
        # Verifica risultati
        assert len(connection_manager.event_history) >= len(agents)
        print(f"✅ Eventi nella cronologia: {len(connection_manager.event_history)}")
        
        # Verifica eventi WebSocket
        websocket_task.cancel()
        print(f"✅ Eventi ricevuti via WebSocket: {len(events_received)}")
        
        # Verifica che gli agenti abbiano stati diversi
        agent_states = integration.event_observer.agent_states
        assert len(agent_states) >= len(agents)
        print(f"✅ Stati agenti tracciati: {list(agent_states.keys())}")
        
        print("✅ Test End-to-End completato con successo!")
        
    finally:
        await integration.stop()
        websocket_task.cancel()


async def test_performance():
    """Test delle prestazioni"""
    print("🧪 Test Prestazioni...")
    
    connection_manager = ConnectionManager()
    integration = AutoGenEventBusIntegration(connection_manager)
    
    await integration.start()
    
    try:
        # Test con molti eventi
        start_time = time.time()
        
        for i in range(100):
            event = TextMessage(
                content=f"Messaggio di test {i}",
                source=f"agent_{i % 5}"
            )
            integration.capture_manual_event(event)
        
        # Aspetta che tutti gli eventi siano processati
        await asyncio.sleep(2)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        events_per_second = 100 / processing_time
        
        print(f"✅ Processati 100 eventi in {processing_time:.2f}s")
        print(f"✅ Velocità: {events_per_second:.1f} eventi/secondo")
        
        # Verifica che tutti gli eventi siano stati processati
        assert len(connection_manager.event_history) >= 100
        
    finally:
        await integration.stop()


async def run_all_tests():
    """Esegue tutti i test"""
    print("🚀 Avvio Test Suite Completa")
    print("="*50)
    
    tests = [
        ("Event Bus Base", test_event_bus_basic),
        ("Integrazione AutoGen", test_autogen_integration),
        ("Comunicazione WebSocket", test_websocket_communication),
        ("End-to-End", test_end_to_end),
        ("Prestazioni", test_performance)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            print(f"\n🧪 Esecuzione: {test_name}")
            await test_func()
            print(f"✅ {test_name}: PASSATO")
            passed += 1
        except Exception as e:
            print(f"❌ {test_name}: FALLITO - {e}")
            failed += 1
    
    print("\n" + "="*50)
    print(f"📊 RISULTATI FINALI:")
    print(f"✅ Test passati: {passed}")
    print(f"❌ Test falliti: {failed}")
    print(f"📈 Successo: {(passed/(passed+failed)*100):.1f}%")
    
    if failed == 0:
        print("\n🎉 TUTTI I TEST SONO PASSATI!")
        print("🚀 Il sistema è pronto per l'uso")
    else:
        print("\n⚠️ Alcuni test sono falliti")
        print("🔧 Controlla la configurazione e riprova")
    
    return failed == 0


if __name__ == "__main__":
    # Esegui tutti i test
    success = asyncio.run(run_all_tests())
    exit(0 if success else 1)