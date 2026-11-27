"""Rotinas seguras de backup do banco SQLite oficial do AION."""
from pathlib import Path
from datetime import datetime
import sqlite3


def _caminhos(db_path=None, pasta_destino=None):
    # Import local evita acoplamento circular e usa sempre o banco oficial.
    if db_path is None:
        from core.database import DB_NAME
        db_path = DB_NAME
    origem = Path(db_path).expanduser().resolve()
    destino = Path(pasta_destino).expanduser() if pasta_destino else origem.parent / "backups"
    destino = destino.resolve()
    return origem, destino


def executar_backup_db(db_path=None, pasta_destino=None):
    """Cria snapshot consistente via API SQLite e valida sua integridade."""
    origem, pasta = _caminhos(db_path, pasta_destino)
    if not origem.is_file():
        return False, f"[BACKUP] Banco oficial não encontrado: {origem}"

    try:
        pasta.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S_%f")
        arquivo = pasta / f"aion_backup_{timestamp}.db"

        # SQLite backup API é segura mesmo se o banco estiver aberto pela aplicação.
        with sqlite3.connect(str(origem), timeout=10) as source:
            with sqlite3.connect(str(arquivo), timeout=10) as target:
                source.backup(target)
                resultado = target.execute("PRAGMA integrity_check").fetchone()[0]
                if resultado != "ok":
                    raise sqlite3.DatabaseError(f"integrity_check: {resultado}")

        if not arquivo.is_file() or arquivo.stat().st_size == 0:
            raise OSError("O arquivo de backup ficou vazio.")

        return True, f"[BACKUP] Cópia validada: {arquivo} ({arquivo.stat().st_size} bytes). Não criptografada."
    except Exception as exc:
        try:
            if 'arquivo' in locals() and arquivo.exists():
                arquivo.unlink()
        except OSError:
            pass
        return False, f"[BACKUP] Falha ao criar/validar cópia: {exc}"
