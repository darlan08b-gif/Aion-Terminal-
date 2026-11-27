"""Limpeza controlada de artefatos temporários do projeto AION."""
from pathlib import Path


def listar_alvos_lockdown(diretorio_base=None):
    """Lista apenas .pyc e pastas __pycache__; nunca toca em .log ou bancos."""
    base = Path(diretorio_base or Path(__file__).resolve().parent.parent).expanduser().resolve()
    if not base.is_dir():
        return base, []

    alvos = []
    ignorar = {"backups", ".git", ".venv", "venv"}
    for atual, dirs, files in __import__("os").walk(str(base), topdown=True, followlinks=False):
        dirs[:] = [d for d in dirs if d not in ignorar and not (Path(atual) / d).is_symlink()]
        atual_path = Path(atual)
        for nome in list(dirs):
            if nome == "__pycache__":
                alvos.append(atual_path / nome)
                dirs.remove(nome)
        for nome in files:
            caminho = atual_path / nome
            if caminho.suffix == ".pyc" and not caminho.is_symlink():
                alvos.append(caminho)
    return base, sorted(set(alvos), key=lambda p: str(p))


def executar_lockdown(diretorio_base=None, confirmacao=False):
    """Sem confirmação apenas apresenta prévia; com confirmação remove os alvos."""
    base, alvos = listar_alvos_lockdown(diretorio_base)
    if not alvos:
        return True, f"[LOCKDOWN] Nenhum artefato temporário encontrado em {base}.", []

    if confirmacao is not True:
        nomes = "\n".join(f" - {p.relative_to(base)}" for p in alvos[:30])
        if len(alvos) > 30:
            nomes += f"\n - ... e mais {len(alvos) - 30} item(ns)"
        return False, f"[LOCKDOWN] PRÉVIA: {len(alvos)} alvo(s). Nada foi apagado.\n{nomes}\nConfirmação explícita necessária.", alvos

    removidos = 0
    erros = []
    # Diretórios de cache são removidos como unidade; os demais .pyc individualmente.
    for caminho in alvos:
        try:
            if caminho.is_dir() and caminho.name == "__pycache__":
                import shutil
                shutil.rmtree(caminho)
            elif caminho.is_file() and caminho.suffix == ".pyc":
                caminho.unlink()
            else:
                continue
            removidos += 1
        except OSError as exc:
            erros.append(f"{caminho}: {exc}")

    if erros:
        return False, f"[LOCKDOWN] {removidos} item(ns) removido(s); {len(erros)} falha(s): {erros[0]}", alvos
    return True, f"[LOCKDOWN] Concluído: {removidos} alvo(s) temporário(s) removido(s). Logs, backups e bancos foram preservados.", alvos
