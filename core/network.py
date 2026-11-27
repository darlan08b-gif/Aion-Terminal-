import socket
import urllib.request


def verificar_conexao():
    """Testa conectividade externa; não confunde rede local com internet."""
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=2)
        return True
    except OSError:
        return False


def consultar_clima_local():
    """Consulta localidade aproximada e condição climática via wttr.in.

    A localidade é inferida pelo serviço a partir da conexão/IP e pode não
    corresponder ao endereço exato. Sem rede ou em caso de falha, informa
    indisponibilidade sem impedir o funcionamento local do AION.
    """
    if not verificar_conexao():
        return "LOCAL [OFFLINE] | Clima indisponível"

    try:
        url = "https://wttr.in/?format=%l:+%c+%t"
        req = urllib.request.Request(
            url, headers={"User-Agent": "AION-Terminal/1.0"}
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            resultado = response.read().decode("utf-8", errors="replace").strip()
        if not resultado:
            return "Localização/clima indisponível"
        return resultado[:100]
    except Exception:
        return "ONLINE | Telemetria climática indisponível"
