import socket
import urllib.request

def executar_recon():
    """
    [PAYLOAD: RECON]
    Executa um escaneamento rápido de conectividade e IP do dispositivo.
    """
    relatorio = []
    
    # 1. IP Local
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip_local = s.getsockname()[0]
        s.close()
        relatorio.append(f"IP LOCAL: {ip_local}")
    except Exception:
        relatorio.append("IP LOCAL: Offline / Não identificado")

    # 2. Teste de Rota Externa
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        relatorio.append("CONECTIVIDADE: ONLINE [8.8.8.8:53 OK]")
    except OSError:
        relatorio.append("CONECTIVIDADE: OFFLINE")

    # 3. Telemetria Externa
    try:
        req = urllib.request.Request("https://wttr.in/?format=3", headers={'User-Agent': 'AionTerminal'})
        with urllib.request.urlopen(req, timeout=3) as resp:
            clima = resp.read().decode('utf-8').strip()
            relatorio.append(f"TELEMETRIA: {clima}")
    except Exception:
        relatorio.append("TELEMETRIA: Indisponível")

    return "[PAYLOAD EXECUTED] RECON COMPLETO:\n > " + "\n > ".join(relatorio)
