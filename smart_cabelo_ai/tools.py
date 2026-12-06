from datetime import date, datetime
from langchain_core.tools import tool
from database import (
    get_available_slots,
    create_appointment,
    get_appointments,
)

SERVICES = {
    "corte": "Corte",
    "escova": "Escova",
    "coloracao": "Coloração",
    "coloração": "Coloração",
    "hidratacao": "Hidratação",
    "hidratação": "Hidratação",
}

@tool
def consultar_horarios(data: str) -> str:
    """Consulta os horários livres no salão em uma data. Informe a data no formato AAAA-MM-DD."""
    try:
        parsed = datetime.strptime(data, "%Y-%m-%d").date()
    except ValueError:
        return "Data inválida. Use o formato AAAA-MM-DD."
    if parsed < date.today():
        return "Não é possível consultar horários no passado."
    slots = get_available_slots(data)
    if not slots:
        return "Não há horários disponíveis nessa data, ou o salão não atende nesse dia. Consulte outra data."
    return f"Horários disponíveis em {data}: " + ", ".join(slots)

@tool
def agendar_servico(nome_cliente: str, servico: str, data: str, horario: str) -> str:
    """Registra um agendamento. Requer nome do cliente, serviço, data AAAA-MM-DD e horário HH:MM."""
    normalized = SERVICES.get(servico.strip().lower())
    if not normalized:
        return "Serviço inválido. Escolha: Corte, Escova, Coloração ou Hidratação."
    try:
        parsed = datetime.strptime(data, "%Y-%m-%d").date()
        datetime.strptime(horario, "%H:%M")
    except ValueError:
        return "Data ou horário inválido. Use AAAA-MM-DD e HH:MM."
    if parsed < date.today():
        return "Não é possível agendar no passado."
    return create_appointment(nome_cliente.strip(), normalized, data, horario)

@tool
def consultar_agendamentos(nome_cliente: str) -> str:
    """Consulta agendamentos futuros pelo nome do cliente."""
    if not nome_cliente.strip():
        return "Informe o nome do cliente para consultar."
    appointments = get_appointments(nome_cliente.strip())
    if not appointments:
        return f"Não encontrei agendamentos para {nome_cliente}."
    lines = [
        f"- {item['servico']} em {item['data']} às {item['horario']} (cliente: {item['nome_cliente']})"
        for item in appointments
    ]
    return "Agendamentos encontrados:\n" + "\n".join(lines)

def salon_tools():
    return [consultar_horarios, agendar_servico, consultar_agendamentos]
