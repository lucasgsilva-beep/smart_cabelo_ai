import uuid

import streamlit as st

from agent import create_chat_agent
from database import initialize_database

st.set_page_config(page_title="Agenda Cabelo AI", page_icon="💇", layout="centered")
initialize_database()

st.title("💇 Agenda Cabelo AI")
st.caption("Assistente inteligente para agendamento de serviços de cabeleireiro")

with st.sidebar:
    st.subheader("Configuração")
    st.write("O agente usa Gemini via LangChain. Configure sua chave no arquivo `.env`.")
    st.markdown("**Serviços disponíveis**")
    st.write("- Corte: R$ 50,00")
    st.write("- Escova: R$ 40,00")
    st.write("- Coloração: R$ 150,00")
    st.write("- Hidratação: R$ 80,00")
    st.divider()
    st.caption("Os horários são demonstrativos e ficam armazenados localmente em SQLite.")

    if st.button("Limpar conversa", use_container_width=True):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "agent" not in st.session_state:
    st.session_state.agent = None

if st.session_state.agent is None:
    try:
        st.session_state.agent = create_chat_agent()
    except Exception as exc:
        st.error(f"Não foi possível iniciar o agente: {exc}")
        st.info("Confira se a variável GOOGLE_API_KEY está configurada no arquivo .env.")
        st.stop()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ex.: Quero marcar um corte amanhã às 14h. Meu nome é Ana.")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Pensando e consultando a agenda..."):
            try:
                response = st.session_state.agent.invoke(
                    {"messages": [{"role": "user", "content": prompt}]},
                    config={
                        "configurable": {
                            "thread_id": st.session_state.thread_id
                        }
                    },
                )
                final_message = response["messages"][-1]
                answer = final_message.content

                if isinstance(answer, list):
                    answer = "\n".join(
                        block.get("text", str(block))
                        if isinstance(block, dict)
                        else str(block)
                        for block in answer
                    )

                if not isinstance(answer, str):
                    answer = str(answer)

            except Exception as exc:
                answer = (
                    "Ocorreu um erro ao processar sua solicitação. "
                    "Verifique a chave da API e sua conexão e tente novamente. "
                    f"Detalhe técnico: {exc}"
                )

            st.markdown(answer)

    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )
