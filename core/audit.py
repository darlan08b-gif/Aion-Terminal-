
import sqlite3
import os
from datetime import datetime


# Caminho do banco principal do AION
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DB_PATH = os.path.join(BASE_DIR, "aion.db")


def inicializar_auditoria(db_path=None):
    """Cria a tabela de auditoria se ela não existir."""

    caminho = db_path or DB_PATH

    with sqlite3.connect(caminho) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS auditoria_eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_hora TEXT NOT NULL,
                acao TEXT NOT NULL,
                nivel TEXT NOT NULL,
                resultado TEXT NOT NULL,
                detalhes TEXT
            )
        """)

    return True


def registrar_evento(
    acao,
    nivel,
    resultado,
    detalhes="",
    db_path=None
):
    """Registra uma atividade no banco SQLite."""

    caminho = db_path or DB_PATH

    inicializar_auditoria(caminho)

    data_hora = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    with sqlite3.connect(caminho) as conn:
        cursor = conn.execute("""
            INSERT INTO auditoria_eventos
            (data_hora, acao, nivel, resultado, detalhes)
            VALUES (?, ?, ?, ?, ?)
        """, (
            data_hora,
            acao,
            nivel,
            resultado,
            detalhes
        ))

        return cursor.lastrowid


def obter_eventos(limite=20, db_path=None):
    """Consulta os eventos mais recentes."""

    caminho = db_path or DB_PATH

    inicializar_auditoria(caminho)

    with sqlite3.connect(caminho) as conn:
        conn.row_factory = sqlite3.Row

        cursor = conn.execute("""
            SELECT *
            FROM auditoria_eventos
            ORDER BY id DESC
            LIMIT ?
        """, (limite,))

        return [dict(row) for row in cursor.fetchall()]


# TESTE INDEPENDENTE
if __name__ == "__main__":

    print("=== AION 4.0 | CORE AUDIT ===")

    banco_teste = os.path.join(
        BASE_DIR,
        "aion_audit_test.db"
    )

    inicializar_auditoria(banco_teste)

    registrar_evento(
        acao="TESTE DE SEGURANCA",
        nivel="CONSULTA",
        resultado="AUTORIZADO",
        detalhes="Primeiro registro de auditoria.",
        db_path=banco_teste
    )

    eventos = obter_eventos(db_path=banco_teste)

    for evento in eventos:
        print(evento)

    print("AUDITORIA OPERACIONAL.")
