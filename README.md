# AION Terminal

Aplicativo de organização e análise de objetivos, desenvolvido em Python com Kivy e armazenamento local em SQLite. O AION combina uma interface de terminal/dashboard, acompanhamento de objetivos, histórico operacional, registros individuais, debriefing e rotinas locais de backup e limpeza controlada.

> **Estado do projeto:** versão candidata à primeira publicação pública. O autor confirmou testes funcionais no Android com Pydroid 3. A interface para telas maiores está preparada no código, mas ainda não foi validada em notebook ou desktop.

## Funcionalidades

- **Painel de objetivos:** cadastro, prioridade e acompanhamento de objetivos.
- **HIST:** histórico operacional e relatórios de sessão.
- **VISION:** painel de visão e progresso.
- **Registros individuais:** relatos associados a cada objetivo.
- **Debriefing:** consolidação da análise da sessão, com revisão antes do registro.
- **PAYLD:** acesso às rotinas auxiliares.
- **Tactical Shell:** comandos `help`, `recon`, `backup`, `lockdown`, `status` e `clear`.
- **BACKUP:** snapshot consistente do banco SQLite com verificação de integridade. A cópia não é criptografada.
- **LOCKDOWN:** prévia e limpeza confirmada de arquivos `.pyc` e pastas `__pycache__`.
- **Telemetria:** consulta opcional de localidade aproximada e clima via `wttr.in`; o aplicativo continua utilizável sem internet.
- **Sequência Invicta:** conta dias de calendário consecutivos com pelo menos uma auditoria diária de eficiência igual ou superior a 75%. Várias auditorias no mesmo dia contam como um dia.

## Tecnologias

- Python 3.10 ou superior (alvo documentado; outras versões podem funcionar conforme o ambiente)
- Kivy 2.3.0 ou superior
- SQLite (biblioteca padrão do Python)

## Estrutura

```text
AION-GitHub/
├── main.py
├── core/                 # banco, lógica, rede, segurança e auditoria
├── payloads/             # backup, lockdown e reconhecimento de conectividade
├── tests/                # testes automatizados isolados
├── docs/
│   └── release-notes/    # histórico das atualizações
├── requirements.txt
├── .gitignore
└── README.md
```

## Execução

### Desktop

1. Instale Python 3.10 ou superior.
2. Clone ou baixe o repositório.
3. Crie e ative um ambiente virtual.
4. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

5. Execute a partir da pasta raiz:

   ```bash
   python main.py
   ```

### Android / Pydroid 3

O desenvolvimento e os testes funcionais desta versão foram realizados em Android usando Pydroid 3. A disponibilidade do Kivy depende da configuração do ambiente. Abra a pasta do projeto e execute `main.py` pelo ambiente configurado.

## Testes automatizados

Na pasta raiz, execute:

```bash
python -m unittest discover -s tests -v
```

Os testes usam um banco temporário e não alteram o banco pessoal do AION.

## Dados e privacidade

- O banco `aion.db` é criado localmente na raiz do projeto quando a aplicação inicializa.
- Bancos reais, históricos pessoais, backups e arquivos locais do autor não devem ser enviados ao repositório público.
- O `.gitignore` exclui bancos SQLite, backups, logs, ambientes virtuais e arquivos temporários.
- A telemetria consulta `wttr.in` quando há conexão. O serviço infere a localidade aproximada pela conexão/IP; essa informação pode ser imprecisa. Evite publicar capturas que revelem sua localidade ou dados pessoais.
- O comando `recon` pode exibir o IP local da rede. Não publique capturas desse resultado sem revisar os dados.

## Limitações conhecidas

- A interface foi testada pelo autor em Android; a apresentação em telas grandes ainda precisa de validação prática.
- O backup é validado pelo SQLite, mas não é criptografado.
- `CORE: ACTIVE` e `Access Control: READY` indicam inicialização do núcleo e disponibilidade do gerenciador de permissões; não representam um firewall nem garantem proteção do dispositivo.
- `core/ui_hybrid.py` é um módulo alternativo/legado e não é o ponto de entrada usado por `main.py`.

## Licença

O projeto está publicado para visualização e avaliação, com todos os direitos reservados. Consulte [`LICENSE.txt`](LICENSE.txt). A publicação pública não concede permissão geral para reutilizar, modificar ou redistribuir o código.

## Histórico de atualizações

Consulte [`docs/release-notes/`](docs/release-notes/) para o histórico das mudanças desta versão.
