from datetime import date
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window

from core.database import init_db, listar_contratos, salvar_relatorio
from core.engine import MotorAion

# Fundo ultra-escuro (Atmosfera Terminal)
Window.clearcolor = (0.02, 0.03, 0.05, 1)


class AionHybridTerminal(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 10
        self.spacing = 8

        self.status_contratos = {}
        init_db()
        self.contratos = listar_contratos()

        # --- 1. CONSOLE DE LOGS DO TERMINAL (SCROLLABLE) ---
        self.scroll_console = ScrollView(size_hint=(1, 0.45))
        self.console_output = Label(
            text="[color=00ffff][AION LOG][/color] Terminal Híbrido Inicializado.\n"
                 "[color=00ffff][AION LOG][/color] Conectado ao banco aion.db local.\n"
                 "[color=00ffff][AION LOG][/color] Aguardando definição de status dos alvos...\n",
            markup=True,
            font_size='12sp',
            size_hint_y=None,
            halign='left',
            valign='top',
            color=(0.9, 0.9, 0.9, 1)
        )
        self.console_output.bind(texture_size=self._atualizar_altura_console)
        self.scroll_console.add_widget(self.console_output)
        self.add_widget(self.scroll_console)

        # Divisória Tática
        self.add_widget(Label(
            text="------------------ [ MATRIX DE CONTRATOS ] ------------------",
            size_hint_y=None,
            height=20,
            font_size='11sp',
            color=(0, 0.85, 1, 0.6)
        ))

        # --- 2. PAINEL DE SELEÇÃO DE ALVOS (KIVY TOUCH) ---
        self.scroll_contratos = ScrollView(size_hint=(1, 0.42))
        self.lista_layout = GridLayout(cols=1, spacing=6, size_hint_y=None)
        self.lista_layout.bind(minimum_height=self.lista_layout.setter('height'))

        self.carregar_contratos()
        self.scroll_contratos.add_widget(self.lista_layout)
        self.add_widget(self.scroll_contratos)

        # --- 3. BARRA DE COMANDO / EXECUÇÃO ---
        self.btn_executar = Button(
            text="[ DISPARAR AUDITORIA TÁTICA ]",
            font_size='13sp',
            bold=True,
            size_hint_y=None,
            height=45,
            background_color=(0, 0.6, 0.8, 1)
        )
        self.btn_executar.bind(on_press=self.processar_auditoria)
        self.add_widget(self.btn_executar)

    def _atualizar_altura_console(self, instance, value):
        """Ajusta dinamicamente a altura e rola o console para o final."""
        self.console_output.height = value[1]
        self.console_output.text_size = (self.console_output.width, None)
        self.scroll_console.scroll_y = 0

    def log_terminal(self, mensagem, tipo="INFO"):
        """Adiciona mensagens formatadas ao console simulado."""
        if tipo == "INFO":
            prefixo = "[color=00ffff][AION LOG][/color]"
        elif tipo == "SUCCESS":
            prefixo = "[color=00ff66][SISTEMA][/color]"
        elif tipo == "WARN":
            prefixo = "[color=ffcc00][ALERTA][/color]"
        elif tipo == "DANGER":
            prefixo = "[color=ff3333][CRÍTICO][/color]"

        novo_texto = f"\n{prefixo} {mensagem}"
        self.console_output.text += novo_texto

    def carregar_contratos(self):
        """Monta os seletores de alvos na interface."""
        for c in self.contratos:
            cid = c["id"]
            titulo = c["titulo"]
            prioridade = "PRIMÁRIO" if c["prioridade"] == 1 else "SECUNDÁRIO"

            self.status_contratos[cid] = {"cumprido": False, "prioridade": c["prioridade"], "titulo": titulo}

            card = BoxLayout(orientation='horizontal', size_hint_y=None, height=40, spacing=5)

            lbl = Label(
                text=f"> [{prioridade}] {titulo}",
                font_size='12sp',
                halign='left',
                size_hint_x=0.65,
                color=(0.8, 0.85, 0.9, 1)
            )
            card.add_widget(lbl)

            btn = ToggleButton(
                text="PENDENTE",
                size_hint_x=0.35,
                font_size='11sp',
                background_color=(0.6, 0.1, 0.1, 1)
            )
            btn.bind(on_press=lambda inst, id_c=cid: self.alternar_status(inst, id_c))
            card.add_widget(btn)

            self.lista_layout.add_widget(card)

    def alternar_status(self, btn, id_contrato):
        """Atualiza o estado e imprime no console."""
        titulo = self.status_contratos[id_contrato]["titulo"]
        if btn.state == 'down':
            btn.text = "EXECUTADO"
            btn.background_color = (0, 0.7, 0.3, 1)
            self.status_contratos[id_contrato]["cumprido"] = True
            self.log_terminal(f"Alvo confirmado: '{titulo}'", "SUCCESS")
        else:
            btn.text = "PENDENTE"
            btn.background_color = (0.6, 0.1, 0.1, 1)
            self.status_contratos[id_contrato]["cumprido"] = False
            self.log_terminal(f"Alvo revertido para pendente: '{titulo}'", "WARN")

    def processar_auditoria(self, instance):
        """Executa a lógica no MotorAion e exibe o veredito no console."""
        total_alvos = len(self.status_contratos)
        cumpridos_total = 0
        cumpridos_primarios = True
        alvos_falhos = []

        for cid, info in self.status_contratos.items():
            if info["cumprido"]:
                cumpridos_total += 1
            else:
                alvos_falhos.append(info["titulo"])
                if info["prioridade"] == 1:
                    cumpridos_primarios = False

        eficiencia, classificacao = MotorAion.calcular_veredito(
            total_alvos, cumpridos_primarios, cumpridos_total
        )

        salvar_relatorio(date.today().isoformat(), total_alvos, cumpridos_total, eficiencia, classificacao)

        self.log_terminal("==========================================", "INFO")
        self.log_terminal(f"VEREDITO: {classificacao} ({eficiencia:.1f}%)", 
                          "SUCCESS" if eficiencia >= 75 else "DANGER")

        if "COMPROMETIDA" in classificacao:
            plano = MotorAion.gerar_plano_mitigacao(alvos_falhos)
            self.log_terminal(f"PLANO A (Conservador): {plano['A_Conservadora']}", "WARN")
            self.log_terminal(f"PLANO B (Equilibrado): {plano['B_Equilibrada']}", "WARN")
        self.log_terminal("==========================================", "INFO")