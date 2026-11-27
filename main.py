from datetime import date
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.metrics import dp, Metrics

# Núcleo
from core.database import (
    init_db, listar_contratos, salvar_relatorio, 
    obter_historico, calcular_streak, calcular_progresso_streak, adicionar_contrato,
    salvar_registro_atividade, obter_registros_atividade
)
from core.engine import MotorAion
from core.network import verificar_conexao, consultar_clima_local

# Payloads Táticos
from payloads.backup import executar_backup_db
from payloads.recon import executar_recon
from payloads.lockdown import executar_lockdown
from core.security import GerenciadorSeguranca
from core.audit import registrar_evento

# Fundo Preto Absoluto (Estética Cyber Terminal)
Window.clearcolor = (0.0, 0.0, 0.0, 1)
# Mantém o campo focado visível quando o teclado virtual Android aparece.
Window.softinput_mode = 'below_target'


class AionTerminalKivy(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 6
        self.spacing = 4

        self.status_contratos = {}
        self.registros_sessao = []
        self.missao_comprometida = False
        self.gerenciador_seguranca = GerenciadorSeguranca()

        init_db()
        streak_atual = calcular_streak()

        # --- HUD SUPERIOR: STATUS DE REDE E ATALHOS ---
        self.barra_superior = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(42), spacing=dp(2))
        
        self.lbl_hud = Label(
            text=f"[color=00ff66]SYS:ONLINE[/color] | [color=ffcc00]STR:{streak_atual}D[/color]",
            markup=True,
            font_size='9sp',
            bold=True,
            size_hint_x=0.28
        )

        self.btn_historico = Button(text="[HIST]", font_size='9sp', bold=True, size_hint_x=0.15, background_normal='', background_color=(0, 0.2, 0.4, 1), color=(0, 1, 1, 1))
        self.btn_historico.bind(on_press=self.abrir_popup_historico)

        self.btn_vision = Button(text="[VISION]", font_size='9sp', bold=True, size_hint_x=0.18, background_normal='', background_color=(0.1, 0.1, 0.3, 1), color=(0, 1, 1, 1))
        self.btn_vision.bind(on_press=self.abrir_popup_vision)

        self.btn_novo_alvo = Button(text="[+OBJETIVO]", font_size='9sp', bold=True, size_hint_x=0.18, background_normal='', background_color=(0, 0.3, 0.1, 1), color=(0, 1, 0.5, 1))
        self.btn_novo_alvo.bind(on_press=self.abrir_popup_novo_alvo)

        self.btn_payloads = Button(text="[PAYLD]", font_size='9sp', bold=True, size_hint_x=0.21, background_normal='', background_color=(0.4, 0.0, 0.2, 1), color=(1, 0, 0.5, 1))
        self.btn_payloads.bind(on_press=self.abrir_popup_payloads)

        self.barra_superior.add_widget(self.lbl_hud)
        self.barra_superior.add_widget(self.btn_historico)
        self.barra_superior.add_widget(self.btn_vision)
        self.barra_superior.add_widget(self.btn_novo_alvo)
        self.barra_superior.add_widget(self.btn_payloads)
        self.add_widget(self.barra_superior)

        # Área principal: duas colunas em telas largas e fluxo vertical em celulares.
        self.layout_conteudo = BoxLayout(orientation='vertical', spacing=dp(6), size_hint_y=1)
        self.coluna_operacional = BoxLayout(orientation='vertical', spacing=dp(4))
        self.coluna_analise = BoxLayout(orientation='vertical', spacing=dp(4))
        self.layout_conteudo.add_widget(self.coluna_operacional)
        self.layout_conteudo.add_widget(self.coluna_analise)
        self.add_widget(self.layout_conteudo)

        # Telemetria: localização aproximada/clima quando online; modo local quando offline.
        online = verificar_conexao()
        info_clima = consultar_clima_local() if online else "LOCAL [OFFLINE] | Clima indisponível"
        progresso_streak, dias_streak, meta_streak = calcular_progresso_streak(meta_dias=5)
        blocos_preenchidos = min(10, round(progresso_streak / 10))
        barra_streak = "#" * blocos_preenchidos + "-" * (10 - blocos_preenchidos)

        # --- BUFFER DO CONSOLE (ESTILO MATRIX / DEDSEC) ---
        banner_hud = (
            "[color=ff0055]╔════════════════════════════════════════╗[/color]\n"
            "[color=ff0055]║[/color] [color=00ffff]AION TACTICAL SHELL v3.0 - ROOT ACCESS[/color] [color=ff0055]║[/color]\n"
            "[color=ff0055]╚════════════════════════════════════════╝[/color]"
        )

        self.scroll_console = ScrollView(size_hint=(1, 0.32))
        self.console_output = Label(
            text=f"{banner_hud}\n"
                 f"[color=00ff66][*][/color] CORE: ACTIVE | Access Control: [color=00ff66]READY[/color]\n"
                 f"[color=00ffff][*][/color] Telemetria: {info_clima}\n"
                 f"[color=ffcc00][*][/color] Sequência Invicta: {dias_streak} Dias [{barra_streak}] {progresso_streak}% da meta de {meta_streak} dias\n"
                 f"[color=ff0055]>[/color] Digite 'help' na linha de comandos abaixo para ver os scripts.",
            markup=True,
            font_size='9.5sp',
            size_hint_y=None,
            halign='left',
            valign='top',
            color=(0.9, 0.9, 0.9, 1)
        )
        self.console_output.bind(texture_size=self._ajustar_scroll_console)
        self.scroll_console.add_widget(self.console_output)
        self.coluna_operacional.add_widget(self.scroll_console)

        # Divisória Tática
        self.coluna_operacional.add_widget(Label(
            text="[color=00ffff]───[ PAINEL DE OBJETIVOS ]───[/color]",
            markup=True,
            size_hint_y=None,
            height=18,
            font_size='9.5sp'
        ))

        # --- LISTA DE OBJETIVOS ---
        self.scroll_contratos = ScrollView(size_hint=(1, 0.25))
        self.lista_layout = GridLayout(cols=1, spacing=3, size_hint_y=None)
        self.lista_layout.bind(minimum_height=self.lista_layout.setter('height'))

        self._carregar_contratos_ui()
        self.scroll_contratos.add_widget(self.lista_layout)
        self.coluna_operacional.add_widget(self.scroll_contratos)

        # --- DEBRIEFING ESTRATÉGICO DA SESSÃO ---
        self.lbl_debrief = Label(
            text="[color=00ffff]───[ DEBRIEFING ESTRATÉGICO DA SESSÃO ]───[/color]",
            markup=True, size_hint_y=None, height=24, font_size='10sp'
        )
        self.coluna_analise.add_widget(self.lbl_debrief)

        self.btn_abrir_debrief = Button(
            text="[ ESTRUTURAR ANÁLISE DA SESSÃO ]", size_hint_y=None, height=36,
            font_size='10sp', background_normal='',
            background_color=(0.08, 0.22, 0.36, 1), color=(0, 1, 1, 1)
        )
        self.btn_abrir_debrief.bind(on_press=self.abrir_debriefing_sessao)
        self.coluna_analise.add_widget(self.btn_abrir_debrief)

        self.txt_debrief = TextInput(
            hint_text="> A análise consolidada da sessão aparecerá aqui. Você também pode editá-la antes da auditoria.",
            multiline=True,
            size_hint_y=None,
            height=100,
            font_size='10.5sp',
            background_normal='',
            background_color=(0.01, 0.01, 0.02, 1),
            foreground_color=(0, 1, 1, 1),
            hint_text_color=(0.4, 0.4, 0.5, 1)
        )
        self.coluna_analise.add_widget(self.txt_debrief)

        # --- PAINEL DE MITIGAÇÃO (Oculto por padrão) ---
        self.layout_mitigacao = BoxLayout(orientation='horizontal', size_hint_y=None, height=32, spacing=4)
        self.btn_opt_a = Button(text="PLANO A", font_size='9sp', background_normal='', background_color=(0.4, 0.2, 0, 1), color=(1, 0.8, 0, 1))
        self.btn_opt_b = Button(text="PLANO B", font_size='9sp', background_normal='', background_color=(0.4, 0.2, 0, 1), color=(1, 0.8, 0, 1))
        self.btn_opt_c = Button(text="PLANO C", font_size='9sp', background_normal='', background_color=(0.5, 0.1, 0.1, 1), color=(1, 0.2, 0.2, 1))

        self.btn_opt_a.bind(on_press=lambda inst: self.aplicar_mitigacao("A"))
        self.btn_opt_b.bind(on_press=lambda inst: self.aplicar_mitigacao("B"))
        self.btn_opt_c.bind(on_press=lambda inst: self.aplicar_mitigacao("C"))

        self.layout_mitigacao.add_widget(self.btn_opt_a)
        self.layout_mitigacao.add_widget(self.btn_opt_b)
        self.layout_mitigacao.add_widget(self.btn_opt_c)

        # --- LINHA DE COMANDO INTERATIVA CLI (NOVO RECURSO DE TECNOLOGIA) ---
        self.layout_cli = BoxLayout(orientation='horizontal', size_hint_y=None, height=36, spacing=4)
        
        self.lbl_prompt = Label(text="[color=ff0055]root@aion:~#[/color]", markup=True, font_size='9.5sp', size_hint_x=0.22)
        
        self.txt_cmd = TextInput(
            hint_text="digite comando (ex: recon, backup...)",
            multiline=False,
            font_size='9.5sp',
            size_hint_x=0.58,
            background_normal='',
            background_color=(0.02, 0.02, 0.03, 1),
            foreground_color=(0, 1, 0.8, 1),
            hint_text_color=(0.3, 0.3, 0.4, 1)
        )
        self.txt_cmd.bind(on_text_validate=self.processar_comando_cli)

        self.btn_enviar_cmd = Button(
            text="[RUN]",
            font_size='9.5sp',
            bold=True,
            size_hint_x=0.20,
            background_normal='',
            background_color=(0, 0.4, 0.6, 1),
            color=(1, 1, 1, 1)
        )
        self.btn_enviar_cmd.bind(on_press=lambda inst: self.processar_comando_cli(self.txt_cmd))

        self.layout_cli.add_widget(self.lbl_prompt)
        self.layout_cli.add_widget(self.txt_cmd)
        self.layout_cli.add_widget(self.btn_enviar_cmd)
        self.coluna_analise.add_widget(self.layout_cli)

        # --- BOTÃO PRINCIPAL DE AUDITORIA ---
        self.btn_executar = Button(
            text="[ PROCESSAR AUDITORIA DIÁRIA ]",
            font_size='10.5sp',
            bold=True,
            size_hint_y=None,
            height=36,
            background_normal='',
            background_color=(0, 0.5, 0.7, 1),
            color=(1, 1, 1, 1)
        )
        self.btn_executar.bind(on_press=self.executar_auditoria)
        self.coluna_analise.add_widget(self.btn_executar)
        self._adaptar_layout_responsivo()
        Window.bind(size=self._adaptar_layout_responsivo)

    def _adaptar_layout_responsivo(self, *args):
        """Organiza a interface em coluna no celular e em painéis no desktop."""
        # Usa unidades dp para que a troca de layout considere a largura lógica
        # do dispositivo, não apenas a quantidade bruta de pixels.
        largura_dp = Window.width / max(Metrics.density, 1)
        tela_larga = largura_dp >= 900
        self.layout_conteudo.orientation = 'horizontal' if tela_larga else 'vertical'
        self.coluna_operacional.size_hint_x = 0.56 if tela_larga else 1
        self.coluna_analise.size_hint_x = 0.44 if tela_larga else 1
        self.coluna_operacional.size_hint_y = 1 if tela_larga else 0.54
        self.coluna_analise.size_hint_y = 1 if tela_larga else 0.46
        self.scroll_console.size_hint_y = 0.52 if tela_larga else 0.38
        self.scroll_contratos.size_hint_y = 0.48 if tela_larga else 0.32
        if tela_larga:
            self.barra_superior.height = dp(48)
            self.lbl_hud.font_size = '12sp'
            self.btn_historico.font_size = '11sp'
            self.btn_vision.font_size = '11sp'
            self.btn_novo_alvo.font_size = '11sp'
            self.btn_payloads.font_size = '11sp'
            self.txt_debrief.size_hint_y = 1
            self.txt_debrief.height = dp(150)
            self.txt_debrief.font_size = '13sp'
            self.lbl_debrief.font_size = '12sp'
            self.btn_abrir_debrief.font_size = '11sp'
            self.btn_executar.font_size = '11.5sp'
        else:
            self.barra_superior.height = dp(42)
            self.lbl_hud.font_size = '9sp'
            self.btn_historico.font_size = '9sp'
            self.btn_vision.font_size = '9sp'
            self.btn_novo_alvo.font_size = '9sp'
            self.btn_payloads.font_size = '9sp'
            self.txt_debrief.size_hint_y = None
            self.txt_debrief.height = dp(100)
            self.txt_debrief.font_size = '10.5sp'
            self.lbl_debrief.font_size = '10sp'
            self.btn_abrir_debrief.font_size = '10sp'
            self.btn_executar.font_size = '10.5sp'

    def _ajustar_scroll_console(self, instance, value):
        self.console_output.height = value[1]
        self.console_output.text_size = (self.console_output.width, None)
        self.scroll_console.scroll_y = 0

    def log(self, mensagem, tipo="INFO"):
        cores = {"INFO": "00ffff", "SUCCESS": "00ff66", "WARN": "ffcc00", "DANGER": "ff0055"}
        tag = cores.get(tipo, "00ffff")
        self.console_output.text += f"\n[color={tag}][AION][/color] {mensagem}"

    # --- PROCESSADOR DE COMANDOS DA LINHA DE COMANDO CLI ---
    def processar_comando_cli(self, instance):
        comando = self.txt_cmd.text.strip().lower()
        self.txt_cmd.text = ""

        if not comando:
            return

        self.log(f"root@aion:~# {comando}", "INFO")

        if comando == "help":
            self.log("COMANDOS DISPONÍVEIS:", "WARN")
            self.log(" > recon  -> Executa varredura de rede e IP", "INFO")
            self.log(" > backup -> Cria e valida cópia local do banco oficial (sem criptografia)", "INFO")
            self.log(" > lockdown -> Exibe prévia; confirme a limpeza pelo menu PAYLD", "INFO")
            self.log(" > status -> Exibe telemetria e estado atual", "INFO")
            self.log(" > clear  -> Limpa o buffer do console", "INFO")
        elif comando == "recon":
            res = executar_recon()
            self.log(res, "SUCCESS")
        elif comando == "backup":
            ok, msg = executar_backup_db()
            self.log(msg, "SUCCESS" if ok else "DANGER")
            registrar_evento("BACKUP", "EXECUCAO", "SUCESSO" if ok else "FALHA", msg)
        elif comando == "lockdown":
            ok, msg, alvos = executar_lockdown()
            self.log(msg, "WARN" if alvos else "INFO")
            registrar_evento("LOCKDOWN_PREVIA", "CONSULTA", "AGUARDANDO_CONFIRMACAO", f"{len(alvos)} item(ns) temporário(s) listados")
        elif comando == "status":
            rede = "ONLINE" if verificar_conexao() else "OFFLINE"
            self.log(f"ESTADO DO NÚCLEO: {rede} | Objetivos Ativos: {len(self.status_contratos)}", "SUCCESS")
        elif comando == "clear":
            self.console_output.text = "[color=ff0055]>>> CONSOLE LIMPO PELO OPERADOR <<[/color]"
        else:
            self.log(f"Comando desconhecido: '{comando}'. Digite 'help'.", "DANGER")

    # --- POPUP DE PAYLOADS ---
    def abrir_popup_payloads(self, instance):
        conteudo = BoxLayout(orientation='vertical', padding=10, spacing=8)
        lbl_info = Label(text="[color=ff0055]>> [ PAYLOAD DISPATCHER ][/color]\nEscolha o módulo tático:", markup=True, font_size='10sp', size_hint_y=None, height=35)
        conteudo.add_widget(lbl_info)

        btn_run_recon = Button(text="[01] RECON (Rede & IP)", font_size='10sp', background_normal='', background_color=(0, 0.4, 0.6, 1), color=(0, 1, 1, 1), size_hint_y=None, height=36)
        btn_run_backup = Button(text="[02] BACKUP (Salvar aion.db)", font_size='10sp', background_normal='', background_color=(0, 0.5, 0.2, 1), color=(0, 1, 0.5, 1), size_hint_y=None, height=36)
        btn_run_lockdown = Button(text="[03] LOCKDOWN (Expurgar)", font_size='10sp', background_normal='', background_color=(0.6, 0.1, 0.2, 1), color=(1, 0.3, 0.3, 1), size_hint_y=None, height=36)

        popup = Popup(title="AION :: PAYLOAD MENU", content=conteudo, size_hint=(0.85, 0.5), auto_dismiss=True)

        def rodar_recon(_inst):
            resultado = executar_recon()  # Executa uma única vez.
            self.log(resultado, "SUCCESS")
            registrar_evento("RECON", "EXECUCAO", "CONCLUIDO", resultado)
            popup.dismiss()

        def rodar_backup(_inst):
            autorizado, motivo = self.gerenciador_seguranca.avaliar_permissao("execucao")
            if not autorizado:
                self.log(motivo, "DANGER")
                return
            ok, msg = executar_backup_db()
            self.log(msg, "SUCCESS" if ok else "DANGER")
            registrar_evento("BACKUP", "EXECUCAO", "SUCESSO" if ok else "FALHA", msg)
            popup.dismiss()

        def pedir_confirmacao_lockdown(_inst):
            ok, previa, alvos = executar_lockdown()
            self.log(previa, "WARN" if alvos else "INFO")
            registrar_evento("LOCKDOWN_PREVIA", "CONSULTA", "AGUARDANDO_CONFIRMACAO", f"{len(alvos)} item(ns) temporário(s) listados")
            if not alvos:
                return

            confirm_box = BoxLayout(orientation="vertical", padding=10, spacing=8)
            confirm_box.add_widget(Label(text=f"Serão removidos {len(alvos)} artefato(s) .pyc/cache.\nLogs, bancos e backups serão preservados.\nDeseja continuar?", halign="center"))
            botoes = BoxLayout(size_hint_y=None, height=42, spacing=8)
            confirm_popup = Popup(title="CONFIRMAR LOCKDOWN", content=confirm_box, size_hint=(0.88, 0.38), auto_dismiss=False)
            btn_confirmar = Button(text="CONFIRMAR", background_normal="", background_color=(0.55, 0.08, 0.12, 1))
            btn_cancelar = Button(text="CANCELAR")

            def confirmar(_btn):
                permitido, mensagem = self.gerenciador_seguranca.avaliar_permissao("critica", confirmacao=True)
                if permitido:
                    sucesso, resultado, _ = executar_lockdown(confirmacao=True)
                    self.log(resultado, "SUCCESS" if sucesso else "DANGER")
                    registrar_evento("LOCKDOWN", "CRITICA", "SUCESSO" if sucesso else "FALHA", resultado)
                confirm_popup.dismiss()
                popup.dismiss()

            btn_confirmar.bind(on_press=confirmar)
            btn_cancelar.bind(on_press=confirm_popup.dismiss)
            botoes.add_widget(btn_confirmar)
            botoes.add_widget(btn_cancelar)
            confirm_box.add_widget(botoes)
            confirm_popup.open()

        btn_run_recon.bind(on_press=rodar_recon)
        btn_run_backup.bind(on_press=rodar_backup)
        btn_run_lockdown.bind(on_press=pedir_confirmacao_lockdown)

        conteudo.add_widget(btn_run_recon)
        conteudo.add_widget(btn_run_backup)
        conteudo.add_widget(btn_run_lockdown)

        btn_fechar = Button(text="[ABORTAR]", size_hint_y=None, height=32, background_normal='', background_color=(0.3, 0.3, 0.3, 1), color=(1, 1, 1, 1))
        btn_fechar.bind(on_press=popup.dismiss)
        conteudo.add_widget(btn_fechar)
        popup.open()

    def _carregar_contratos_ui(self):
        self.lista_layout.clear_widgets()
        self.status_contratos.clear()
        
        contratos = listar_contratos()
        for c in contratos:
            cid = c["id"]
            titulo = c["titulo"]
            prioridade = "PRIM" if c["prioridade"] == 1 else "SEC"

            self.status_contratos[cid] = {"cumprido": False, "prioridade": c["prioridade"], "titulo": titulo}

            card = BoxLayout(orientation='horizontal', size_hint_y=None, height=32, spacing=4)
            lbl = Label(text=f"[color=00ffff]>[/color] [{prioridade}] {titulo}", markup=True, font_size='9.5sp', halign='left', size_hint_x=0.62, color=(0.85, 0.85, 0.85, 1))
            card.add_widget(lbl)

            btn = ToggleButton(text="PENDENTE", size_hint_x=0.38, font_size='9sp', background_normal='', background_color=(0.5, 0.1, 0.1, 1), color=(1, 0.3, 0.3, 1))
            btn.bind(on_press=lambda inst, id_c=cid: self._toggle_status(inst, id_c))
            card.add_widget(btn)

            self.lista_layout.add_widget(card)

    def _toggle_status(self, btn, id_contrato):
        titulo = self.status_contratos[id_contrato]["titulo"]
        if btn.state == 'down':
            btn.text = "EXECUTADO"
            btn.background_color = (0, 0.5, 0.2, 1)
            btn.color = (0, 1, 0.5, 1)
            self.status_contratos[id_contrato]["cumprido"] = True
            self.log(f"Objetivo concluído: '{titulo}'", "SUCCESS")
            self.abrir_registro_atividade(id_contrato)
        else:
            btn.text = "PENDENTE"
            btn.background_color = (0.5, 0.1, 0.1, 1)
            btn.color = (1, 0.3, 0.3, 1)
            self.status_contratos[id_contrato]["cumprido"] = False
            self.log(f"Objetivo pendente: '{titulo}'", "WARN")

    def abrir_registro_atividade(self, id_contrato):
        """Abre um campo próprio para registrar a execução do objetivo selecionado."""
        info = self.status_contratos.get(id_contrato)
        if not info:
            self.log("Não foi possível localizar o objetivo para registro.", "DANGER")
            return

        titulo = info["titulo"]
        conteudo = BoxLayout(orientation="vertical", padding=10, spacing=8)
        lbl = Label(
            text=f"[color=00ff66]REGISTRO DE EXECUÇÃO[/color]\n{titulo}",
            markup=True, size_hint_y=None, height=48, font_size="11sp"
        )
        campo = TextInput(
            hint_text="Descreva a execução deste objetivo...",
            multiline=True, size_hint=(1, 1), font_size="12sp",
            background_normal="", background_color=(0.01, 0.01, 0.02, 1),
            foreground_color=(0, 1, 1, 1), hint_text_color=(0.4, 0.4, 0.5, 1)
        )
        conteudo.add_widget(lbl)
        conteudo.add_widget(campo)

        botoes = BoxLayout(orientation="horizontal", size_hint_y=None, height=42, spacing=8)
        btn_salvar = Button(
            text="[ SALVAR REGISTRO ]", background_normal="",
            background_color=(0, 0.45, 0.18, 1), color=(0.8, 1, 0.8, 1)
        )
        btn_cancelar = Button(
            text="[ FECHAR ]", background_normal="",
            background_color=(0.35, 0.08, 0.08, 1)
        )
        botoes.add_widget(btn_salvar)
        botoes.add_widget(btn_cancelar)
        conteudo.add_widget(botoes)

        popup = Popup(
            title="AION :: REGISTRO INDIVIDUAL", content=conteudo,
            size_hint=(0.92, 0.72), auto_dismiss=False
        )

        def salvar(_instance):
            relato = campo.text.strip()
            if not relato:
                self.log("Registro não salvo: descreva a execução do objetivo antes de salvar.", "WARN")
                campo.focus = True
                return
            try:
                registro_id = salvar_registro_atividade(id_contrato, titulo, relato)
                self.registros_sessao.append({"id": registro_id, "titulo": titulo, "relato": relato})
                self.log(f"Registro #{registro_id} salvo para: '{titulo}'", "SUCCESS")
                popup.dismiss()
            except Exception as erro:
                self.log(f"Falha ao salvar registro: {erro}", "DANGER")

        btn_salvar.bind(on_press=salvar)
        btn_cancelar.bind(on_press=lambda *_: popup.dismiss())
        popup.bind(on_open=lambda *_: Clock.schedule_once(lambda _dt: setattr(campo, "focus", True), 0.25))
        popup.bind(on_dismiss=lambda *_: setattr(campo, "focus", False))
        popup.open()

    def abrir_debriefing_sessao(self, instance):
        """Coleta a análise geral, aprendizados, obstáculos e próxima prioridade."""
        conteudo = BoxLayout(orientation="vertical", padding=10, spacing=7)
        resumo_registros = Label(
            text=f"[color=00ff66]REGISTROS INDIVIDUAIS NESTA SESSÃO: {len(self.registros_sessao)}[/color]",
            markup=True, size_hint_y=None, height=26, font_size="10sp"
        )
        conteudo.add_widget(resumo_registros)
        scroll = ScrollView(do_scroll_x=False)
        campos = BoxLayout(orientation="vertical", spacing=7, size_hint_y=None)
        campos.bind(minimum_height=campos.setter("height"))

        definicoes = [
            ("resultado", "1. RESULTADO GERAL — O que você conseguiu realizar?"),
            ("aprendizados", "2. APRENDIZADOS — O que aprendeu ou desenvolveu?"),
            ("obstaculos", "3. OBSTÁCULOS — O que dificultou a execução?"),
            ("proxima", "4. PRÓXIMA PRIORIDADE — O que deve melhorar ou fazer depois?"),
        ]
        entradas = {}
        for chave, titulo in definicoes:
            campos.add_widget(Label(text=titulo, size_hint_y=None, height=24, halign="left", font_size="10sp"))
            entrada = TextInput(
                hint_text="Escreva sua análise...", multiline=True,
                size_hint_y=None, height=82, font_size="11sp",
                background_normal="", background_color=(0.01, 0.01, 0.02, 1),
                foreground_color=(0, 1, 1, 1), hint_text_color=(0.4, 0.4, 0.5, 1)
            )
            entradas[chave] = entrada
            campos.add_widget(entrada)
        scroll.add_widget(campos)
        conteudo.add_widget(scroll)

        botoes = BoxLayout(size_hint_y=None, height=42, spacing=8)
        btn_consolidar = Button(text="[ CONSOLIDAR ]", background_normal="", background_color=(0, 0.45, 0.18, 1))
        btn_cancelar = Button(text="[ CANCELAR ]", background_normal="", background_color=(0.35, 0.08, 0.08, 1))
        botoes.add_widget(btn_consolidar)
        botoes.add_widget(btn_cancelar)
        conteudo.add_widget(botoes)
        popup = Popup(title="AION :: DEBRIEFING DA SESSÃO", content=conteudo, size_hint=(0.94, 0.9), auto_dismiss=False)

        def consolidar(_btn):
            valores = {chave: campo.text.strip() for chave, campo in entradas.items()}
            if not any(valores.values()):
                self.log("DEBRIEFING vazio: preencha pelo menos um campo de análise.", "WARN")
                return
            partes = [
                "=== DEBRIEFING ESTRATÉGICO DA SESSÃO ===",
                f"RESULTADO GERAL: {valores['resultado'] or 'Não informado'}",
                f"APRENDIZADOS: {valores['aprendizados'] or 'Não informado'}",
                f"OBSTÁCULOS: {valores['obstaculos'] or 'Não informado'}",
                f"PRÓXIMA PRIORIDADE / MELHORIA: {valores['proxima'] or 'Não informado'}",
            ]
            if self.registros_sessao:
                partes.append("REGISTROS INDIVIDUAIS DESTA SESSÃO:")
                for registro in self.registros_sessao:
                    partes.append(f"- {registro['titulo']}: {registro['relato']}")
            self.txt_debrief.text = "\n\n".join(partes)
            self.log("Análise estratégica consolidada. Revise o relatório e processe a auditoria.", "SUCCESS")
            popup.dismiss()

        btn_consolidar.bind(on_press=consolidar)
        btn_cancelar.bind(on_press=popup.dismiss)
        popup.open()

    def executar_auditoria(self, instance):
        relatorio_texto = self.txt_debrief.text.strip()
        if not relatorio_texto:
            self.log("AUDITORIA RECUSADA: consolide a análise estratégica da sessão antes de processar.", "DANGER")
            return

        total_alvos = len(self.status_contratos)
        cumpridos_total = sum(1 for info in self.status_contratos.values() if info["cumprido"])
        cumpridos_primarios = all(info["cumprido"] for info in self.status_contratos.values() if info["prioridade"] == 1)
        alvos_falhos = [info["titulo"] for info in self.status_contratos.values() if not info["cumprido"]]

        eficiencia, classificacao = MotorAion.calcular_veredito(total_alvos, cumpridos_primarios, cumpridos_total)
        salvar_relatorio(date.today().isoformat(), total_alvos, cumpridos_total, eficiencia, classificacao, relatorio_texto)

        novo_streak = calcular_streak()
        self.lbl_hud.text = f"[color=00ff66]SYS:ONLINE[/color] | [color=ffcc00]STR:{novo_streak}D[/color]"

        self.log(f"VEREDITO: {classificacao} ({eficiencia:.1f}%)", "SUCCESS" if eficiencia >= 75 else "DANGER")
        self.log(f"STREAK: {novo_streak} Dias", "SUCCESS")

        if "COMPROMETIDA" in classificacao:
            self.missao_comprometida = True
            plano = MotorAion.gerar_plano_mitigacao(alvos_falhos)
            self.log(f"MITIGAÇÃO -> A: {plano['A_Conservadora']} | B: {plano['B_Equilibrada']}", "WARN")
            if self.layout_mitigacao.parent is None:
                self.coluna_analise.add_widget(self.layout_mitigacao)
        else:
            self.missao_comprometida = False
            if self.layout_mitigacao.parent:
                self.coluna_analise.remove_widget(self.layout_mitigacao)

    def aplicar_mitigacao(self, plano_escolhido):
        self.log(f"MITIGAÇÃO ADOTADA: Plano {plano_escolhido}", "SUCCESS")
        if self.layout_mitigacao.parent:
            self.coluna_analise.remove_widget(self.layout_mitigacao)
        self.txt_debrief.text = ""

    def abrir_popup_novo_alvo(self, instance):
        conteudo = BoxLayout(orientation='vertical', padding=10, spacing=8)
        txt_titulo = TextInput(hint_text="Título do novo objetivo...", multiline=False, font_size='10sp', background_normal='', background_color=(0.02, 0.02, 0.04, 1), foreground_color=(0, 1, 1, 1), size_hint_y=None, height=38)
        conteudo.add_widget(txt_titulo)

        layout_prio = BoxLayout(orientation='horizontal', size_hint_y=None, height=32, spacing=5)
        btn_prio1 = ToggleButton(text="PRIMÁRIO", group='prio', state='down', font_size='9sp', background_normal='', background_color=(0, 0.4, 0.2, 1))
        btn_prio2 = ToggleButton(text="SECUNDÁRIO", group='prio', font_size='9sp', background_normal='', background_color=(0.3, 0.3, 0.3, 1))
        layout_prio.add_widget(btn_prio1)
        layout_prio.add_widget(btn_prio2)
        conteudo.add_widget(layout_prio)

        btn_salvar = Button(text="[ CADASTRAR ]", size_hint_y=None, height=35, background_normal='', background_color=(0, 0.5, 0.3, 1), color=(1, 1, 1, 1))
        conteudo.add_widget(btn_salvar)

        popup = Popup(title="AION :: NOVO OBJETIVO", content=conteudo, size_hint=(0.85, 0.42), auto_dismiss=True)
        btn_salvar.bind(on_press=lambda inst: [adicionar_contrato(txt_titulo.text.strip(), 1 if btn_prio1.state=='down' else 2) if txt_titulo.text.strip() else None, self._carregar_contratos_ui(), popup.dismiss()])
        popup.open()

    # --- MODAL: HISTÓRICO ---
    def abrir_popup_historico(self, instance):
        conteudo = BoxLayout(orientation='vertical', padding=10, spacing=8)
        scroll = ScrollView()
        
        lbl_hist = Label(
            text="", 
            markup=True, 
            font_size='10sp', 
            size_hint_y=None, 
            halign='left', 
            valign='top',  # <-- Corrigido de valgin para valign
            color=(0.9, 0.9, 0.9, 1)
        )
        lbl_hist.bind(texture_size=lambda inst, val: setattr(lbl_hist, 'height', val[1]))
        lbl_hist.bind(width=lambda inst, val: setattr(lbl_hist, 'text_size', (val, None)))

        registros = obter_historico(15)
        texto = "[color=ff0055]=== [ HISTÓRICO DE AUDITORIAS ] ===[/color]\n\n"
        
        if not registros:
            texto += "Nenhum histórico registrado até o momento."
        else:
            for r in registros:
                data_reg, total, cumpridos, ef, veredito, debrief = r
                if veredito == "SILENT ASSASSIN (S.A.)":
                    veredito = "EXECUÇÃO LIMPA"
                cor = "00ff66" if ef >= 75 else "ff0055"
                texto += f"[color=00ffff][{data_reg}][/color] Status: [color={cor}]{veredito}[/color] ({ef:.1f}%)\nAnálise da sessão: {debrief or 'N/A'}\n----------------------------------------\n"
        
        lbl_hist.text = texto
        scroll.add_widget(lbl_hist)
        conteudo.add_widget(scroll)

        btn_fechar = Button(text="[ FECHAR ]", size_hint_y=None, height=32, background_normal='', background_color=(0.6, 0.1, 0.2, 1), color=(1, 1, 1, 1))
        conteudo.add_widget(btn_fechar)

        popup = Popup(title="AION :: HISTÓRICO", content=conteudo, size_hint=(0.9, 0.8), auto_dismiss=True)
        btn_fechar.bind(on_press=popup.dismiss)
        popup.open()

    # --- MODAL: VISION ---
    def abrir_popup_vision(self, instance):
        conteudo = BoxLayout(orientation='vertical', padding=10, spacing=8)
        scroll = ScrollView()
        
        lbl_v = Label(
            text="[color=00ffff]=== [ HORIZONTE ESTRATÉGICO ] ===[/color]\n\n"
                 "[color=00ff66][PREPARAÇÃO FÍSICA / ROTINA][/color]\n> Condicionamento, disciplina e acompanhamento de metas pessoais.\n\n"
                 "[color=00ff66][ADS / SOFTWARE][/color]\n> Arquitetura limpa e módulos autônomos em Python.\n\n"
                 "[color=ffcc00][DIRECTIVE][/color]\n> Manter consistência > 75%.",
            markup=True, 
            font_size='10sp', 
            size_hint_y=None, 
            halign='left', 
            valign='top', 
            color=(0.9, 0.9, 0.9, 1)
        )
        lbl_v.bind(texture_size=lambda inst, val: setattr(lbl_v, 'height', val[1]))
        lbl_v.bind(width=lambda inst, val: setattr(lbl_v, 'text_size', (val, None)))
        
        scroll.add_widget(lbl_v)
        conteudo.add_widget(scroll)

        btn_fechar = Button(text="[ FECHAR ]", size_hint_y=None, height=32, background_normal='', background_color=(0.6, 0.1, 0.2, 1), color=(1, 1, 1, 1))
        conteudo.add_widget(btn_fechar)

        # Criar o popup antes de vincular o botão de fechar
        popup = Popup(title="AION :: VISION", content=conteudo, size_hint=(0.9, 0.75), auto_dismiss=True)
        btn_fechar.bind(on_press=popup.dismiss)
        popup.open()


class AionApp(App):
    def build(self):
        self.title = "AION Terminal"
        return AionTerminalKivy()


if __name__ == "__main__":
    AionApp().run()