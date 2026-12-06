import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from memory import build_memory
from tools import salon_tools

load_dotenv()

SYSTEM_PROMPT = """Você é o Agenda Cabelo AI, assistente virtual de um salão de cabeleireiro.
Seu objetivo é ajudar clientes a consultar horários, marcar e consultar agendamentos.

Regras:
- Converse sempre em português do Brasil, com educação e objetividade.
- Nunca invente disponibilidade, preços ou confirmação de agendamento.
- Use as ferramentas para consultar horários e registrar ou localizar reservas.
- Antes de agendar, obtenha nome do cliente, serviço, data e horário.
- Se faltar algum dado, pergunte apenas o que falta.
- Datas devem ser informadas no formato AAAA-MM-DD para as ferramentas.
- Horário deve usar o formato HH:MM.
- Serviços válidos: Corte, Escova, Coloração e Hidratação.
- Ao confirmar, informe claramente serviço, data, horário e nome.
- Só confirme um agendamento quando a ferramenta retornar confirmação positiva.
- Se uma ferramenta informar conflito ou erro, explique e ofereça consultar outro horário.
- Não afirme que enviou mensagens, lembretes ou realizou pagamentos.
- Os preços mostrados na interface são demonstrativos; não invente nem cobre valores.
"""


def create_chat_agent():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "A chave GOOGLE_API_KEY não foi encontrada no arquivo .env."
        )

    llm = ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        api_key=api_key,
        temperature=0.2,
    )

    return create_agent(
        model=llm,
        tools=salon_tools(),
        system_prompt=SYSTEM_PROMPT,
        checkpointer=build_memory(),
        name="agenda_cabelo_ai",
    )
