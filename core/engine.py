class MotorAion:
    @staticmethod
    def calcular_veredito(total_alvos, cumpridos_primarios, total_cumpridos):
        """Calcula o status tático e classificação do dia."""
        if total_alvos == 0:
            return 0.0, "SEM ALVOS REGISTRADOS"
        
        eficiencia = (total_cumpridos / total_alvos) * 100

        if eficiencia == 100.0:
            classificacao = "EXECUÇÃO LIMPA"
        elif eficiencia >= 75.0 and cumpridos_primarios:
            classificacao = "EXECUÇÃO LIMPA"
        else:
            classificacao = "MISSÃO COMPROMETIDA"

        return eficiencia, classificacao

    @staticmethod
    def gerar_plano_mitigacao(alvos_falhos):
        """IA Analítica: Estruturação trilateral em cenários de falha."""
        return {
            "A_Conservadora": f"Reduzir escopo: focar estritamente nos alvos primários. ({len(alvos_falhos)} meta(s) secundária(s) suspensa(s)).",
            "B_Equilibrada": "Reorganizar cronograma: redistribuir tarefas pendentes em blocos planejados de 2h a 4h.",
            "C_Audaciosa": "Manter escopo integral e incluir sessão obrigatória de calibração no Módulo (+) FOCO."
        }