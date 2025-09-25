import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

CHAVE_API_GOOGLE = os.getenv("GEMINI_API_KEY")
MODELO_ESCOLHIDO = "gemini-2.5-flash-lite"
genai.configure(api_key=CHAVE_API_GOOGLE)


def remover_msg_antiga(historico):
    return historico[2:]
               

def resumir_historico(historico):
    texto_completo = " ".join([parte.text if hasattr(parte, 'text') else parte for mensagem in historico for parte in mensagem['parts']])

    prompt_resumo = f"""
    Resuma o seguinte histórico mantendo as informações essenciais para continuar uma connversa coerente:
    {texto_completo}
    """

    llm = genai.GenerativeModel(
        model_name=MODELO_ESCOLHIDO,
        system_instruction="Você é um assistente de resumo.",
        generation_config={"temperature": 0.5, "max_output_tokens": 512}
    )

    resposta = llm.generate_content(prompt_resumo)
    resumo = resposta.text.strip()

    historico_resumido = [{'role': 'model', 'parts': [resumo]}]

    print(historico_resumido)

    return historico_resumido

def resumir_historico(historico):
    texto_completo = " "
    lista = []
    for mensagem in historico:
        for parte in mensagem.parts: # O problema que estava dando antes é que essa variavel mensagem é um OBJETO CONTENT que não é iteravel como dicionários e lista, por isso precisamo acesar os campos dele. EX. content  + . + (campo que queremos!)
            if hasattr(parte, 'text'):
                lista.append(parte.text)
            else:
                lista.append(parte.text)

    texto_completo = " ".join(lista)

    # Preciso melhorar esse propot quando for fazer minha própria aplicação, esse resumos está saindo muito genérico.
    prompt = f"Resuma esse histórico de conversa mantendo apenas as informações essenciais para continuar a conversa. {texto_completo}" # O que ele precisa fazer.

    llm = genai.GenerativeModel( # Aqui estou criando o meu modelo de linguagem.
        model_name=MODELO_ESCOLHIDO, # Especificando qual versão da IA eu vou usar.
        system_instruction="Você é um agente de resumo", # O que ele é
        generation_config={"temperature": 0.5, "max_output_tokens": 512} # Configuração de criatividade e limite de saida de tokens.
    )

    resposta = llm.generate_content(prompt) # Estamos solicitando ao modelo que faça o que está no prompt e armazenado a saida na váriavel resposta.
    resumo = resposta.text.strip()          # Formatando a saida para pegar apenas o elemento 'text' e tirando espaços que podem ter vindo antes ou depois.

    historico_resumido = [{'role': 'model', 'parts': [resumo]}] # Aqui estamos seguindo o padrão da API presente no chatBot.history, que é uma lista de dicionários onde esse 'role' significa quem enviou a mensagem
                                                                # e 'model' significa que pretence a IA, no 'parts' vai o conteudo. Assim deixamos de facil acesso caso precisemos usar algum outro método no futuro.

    print(f" Resumo: {resumo}")

    return historico_resumido # Retornado o histórico resumido.