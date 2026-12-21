from datetime import datetime 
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

def listar_tarefas(status: str = "todas") -> str:
    """Lista tarefas do quadro DIO filtrando por todas, a fazer, em andamento ou concluído."""
    quadro = conectar_quadro_dio()
    if not quadro:
        return "Quadro DIO não encontrado."

    resultado = []
    status_limpo = status.lower().strip().replace("í", "i")

    # Percorre listas e cards
    for lista in quadro.list_lists():
        if status_limpo == "todas" or lista.name.lower().replace("í", "i") == status_limpo:
            for card in lista.list_cards():
                resultado.append(f"[{lista.name}] {card.name} - {card.desc}")

    if not resultado:
        return "Nenhuma tarefa encontrada."

    return "\n".join(resultado)
import unicodedata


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
   
    if not lista_destino:
        return "lista de destino nao encontrada"

    # 3. procura o card pelo nome e move para  .id da lista de destino
    for lista in listas:
        for card in lista.list_cards():
            if card.name.lower() == nome_tarefa.lower().strip():
                card.change_list(lista_destino.id)
                return f"tarefa '[{card.name}]' movida para '{ lista_destino.nome}' com sucesso!"


    return f"tarefa '{nome_tarefa}' nao encontrada."        

root_agent = Agent(
    model='gemini-3.8-flash',
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge',
    tools=[obter_data_atual, adicionar_tarefa, listar_tarefas, mudar_status_tarefa],)
      
      

