import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, date, timedelta

# Banco oficial: sempre o aion.db localizado na raiz do projeto.
BASE_DIR = Path(__file__).resolve().parent.parent
DB_NAME = str(BASE_DIR / "aion.db")

@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contratos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                prioridade INTEGER NOT NULL DEFAULT 2,
                ativo INTEGER NOT NULL DEFAULT 1
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS historico_operacional (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                total_alvos INTEGER NOT NULL,
                alvos_cumpridos INTEGER NOT NULL,
                taxa_eficiencia REAL NOT NULL,
                classificacao TEXT NOT NULL,
                debrief TEXT
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS registros_atividades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                contrato_id INTEGER NOT NULL,
                titulo TEXT NOT NULL,
                data_hora TEXT NOT NULL,
                relato TEXT NOT NULL
            )
        """)

        # Popula contratos iniciais caso a tabela esteja vazia
        cursor.execute("SELECT COUNT(*) FROM contratos")
        if cursor.fetchone()[0] == 0:
            contratos_iniciais = [
                ("Lógica de Programação & ADS", 1),
                ("Treino de Calistenia", 1),
                ("Leitura Estratégica", 2),
                ("Revisão de Código / Projeto", 2)
            ]
            cursor.executemany("INSERT INTO contratos (titulo, prioridade) VALUES (?, ?)", contratos_iniciais)
        conn.commit()

def listar_contratos():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, titulo, prioridade FROM contratos WHERE ativo = 1")
        return [dict(row) for row in cursor.fetchall()]

def adicionar_contrato(titulo, prioridade):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO contratos (titulo, prioridade) VALUES (?, ?)", (titulo, prioridade))
        conn.commit()

def salvar_relatorio(data, total, cumpridos, eficiencia, classificacao, debrief):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO historico_operacional 
            (data, total_alvos, alvos_cumpridos, taxa_eficiencia, classificacao, debrief)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (data, total, cumpridos, eficiencia, classificacao, debrief))
        conn.commit()

def obter_historico(limite=15):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT data, total_alvos, alvos_cumpridos, taxa_eficiencia, classificacao, debrief
            FROM historico_operacional
            ORDER BY id DESC LIMIT ?
        """, (limite,))
        return cursor.fetchall()

def calcular_streak():
    """Conta dias consecutivos (não relatórios) com eficiência >= 75%.

    Mais de uma auditoria no mesmo dia conta como um único dia. Um dia
    é considerado válido se ao menos um relatório daquele dia atingir 75%.
    A sequência permanece ativa durante o dia seguinte, até haver nova auditoria.
    """
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT data, taxa_eficiencia FROM historico_operacional ORDER BY id DESC")
        rows = cursor.fetchall()

    melhores_por_dia = {}
    for row in rows:
        try:
            dia = date.fromisoformat(str(row["data"])[:10])
        except (TypeError, ValueError):
            continue
        melhores_por_dia[dia] = max(
            melhores_por_dia.get(dia, 0.0), float(row["taxa_eficiencia"] or 0.0)
        )

    hoje = date.today()
    dia_referencia = hoje if melhores_por_dia.get(hoje, 0.0) >= 75.0 else hoje - timedelta(days=1)
    if melhores_por_dia.get(dia_referencia, 0.0) < 75.0:
        return 0

    streak = 0
    while melhores_por_dia.get(dia_referencia, 0.0) >= 75.0:
        streak += 1
        dia_referencia -= timedelta(days=1)
    return streak


def calcular_progresso_streak(meta_dias=5):
    """Retorna (percentual, dias_contados, meta) para a meta visual da sequência."""
    meta = max(1, int(meta_dias))
    dias = calcular_streak()
    percentual = min(100, round((dias / meta) * 100))
    return percentual, dias, meta


def salvar_registro_atividade(contrato_id, titulo, relato):
    """Salva um relato individual associado a um contrato/alvo."""
    relato = (relato or "").strip()
    if not relato:
        raise ValueError("O relato da atividade não pode ficar vazio.")

    data_hora = datetime.now().astimezone().isoformat(timespec="seconds")
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO registros_atividades
               (contrato_id, titulo, data_hora, relato)
               VALUES (?, ?, ?, ?)""",
            (contrato_id, titulo, data_hora, relato)
        )
        conn.commit()
        return cursor.lastrowid


def obter_registros_atividade(contrato_id=None, limite=50):
    """Retorna relatos individuais, opcionalmente filtrados por contrato."""
    with get_connection() as conn:
        cursor = conn.cursor()
        if contrato_id is None:
            cursor.execute(
                """SELECT id, contrato_id, titulo, data_hora, relato
                   FROM registros_atividades ORDER BY id DESC LIMIT ?""",
                (limite,)
            )
        else:
            cursor.execute(
                """SELECT id, contrato_id, titulo, data_hora, relato
                   FROM registros_atividades WHERE contrato_id = ?
                   ORDER BY id DESC LIMIT ?""",
                (contrato_id, limite)
            )
        return [dict(row) for row in cursor.fetchall()]
