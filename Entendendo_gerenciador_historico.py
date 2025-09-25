"""
def resumir_historico(historico): 
    texto_completo = " ".join([
        parte.text if hasattr(parte, 'text') else parte
        for mensagem in historico for parte in mensagem.parts
    ])


implementação do resumo de hisórico para o chatbot, de forma mais clara para mim!


Código a ser entendido:

 texto_completo = " ".join([
        parte.text if hasattr(parte, 'text') else parte
        for mensagem in historico for parte in mensagem['parts']
    ])

________________________________________________________________________________________________________________________________________________________________
# 1 linha - Neste ponto criamos a função de resumir o histórico dizendo que ela recebe um parametro do tipo histórico.                                          |
# 2 linha - Estamos definindo uma variavel vazia que ira receber o texto resumido pela IA.                                                                      |
# 3 linha - Criamos uma lista vazia que recebera cada parte da nossa iteração no futuro.                                                                        |
# 4 linha - Criamos um loop para percorrer cada conversa do nosso histórioco.                                                                                   |
# 5 linha - Nesse 2º loop pegamos o atributo 'parts' de cada conversa, tanto a entrada do usuário como a resposta da própria IA.                                |
# 6 e 7 linha - Verificamos se o objeto "parte" tem o atributo 'text' e caso tenha, inserimos ele na lista vazia.                                               |
# 8 e 9 linha - Colocamos cada entrada, tanto do usuário como da IA(que estão no formato texto), na nossa lista vazia.                                          |
# 10 linha - Fazemos a concatenação de cada item da lista e colocamos numa string vazia, isso faz com que agora ela tenha um resumo completo da conversa.       |
# 11 linha - Retornamos o resumo para ser usado.                                                                                                                |
                                                                                                                                                                |
    def resumir_historico(historico):                                                                                                                           |
    texto_completo = ""                                                                                                                                         |                                                                                                                             
    texto = []                                                                                                                                                  |
    for mensagem in historico:                                                                                                                                  |
        for parte in mensagem['parts']:                                                                                                                         |   
            if hasattr(parte, 'text'):                                                                                                                          |  
                texto.append(parte.text)                                                                                                                        |    
            else:                                                                                                                                               |
                texto.append(parte)                                                                                                                             |  
    texto_completo = " ".join(texto)                                                                                                                            |
________________________________________________________________________________________________________________________________________________________________|

"""

import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

CHAVE_API_GOOGLE = os.getenv('GEMINI_API_KEY') #
MODELO_ESCOLHIDO = 'gemini-2.5-flash-lite'     #    Criando a conexão com a API do Google GEMINI
genai.configure(api_key=CHAVE_API_GOOGLE)      #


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
    print(texto_completo)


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

    print(resumo)

    return historico_resumido # Retornado o histórico resumido.

