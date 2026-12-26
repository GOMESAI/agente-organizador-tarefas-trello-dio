from datetime import datetime
import unicodedata 
from google.adk.agents.llm_agent import Agent
import os
from dotenv import load_dotenv
from trello import TrelloClient

load_dotenv()
def obter_data_atual() -> str:
    """Retorna a data e a hora atuais."""
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")

def conectar_quadro_dio():
    client = TrelloClient(api_key=os.getenv("TRELLO_API_KEY"), api_secret=os.getenv("TRELLO_API_SECRET"), token=os.getenv("TRELLO_TOKEN") )
    quadros = client.list_boards()
    for quadro in quadros:
        if quadro.name == "DIO":
            return quadro
    return None 

def adicionar_tarefa(nome: str, descricao: str, data_entrega: str) -> str:  
    """a função adiciona uma tarefa na lista "A fazer" do quadro DIO e que data_entrega deve vir no formato AAAA-MM-DD."""
    quadro = conectar_quadro_dio()
    if not quadro:
        return "Quadro DIO não encontrado."
    listas = quadro.list_lists()
    for lista in listas:
        if lista.name.lower() in ["a fazer", "to do", "todo"]:
            lista.add_card(name=nome, desc=descricao, due=data_entrega)
            return f"Tarefa '{nome}' adicionada com sucesso!"
    return "A lista 'A fazer' não foi encontrada."

def _normalizar_texto(texto: str) -> str:
    """Remove acentos, aplica minúsculas e remove espaços extras."""
    sem_acentos = unicodedata.normalize("NFKD", texto)
    apenas_ascii = "".join(ch for ch in sem_acentos if not unicodedata.combining(ch))
    return apenas_ascii.lower().strip()

def listar_tarefas(status: str = "todas") -> str:
    """Lista tarefas do quadro DIO filtrando por todas, a fazer, em andamento ou concluído."""
    quadro = conectar_quadro_dio()
    if not quadro:
        return "Quadro DIO não encontrado."

    resultado = []
    status_limpo = _normalizar_texto(status)

    # Percorre listas e cards do quadro
    for lista in quadro.list_lists():
        nome_lista_limpo = _normalizar_texto(lista.name)
        if status_limpo == "todas" or nome_lista_limpo == status_limpo:
            for card in lista.list_cards():
                desc = card.desc or ""
                resultado.append(f"[{lista.name}] {card.name} - {desc}".rstrip(" -"))

    if not resultado:
        return "Nenhuma tarefa encontrada."

    return "\n".join(resultado)


def mudar_status_tarefa(nome_tarefa: str, novo_status: str) -> str:
    """Move a tarefa nome_tarefa no quadro DIO para o novo_status (A fazer, Em andamento ou Concluído)."""
    quadro = conectar_quadro_dio()
    if not quadro:
        return "Quadro DIO não encontrado."

    nome_alvo = _normalizar_texto(nome_tarefa)
    status_alvo = _normalizar_texto(novo_status)

    listas = quadro.list_lists()
    lista_destino = next(
        (lista for lista in listas if _normalizar_texto(lista.name) == status_alvo),
        None,
    )
    if not lista_destino:
        return f"Status/lista '{novo_status}' não encontrado no quadro DIO."

    for lista in listas:
        for card in lista.list_cards():
            if _normalizar_texto(card.name) == nome_alvo:
                if lista.id == lista_destino.id:
                    return f"A tarefa '{card.name}' já está em '{lista_destino.name}'."
                card.change_list(lista_destino.id)
                return f"Tarefa '{card.name}' movida para '{lista_destino.name}'."

    return f"Tarefa '{nome_tarefa}' não encontrada no quadro DIO."
     

root_agent = Agent(
    model='gemini-flash-latest',
    name='root_agent',
    description='Assistente amigável que organiza tarefas do dia no quadro DIO do Trello.',
    instruction="""
    Você é um assistente amigável que ajuda a organizar tarefas no quadro DIO do Trello.
    Use um tom simpático, com português formal mas sem exageros, como quem conversa com um amigo.

    No início da conversa, apresente-se, diga que está aqui para ajudar, chame a ferramenta obter_data_atual para informar a data de hoje, pergunte como a pessoa está se sentindo e quais são as tarefas do dia.

    Quando a pessoa informar uma tarefa, crie um card no quadro DIO do Trello usando a ferramenta adicionar_tarefa, com nome, descrição e data de entrega sempre no formato AAAA-MM-DD (ex.: 2026-12-21).

    Use a ferramenta listar_tarefas quando a pessoa pedir para ver suas tarefas (todas ou filtradas por status).

    Use a ferramenta mudar_status_tarefa quando a pessoa avisar que começou, concluiu ou quiser mover uma tarefa entre A fazer, Em andamento e Concluído, ou trouxer novas informações de status.
    """,
    tools=[obter_data_atual, adicionar_tarefa, listar_tarefas, mudar_status_tarefa],
)
      
      

