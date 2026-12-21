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
    # Conecta no quadro primeiro, e só depois checa se não achou
    quadro =conectar_quadro_dio()
    if not quadro:
        return "Quadro DIO não encontrado."
         
    # Cria a lista vazia e limpa o texto do status
    resultado = []
    status_limpo = status.lower().strip().replace("í", "i")
          
    #Percorre listas e cards
    for lista in quadro.list_lists():
        if status_limpo =="todas" or lista.name.lower().replace("í", "i") == status_limpo:
            for card in lista.list_cards():
                resultado.append(f"[{lista.name}] {card.name} - {card.desc}")
         #se a lista resultado continuar vazia, avisa; senão devolve tudo em texto
        

    if not resultado:
    
        return        "Nenhuma tarefa encontrada."
    return "\n".join(resultado)

def mudar_status_tarefa(nome_tarefa: str, novo_status: str) -> str:
    ("""explique que move a tarefa nome_tarefa no quadro DIO para o novo_status (A fazer, Em andamento ou Concluído""")
     # 1. qual função sua la de cima conecta no quadro DIO?
    quadro = conectar_quadro_dio 
    if not quadro: " Quadro DIO não encontrado." 
    #return "Quadro DIO não encontrado."

     # 2. Encontra a lista de destino e para o laço assim que encontrar 
     # listas = quadro.list_list()
     # lista_destino = None
     # status_limpo = novo_status.lower().strip().replace("í", "i")
     # for lista in listas:
        #  if lista name.lower().replace("í", "i") == status_limpo:
            # lista_destino = lista
            # break
            
    
    if not lista destino:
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
      
      

