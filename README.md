# Agente Organizador de Tarefas com Google ADK e Trello

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/GOMESAI/agente-organizador-tarefas-trello-dio)

Projeto desenvolvido em Python para o Desafio de Projeto da DIO **Criando um Agente para Automatizar um Fluxo de Trabalho**, usando como base de estudo o [repositório de referência (`agent04`)](https://github.com/digitalinnovationone/agent-carbon-footprint/tree/main/agents/agent04).

O agente conversa em português usando **Google ADK** e **Gemini** (`gemini-3.5-flash-lite`) e executa ações reais em um quadro do **Trello** chamado `DIO` (com as listas `A fazer`, `Em andamento` e `Concluído`).

---

## O que o agente faz e quais ferramentas ele tem

Todas as ferramentas ficam em `agenttaskmanager/agent.py`:

- **`obter_data_atual()`**: retorna a data e a hora atuais (`dd/mm/aaaa HH:MM:SS`) para o agente iniciar a conversa já sabendo a data de hoje.
- **`conectar_quadro_dio()`** *(função auxiliar)*: centraliza a conexão via `TrelloClient` lendo as variáveis de ambiente e busca o quadro chamado `DIO`.
- **`_normalizar_texto(texto)`** *(função auxiliar)*: remove acentos (`unicodedata`), converte para minúsculas e limpa espaços extras.
- **`adicionar_tarefa(nome, descricao, data_entrega)`**: cria um card na lista `A fazer` (ou `to do`/`todo`) com `data_entrega` no formato `AAAA-MM-DD`.
- **`listar_tarefas(status="todas")`**: lista as tarefas do quadro `DIO`, todas ou filtradas por status (`a fazer`, `em andamento`, `concluido`/`concluído`), omitindo o separador ` - ` quando o card não tem descrição.
- **`mudar_status_tarefa(nome_tarefa, novo_status)`**: move um card entre `A fazer`, `Em andamento` e `Concluído` e avisa se ele já estiver na lista de destino.

O `root_agent` usa `model='gemini-3.5-flash-lite'` e uma `instruction` em português com tom simpático, formal sem exageros e alinhada exatamente às quatro ferramentas expostas em `tools`.

---

## Melhorias aplicadas em relação ao código base

1. **Conexão unificada com o Trello** via `conectar_quadro_dio()`, evitando repetir `TrelloClient` em cada ferramenta.
2. **Normalização completa de texto** (`_normalizar_texto` com `unicodedata`), aceitando acentos, maiúsculas e espaços extras em status e nomes de tarefas.
3. **Alinhamento da `instruction` às ferramentas reais** do código (sem prometer funções inexistentes).
4. **Formatação limpa na listagem** para cards sem descrição (`desc = card.desc or ""` + `.rstrip(" -")`).
5. **Prevenção de chamada redundante** em `mudar_status_tarefa` quando a tarefa já está na lista de destino.
6. **Busca enxuta da lista de destino** usando `next(..., None)` e organização geral (imports no topo, sem código duplicado ou morto).

### Próximos passos / melhorias futuras
- Tratar fuso horário na `data_entrega` em `adicionar_tarefa` (evitar o bug visual de 1 dia a menos no Trello, observado nos prints: cards de `26/12/2026` exibidos como `25 de dez.`).
- Adicionar `try/except` nas chamadas à API do Trello.
- Buscar o quadro pelo **ID** (em variável de ambiente) em vez de apenas pelo nome.
- Padronizar `adicionar_tarefa` para reutilizar `_normalizar_texto`.

---

## Como configurar e rodar

### 1. Pré-requisitos
- Python **3.10+**
- Conta gratuita no **Trello** e no **Google AI Studio**

### 2. Preparar o Trello
1. Crie um quadro chamado **`DIO`** com as listas **`A fazer`**, **`Em andamento`** e **`Concluído`**.
2. Acesse `https://trello.com/power-ups/admin/`, crie um novo app/Power-Up (deixe *Iframe connector URL* em branco e marque *"Meu aplicativo não usará recursos de Power-Up"*).
3. Na aba **Chave de API**, gere sua **API Key**, copie o **Secret** e gere o **Token** pelo link de autorização na mesma página.

### 3. Configurar o ambiente virtual e as credenciais
```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux / GitHub Codespaces: source .venv/bin/activate
pip install -r requirements.txt
```

Copie `agenttaskmanager/.env.exemplo` para `agenttaskmanager/.env` e preencha (sem espaço após o `=`):

```env
GOOGLE_GENAI_USE_VERTEXAI=0
GOOGLE_API_KEY=sua-chave-de-api-aqui
TRELLO_API_KEY=sua-chave-de-api-aqui
TRELLO_API_SECRET=seu-segredo-de-api-aqui
TRELLO_TOKEN=seu-token-aqui
```

### 4. Executar e testar
```bash
python -m py_compile agenttaskmanager/agent.py
# Local:
adk web .
# GitHub Codespaces:
adk web --host 0.0.0.0 --port 8000 --allow_origins="*" .
```

*(Observação: no Codespaces, use `--allow_origins="*"` apenas durante testes e encerre com `Ctrl + C` ao finalizar. Para abrir o chat em outra aba, clique na aba **Ports** → porta `8000` → ícone do globo.)*

---

## Testes realizados

- Validação de sintaxe com `python -m py_compile agenttaskmanager/agent.py`.
- Saudação inicial no `adk web`: o agente respondeu em tom cordial informando a data atual (`obter_data_atual`).
- Listagem inicial do quadro vazio (`listar_tarefas`).
- Criação de tarefas a partir de linguagem natural (`adicionar_tarefa`), incluindo interpretação de **duas tarefas em uma única frase** e criação de cards separados.
- Movimentação de card para **`Em andamento`** (`mudar_status_tarefa`), comprovada por prints.

---

## Processo de aprendizagem (Diário de Desenvolvimento)

### Como o harness foi usado
A ideia do harness nasceu em uma das primeiras aulas do bootcamp Itaú Java. Este é o meu segundo harness — o primeiro evoluiu e hoje está integrado em outro projeto meu, também hospedado no GitHub. Neste desafio, usei o harness (DIO Agent) dentro do Antigravity com a regra de **acompanhar e orientar com dicas graduais, sem entregar respostas prontas para copiar e colar**, revisando código linha a linha e explicando o porquê de cada ajuste. Também tive suporte do **Muse** para refinar minhas palavras e organizar ideias.

### Meus avanços em ordem cronológica
1. **Trello:** criei a conta, o quadro `DIO` com as três listas, registrei o Power-Up e gerei `TRELLO_API_KEY`, `TRELLO_API_SECRET` e `TRELLO_TOKEN`.
2. **Ambiente local e ADK:** validei `Python 3.12.10`, criei `agente-trello-dio`, o `.venv`, instalei `google-adk`, `py-trello` e `python-dotenv`, gerei a chave gratuita no Google AI Studio (*Default Gemini Project*) e inicializei o projeto com `adk create agenttaskmanager`.
3. **Segurança e Git:** criei `.env`, `.env.exemplo`, `.gitignore` e `requirements.txt` na raiz, conferi com `git status -u` que `.env` e `.venv/` não eram rastreados e publiquei o repositório no GitHub, abrindo-o no **GitHub Codespaces**.
4. **Código em Python:** escrevi e revisei `obter_data_atual`, `conectar_quadro_dio`, `adicionar_tarefa`, `listar_tarefas` e `mudar_status_tarefa`, validei com `py_compile`, redigi a `instruction` em português e testei ao vivo no `adk web`.
5. **Pesquisa e correção autônoma:** pesquisei como armazenar configurações separadas sem comprometer o repositório, troquei o modelo para `gemini-3.5-flash-lite` após erro `503` e depurei o sumiço dos cards no Trello até resolvê-lo.

### Principais dificuldades e erros enfrentados
- **Trello (configuração inicial):** dúvida sobre *Iframe connector URL*, ter entrado na aba *OAuth 2.0* em vez de *Chave de API* e falha ao montar manualmente a URL de autorização (resolvido pelo link *Token* na página *Chave de API*).
- **PowerShell e ambiente:** comandos rodados em `C:\WINDOWS\System32` ou em pasta duplicada no OneDrive; erro `PSSecurityException` ao ativar `.venv` (resolvido com `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`); colar linhas do `.env` direto no PowerShell (`CommandNotFoundException`); colagem longa do `README.md` travada em `>>` (resolvido com `Ctrl + C` e `notepad README.md`); `git push` rejeitado por `fetch first` (resolvido com `git fetch` + `git push -u origin main --force-with-lease`).
- **Escrita manual no Bloco de Notas:** desalinhamento de indentação (`4/8/12/16` espaços), parâmetros com valores fixos em vez de variáveis, linhas duplicadas (`tools=`, `lista.add_card`), comentários sem `#`, código comentado indevidamente com `#`, parênteses extras em docstring e confusão de ordem (`if not quadro:` antes de `conectar_quadro_dio()`).
- **Segurança:** no começo, tive dificuldade com a formatação do `.env` (espaço após o `=`). Aprendi a manter as credenciais somente no `.env` e nos secrets do Codespaces, fora do Git, com o `.gitignore` protegendo o arquivo, e que qualquer chave exposta precisa ser trocada.

### Onde precisei de suporte com código
Na estrutura das funções em Python, recebi revisões linha a linha, analogias, exemplos paralelos e esqueletos comentados com lacunas para preencher. Na `instruction`, redigi o conteúdo respondendo a perguntas-guia e recebi revisão para alinhar o texto às ferramentas reais e ao formato `AAAA-MM-DD`. Os trechos mais avançados presentes no commit `17289a9` (`unicodedata`, `_normalizar_texto`, `.rstrip(" -")` e `next(...)`) apareceram fora da conversa guiada — a ferramenta exata que os gerou não foi registrada.

### A maior dificuldade depois do código pronto (`adk web`, porta, tela preta e erros)
1. No Codespaces, `adk web .` falhou inicialmente com `bash: adk: command not found` e `.venv/bin/activate: No such file or directory` — resolvido criando `.venv` e instalando `requirements.txt`.
2. Ao abrir a porta `8000`, a tela ficava preta/vazia.
3. Nova execução falhou com `[Errno 98] address already in use` — resolvido encerrando o processo anterior com `pkill -f "adk web"`.
4. No terminal (`adk run agenttaskmanager`), surgiu `ServerError: 503 UNAVAILABLE` (*"This model is currently experiencing high demand"*) no `gemini-3.8-flash` — resolvido trocando para `model='gemini-3.5-flash-lite'` (commit `55a449a`).
5. Os logs revelaram `403 Forbidden` em `/dev-ui/*.js` por bloqueio de origem no proxy do Codespaces — resolvido com `--allow_origins="*" .`. Após uma recaída ao omitir a flag, rodar a linha completa com `Ctrl + Shift + R` no navegador fez a interface e o chat funcionarem.

### O episódio das listas arquivadas no Trello
Mesmo com os cards aparecendo nas respostas do agente no chat, eles não apareciam na aba do Trello aberta no navegador. Rodei comandos de busca no terminal várias vezes e sempre caía no mesmo ponto com listas vazias; reiniciei, fechei tudo e tentei novamente até que um comando de localização sinalizou duplicata de itens fechados. O **Muse** explicou que itens fechados poderiam estar arquivados. Tentei desarquivar por comando sem sucesso até inspecionar novamente o painel do Trello e perceber que havia duas portas/seções: **cartões** e **listas**. Dentro de **listas** arquivadas estavam os meus cartões — trouxe-os de volta para o quadro e arquivei as listas vazias, concluindo a tarefa com os cards visíveis (e a movimentação para `Em andamento` comprovada por prints).

### O que aprendi e o que pretendo estudar mais
- **O que aprendi de verdade:** integrar Python, Google ADK, Gemini e API do Trello do zero; proteger credenciais com `.env` e `.gitignore`; entender o papel de `model`, `description`, `instruction` e `tools`; ler logs de erro (`PSSecurityException`, `Errno 98`, `403`, `503`); e diagnosticar problemas reais usando a própria API quando a interface visual engana.
- **O que ainda quero dominar:** escrever funções Python com mais autonomia (indentação, `for`/`if`/`return` e ordem de execução), entender a fundo recursos como `unicodedata.normalize` e `next(...)`, aplicar `try/except`, corrigir fuso horário nas datas do Trello e buscar o quadro por ID.

---

## Evidências e Prints

> **Observação:** nos cards do Trello aparece `25 de dez.` para tarefas criadas em `26/12/2026`, evidenciando o bug de fuso horário (`UTC` vs. `UTC-3`) registrado em melhorias futuras.
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123150" src="https://github.com/user-attachments/assets/06f0e866-f175-4da1-b319-3e27b1017b1d" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123118" src="https://github.com/user-attachments/assets/f596f8d3-4cdf-4c0e-bf93-bebbe03a3525" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 131204" src="https://github.com/user-attachments/assets/49043a58-ce94-42df-9e88-604d385dcd52" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 131140" src="https://github.com/user-attachments/assets/7d275e6a-f03a-4b33-8cf0-5bf539021cda" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 124029" src="https://github.com/user-attachments/assets/5066cbca-90f2-478e-a287-516fba9b5b83" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123538" src="https://github.com/user-attachments/assets/ce09dcaf-328c-4f39-b0cc-ff97310ce5e4" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123316" src="https://github.com/user-attachments/assets/10c31c71-24d8-4f6c-965b-80cb788b15c2" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123253" src="https://github.com/user-attachments/assets/2d240acc-1b3c-4a8d-8088-c7c95e3e5c8f" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123235" src="https://github.com/user-attachments/assets/ce7c3614-5f00-4c97-a2f3-7bb857c34f3e" />
<img width="1920" height="1080" alt="Captura de tela 2026-12-26 123215" src="https://github.com/user-attachments/assets/f8958021-a983-4756-a196-105b7a9bde00" />

