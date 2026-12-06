import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

DB_PATH = Path(__file__).with_name("agenda_salao.db")
OPENING_HOURS = [f"{hour:02d}:00" for hour in range(9, 18)]
WEEKDAYS = {0, 1, 2, 3, 4, 5}  # segunda a sábado

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_cliente TEXT NOT NULL,
                servico TEXT NOT NULL,
                data TEXT NOT NULL,
                horario TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(data, horario)
            )
        """)
        conn.commit()

def get_available_slots(data):
    day = datetime.strptime(data, "%Y-%m-%d").date()
    if day.weekday() not in WEEKDAYS:
        return []
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT horario FROM appointments WHERE data = ?", (data,)
        ).fetchall()
    booked = {row["horario"] for row in rows}
    slots = [slot for slot in OPENING_HOURS if slot not in booked]
    if day == datetime.now().date():
        current_time = datetime.now().strftime("%H:%M")
        slots = [slot for slot in slots if slot > current_time]
    return slots

def create_appointment(nome_cliente, servico, data, horario):
    if not nome_cliente:
        return "Não foi possível agendar: informe o nome do cliente."
    if horario not in OPENING_HOURS:
        return "Horário fora do expediente. O salão atende das 09:00 às 17:00, de segunda a sábado."
    day = datetime.strptime(data, "%Y-%m-%d").date()
    if day.weekday() not in WEEKDAYS:
        return "O salão não atende aos domingos. Escolha outro dia."
    if horario not in get_available_slots(data):
        return "Esse horário não está disponível. Consulte os horários livres e escolha outro."
    try:
        with get_connection() as conn:
            conn.execute(
                """INSERT INTO appointments
                (nome_cliente, servico, data, horario, created_at)
                VALUES (?, ?, ?, ?, ?)""",
                (nome_cliente, servico, data, horario, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        return f"Agendamento confirmado: {servico} para {nome_cliente}, em {data} às {horario}."
    except sqlite3.IntegrityError:
        return "Esse horário acabou de ser reservado. Escolha outro horário."

def get_appointments(nome_cliente):
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT nome_cliente, servico, data, horario
            FROM appointments
            WHERE lower(nome_cliente) = lower(?)
            ORDER BY data, horario""",
            (nome_cliente,),
        ).fetchall()
    return [dict(row) for row in rows]
