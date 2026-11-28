from pc_agent.memory import AgentMemory

def test_memory_round_trip() -> None:
    memory = AgentMemory()
    memory.remember("browser", "Chrome")
    assert memory.recall("browser") == "Chrome"
