
class GerenciadorSeguranca:
    """
    AION 4.0 - CORE SECURITY
    Gerencia os níveis de permissão das operações.
    """

    NIVEIS = {
        "consulta": 1,
        "execucao": 2,
        "critica": 3
    }

    def avaliar_permissao(self, nivel, confirmacao=False):

        if nivel not in self.NIVEIS:
            return False, "NIVEL DESCONHECIDO: ACESSO NEGADO."

        if nivel == "consulta":
            return True, "CONSULTA AUTORIZADA."

        if nivel == "execucao":
            return True, "EXECUCAO AUTORIZADA."

        if nivel == "critica":
            if confirmacao is True:
                return True, "OPERACAO CRITICA CONFIRMADA."

            return False, "CONFIRMACAO NECESSARIA."

        return False, "ACESSO NEGADO."


# Teste independente do sistema
if __name__ == "__main__":

    seguranca = GerenciadorSeguranca()

    testes = [
        ("consulta", False),
        ("execucao", False),
        ("critica", False),
        ("critica", True),
        ("desconhecido", False)
    ]

    print("=== AION 4.0 | CORE SECURITY ===")

    for nivel, confirmacao in testes:
        autorizado, mensagem = seguranca.avaliar_permissao(
            nivel, confirmacao
        )

        status = "AUTORIZADO" if autorizado else "BLOQUEADO"

        print(f"{nivel.upper()}: {status}")
        print(f"  {mensagem}")
