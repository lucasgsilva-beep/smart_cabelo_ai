from langgraph.checkpoint.memory import InMemorySaver


def build_memory():
    """Cria memória conversacional em memória para o agente LangChain 1.x."""
    return InMemorySaver()
