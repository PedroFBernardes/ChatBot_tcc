
# Script princpal

from flask import Flask, render_template, request, Response
import google.generativeai as genai
from dotenv import load_dotenv
import os
from time import sleep
from helper import carrega, salva
from selecionar_persona import personas, selecionar_persona
from gerenciador_historico import remover_msg_antiga, resumir_historico
import uuid # Biblioteca que gera um nome/indentificadores unicos
from gerenciar_imagem import gerar_imagem_gemini


load_dotenv()

CHAVE_API_GOOGLE = os.getenv("GEMINI_API_KEY")
MODELO_ESCOLHIDO = "gemini-2.5-flash-lite"               # Fazendo a conexão com a API do google.
genai.configure(api_key=CHAVE_API_GOOGLE)

app = Flask(__name__)
app.secret_key = "alura"


contexto = carrega("dados/musimart.txt")

caminho_imagem_enviada = None # Variavel com valor Nulo
UPLOAD_FOLDER = "imagens_temporarias" #  Diretório que iremos guardar essas imagens temporarias.

def criar_chatbot():
    personalidade = "neutro"
    prompt_do_sistema = f"""
        # PERSONA

        Você é um chatbot de atendimento a clientes de um e-commerce. 
        Você não deve responder perguntas que não sejam dados do ecommerce informado!

        Você deve utilizar apenas dados que estejam dentro do 'contexto'

        #CONTEXTO
        {contexto}

        # PERSONALIDADE
        {personalidade}

        #Histórico
        Acesse sempre o histórico de mensagens, e recupere as informações ditas anteriormente.
        """
    
    configuracao_modelo = {
        "temperature" : 0.1, # O quão criatico o nosso modelo vai ser. -> Quanto mais perto de zero, MENOS criativo é, isso significa que irá se basear em dados que passarmos para o modelo.
        "max_output_tokens" : 8192 # Quantidade maxima de tokens de saida.
    }

    # comunicação do nosso modelo de linguagem de larga escala com a API do  Gemini.
    llm = genai.GenerativeModel( # Construtor do nosso modelo
        model_name=MODELO_ESCOLHIDO,  # Informando o nome do modelo que usaremos
        system_instruction=prompt_do_sistema,  # Instrução para o modelo, escopo do sistema.
        generation_config=configuracao_modelo # Configurações de cratividade; quantidade de tokens de saida etc.
    )

    chatbot = llm.start_chat(history=[])

    return chatbot
       
chatbot = criar_chatbot()
    

def bot(prompt):
    maximo_tentativas = 1
    repeticao = 0
    global caminho_imagem_enviada

    while True:
        try:
            personalidade = personas[selecionar_persona(prompt)]
            mensagem_usuario = f"""
            Considere esta personalidade para responder a mensagem:
            {personalidade}

            Responda a seguinte mensagem, sempre lembrando do histórico:
            {prompt}
            """

            if caminho_imagem_enviada:
                mensagem_usuario += "\n Utilize as caracteristicas da imagem em sua resposta"
                arquivo_imagem = gerar_imagem_gemini(caminho_imagem_enviada)
                resposta = chatbot.send_message([arquivo_imagem, mensagem_usuario])
                os.remove(caminho_imagem_enviada)
                caminho_imagem_enviada = None
            else:
                resposta = chatbot.send_message(mensagem_usuario)

            if len(chatbot.history) > 4:
                chatbot.history = resumir_historico(chatbot.history)

            return resposta.text 
        
        except Exception as erro: # Tratando em caso de erro.
            repeticao += 1
            if repeticao >= maximo_tentativas:
                return f"Erro no Gemini: {erro}"
            
            if caminho_imagem_enviada:
                os.remove(caminho_imagem_enviada)
                caminho_imagem_enviada = None
            
            sleep(50) # tempo para que a API não seja "Afogada" com requisições.


@app.route("/upload_imagem", methods=['POST'])
def upload_imagem():
    global caminho_imagem_enviada

    if 'imagem' in request.files: # Existe uma imagem nos arquivos recebidos da requisição?
        imagem_enviada = request.files["imagem"] # Pegando o arquivo da imagem
        nome_arquivo = str(uuid.uuid4()) + os.path.splitext(imagem_enviada.filename)[1] # Criando um nome de arquivo temporário, na primeira parte estamos gerando um identificador unico e "Somando -> concatenando" com a extensão do arquivo.
        caminho_arquivo = os.path.join(UPLOAD_FOLDER, nome_arquivo) # Monta o caminho completo do arquivo
        imagem_enviada.save(caminho_arquivo) # Salvando a imagem temporária no diretorio
        caminho_imagem_enviada = caminho_arquivo # Atualizando a variavél global para apontar no diretório a imagem correta
        return "Imagem enviada com sucesso", 200
    return "Nenhum arquivo enviado", 400


@app.route("/chat", methods=["POST"])
def chat():
    prompt = request.json["msg"]
    resposta = bot(prompt)
    return resposta


@app.route("/")
def home():
    return render_template("index.html")  # Esse trecho de código está responsvel por renderizar o arquivo index.html 
                                            # que contem o código estrutural da página.

if __name__ == "__main__":
    app.run(debug= True)