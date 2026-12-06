# Agenda Cabelo AI 💇

Agente inteligente para atendimento e agendamento de serviços em um salão de cabeleireiro. O projeto utiliza LangChain, Gemini, ferramentas externas (tools), raciocínio no padrão ReAct, memória conversacional, Streamlit e SQLite.

## 1. Problema e solução

Salões recebem solicitações de agendamento por diferentes canais. A conferência manual de horários, o registro dos dados e a consulta de reservas podem consumir tempo e gerar conflitos.

O Agenda Cabelo AI permite que o cliente converse em linguagem natural para:
- consultar horários livres;
- marcar Corte, Escova, Coloração ou Hidratação;
- consultar agendamentos pelo nome;
- complementar informações que estejam faltando durante a conversa.

**Público-alvo:** clientes e pequenos salões de cabeleireiro que desejam automatizar parte do atendimento.

## 2. Tecnologias

- Python 3.10 ou superior (recomendado Python 3.11)
- LangChain 1.x com `create_agent` e ferramentas (`tools`)
- Google Gemini (`gemini-2.5-flash`)
- Streamlit
- SQLite
- python-dotenv

## 3. Ferramentas do agente

| Tool | Função |
|---|---|
| `consultar_horarios` | Consulta os horários disponíveis para uma data |
| `agendar_servico` | Valida os dados e registra uma reserva no SQLite |
| `consultar_agendamentos` | Localiza reservas pelo nome do cliente |

O agente segue o ciclo ReAct: analisa a solicitação, escolhe uma ferramenta, observa o resultado e então decide se precisa executar outra ação ou responder ao cliente.

## 4. Memória conversacional

O projeto usa `InMemorySaver` como checkpointer do LangGraph para manter o histórico de mensagens por conversa (`thread_id`). Assim, o usuário pode fornecer dados em mensagens separadas, por exemplo: primeiro dizer que deseja um corte e depois informar o nome e o horário. A memória fica em RAM e é reiniciada quando o processo é encerrado; os agendamentos continuam salvos no SQLite.

A memória é mantida em memória durante a execução da sessão; os agendamentos, por sua vez, são persistidos no banco SQLite local.

## 5. Regras demonstrativas da agenda

- Atendimento de segunda-feira a sábado.
- Horários de hora em hora, das 09:00 às 17:00.
- Não permite agendamento no passado.
- Um único agendamento por horário e data.
- Serviços: Corte, Escova, Coloração e Hidratação.
- Os preços exibidos na barra lateral são apenas exemplos e não são cobrados pelo sistema.

Para adaptar o projeto a um salão real, ajuste horários, dias de atendimento, serviços, preços e regras de duração de cada serviço em `database.py`, `tools.py` e `app.py`.

## 6. Instalação e execução

### Pré-requisitos
- Python 3.10 ou superior.
- Chave de API do Google AI Studio para usar o Gemini.
- Conexão com a internet para acessar o modelo.

### Passo a passo

1. Extraia o ZIP e abra a pasta do projeto no terminal.
2. Crie um ambiente virtual:

   Windows:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   macOS/Linux:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Copie `.env.example` para `.env` e informe sua chave:
   ```env
   GOOGLE_API_KEY=sua_chave_real
   GEMINI_MODEL=gemini-2.5-flash
   ```

5. Inicie a interface:
   ```bash
   streamlit run app.py
   ```

O navegador abrirá a aplicação localmente. O arquivo `agenda_salao.db` será criado automaticamente na pasta do projeto.

## 7. Casos de uso para validação

Os testes abaixo são roteiros sugeridos para execução após configurar a chave da API. Como a disponibilidade depende da data em que o programa for executado e da agenda local, os resultados devem ser observados no ambiente de execução, não presumidos.

| Caso | Entrada de teste | Resultado esperado |
|---|---|---|
| Consulta | “Quais horários estão livres em 2027-01-12?” | O agente consulta a ferramenta e lista os horários livres, se houver |
| Agendamento completo | “Quero marcar corte para Ana em 2027-01-12 às 14:00” | O agente registra a reserva se o horário estiver livre |
| Informação faltante | “Quero fazer uma escova” | O agente pergunta nome, data e horário que faltam |
| Conflito | Tentar reservar novamente uma data/horário já ocupado | A ferramenta informa que o horário não está disponível |
| Consulta de reserva | “Quais são meus agendamentos? Meu nome é Ana” | O agente consulta o banco e apresenta as reservas encontradas |
| Dia sem atendimento | Tentar agendar em um domingo | A ferramenta informa que o salão não atende nesse dia |

### O que observar nos testes
- Se o agente escolhe a ferramenta adequada.
- Se solicita dados que ainda não foram informados.
- Se não confirma reservas sem retorno positivo do banco.
- Se usa o contexto anterior da conversa.
- Se trata horários ocupados e entradas inválidas.

## 8. Como o agente facilita o trabalho

Sem o agente, uma pessoa do salão precisaria interpretar cada mensagem, perguntar os dados ausentes, abrir a agenda, verificar conflitos e registrar a reserva manualmente. Com o sistema, o cliente pode fazer a solicitação em linguagem natural e o agente coordena as consultas e o registro por ferramentas.

A solução é um protótipo acadêmico. Para uso comercial, recomenda-se acrescentar autenticação, proteção de dados, confirmação humana opcional, cancelamento/remarcação, políticas de duração por serviço, backups e integração com uma agenda externa.

## 9. Estrutura do projeto

```text
smart_cabelo_ai/
├── app.py
├── agent.py
├── tools.py
├── memory.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 10. Uso responsável de IA e referências

O código e a documentação deste protótipo foram elaborados com auxílio do **ChatGPT (OpenAI), modelo GPT-6**, em 06/12/2026. A pessoa estudante deve revisar, executar e compreender o código antes da entrega e declarar o uso da ferramenta conforme as regras da instituição.

Referências técnicas:
- LangChain – Agents: https://docs.langchain.com/oss/python/langchain/agents
- LangChain Google GenAI: https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai
- Streamlit – documentação: https://docs.streamlit.io/
- Python – sqlite3: https://docs.python.org/3/library/sqlite3.html
- Google AI Studio: https://aistudio.google.com/

**Observação:** APIs e bibliotecas podem mudar. Se ocorrer incompatibilidade de versão, consulte a documentação oficial e ajuste as dependências.
