let chat = document.querySelector('#chat');
let input = document.querySelector('#input');
let botaoEnviar = document.querySelector('#botao-enviar');

let imagemSelecionada;
let botaoAnexo = document.querySelector("#mais_arquivo"); // Selecionando o componente pelo ID
let miniaturaImagem; // Visualização pequena da imagem selecionada

async function pegarImagem(){ // Função assincrona, não precisamos ela terminar para seguir com o código.
    let fileInput = document.createElement("input"); // fileInput -> Abre um selecionador de arquivos.
    fileInput.type = 'file'; // indica que o tipo de arquivo que ele irá ler, no caso arquivo.
    fileInput.accept = "image/*"; // dizendo para que ele aceite arquivo do tipo imagem.

    fileInput.onchange = async e=> { // Função assincrona, não precisamos ela terminar para seguir com o código.
        if (miniaturaImagem){ // verificando se já existe uma miniatura de imagem.
            miniaturaImagem.remove(); // Se existir apagamos.
        }

        imagemSelecionada = e.target.files[0]; // Selecionando uma imagem, o "e" da funnção é o janela exploradora de arquivos e queremos o arquivo selecionado.

        miniaturaImagem = document.createElement('img'); // Criando um elemento novo do tipo imagem
        miniaturaImagem.src = URL.createObjectURL(imagemSelecionada); // definindo que a URL desse elemento é o mesmo da imagem selecionada
        miniaturaImagem.style.maxWidth = '3rem';  //
        miniaturaImagem.style.maxHeight = '3rem'; // Estilização e pasando o tamanho da imagem.
        miniaturaImagem.style.margin = '0.5rem';  //

        document.querySelector('.entrada__container').insertBefore(miniaturaImagem, input); // Colocando a imagem entre o botão de mais e o input.

        let formData = new FormData(); // Buscando dados que iremos utilizar na comunicação do JavaScript e python
        formData.append('imagem', imagemSelecionada); // Vamos adicionar no formulário que informaçõe que serão enviadas para o python a nossa imagem selecionada.

        const response = await fetch('http://127.0.0.1:5000/upload_imagem', {method: 'POST', body: formData}); // Chamando a rota nova "upload_imagem", fazendo um POST e enviando a imagem lá para o python

        const resposta = await response.text(); // 
        console.log(resposta);                  // Esperando uma resposta.
        console.log(imagemSelecionada);         //
    }
    fileInput.click(); // Clicando no input para sair da tela e mostrar as informações necessárias.
}

async function enviarMensagem() {
    if(input.value == "" || input.value == null) return; // Verificamos se o valor é vazio ou nulo, se sim retornamos a função vazia(sem  ação)
    let mensagem = input.value; // Caso o input tenha algum valor, armazenamos esse valor na variável.
    input.value = ""; // e em seguida "zeramos" a variável deixando ela vazia, para que o usuário possa enviar mais mensagems.

    if(miniaturaImagem){
        miniaturaImagem.remove()
    }

    let novaBolha = criaBolhaUsuario(); // Cria uma nova "Bolha no chat"
    novaBolha.innerHTML = mensagem; // Nessa novaBolha acessamos o método innerHTML que permite "printarmos/gravar" na tela o conteudo da mensagem que foi pego do input da função acima.
    chat.appendChild(novaBolha); // Esse conteudo fica alinhado logo abaixo do outro balão já existente na tela

    let novaBolhaBot = criaBolhaBot(); // Seguimos o memso processo do método anterior.
    chat.appendChild(novaBolhaBot); // alinhamos o balão logo abaixo da entrada do usuário
    vaiParaFinalDoChat(); // Garantimos aqui que a tela do usuário irá sempre "rolar" para  baixo
    novaBolhaBot.innerHTML = "Analisando" // Enquanto a resposta da requisição não vier, o balão terá escrito nele "Analisando..."

    let estados = ["Analisando .", "Analisando ..", "Analisando ...", "Analisando ."]; //
    let indiceEstado = 0;                                                              // 

    let intervaloAnimação = setInterval(() => {                                        // Criando a animação do analizando, setInterval está atualizando o estado do nosso array a cada 500 milissegundos
        novaBolhaBot.innerHTML = estados[indiceEstado];                                //
        indiceEstado = (indiceEstado + 1) % estados.length;                            //
    }, 500);
    
    // Envia requisição com a mensagem para a API do ChatBot
    const resposta = await fetch("http://127.0.0.1:5000/chat", { // Solicitamos uma requisição no servidor para o endpoint "/chat"
        method: "POST",     // Informamos que o metodo é o post (envio de dados)
        headers: {
        "Content-Type": "application/json",  // Aqui estamos indicando que o tipo de dado que estamos enviando é do tipo Json.
        },
        body: JSON.stringify({'msg':mensagem}), // Aqui criamos um Json com um campo unico chamdo "msg" e que o conteudo desse campo é a variavel "mensagem" que capturamos mais cedo no input do usuário.
    });
    const textoDaResposta = await resposta.text(); // atribuimos o conteudo da "resposta" no formato .text á variável textoDaResposta
    console.log(textoDaResposta); // exibimos

    clearInterval(intervaloAnimação); // Limpando a animação antes de exibir a resposta para o usuário

    novaBolhaBot.innerHTML = textoDaResposta.replace(/\n/g, '<br>'); // Acessamos a bolha do bot e alteramos o conteudo com o innerHTML, trocando o Analisando... pelo retorno do bot/api
    vaiParaFinalDoChat(); // Scrollamos a tela do usuário para o final.
}

function criaBolhaUsuario() {
    let bolha = document.createElement('p');
    bolha.classList = 'chat__bolha chat__bolha--usuario';
    return bolha;
}

function criaBolhaBot() {
    let bolha = document.createElement('p');
    bolha.classList = 'chat__bolha chat__bolha--bot';
    return bolha;
}

function vaiParaFinalDoChat() {
    chat.scrollTop = chat.scrollHeight;
}

botaoEnviar.addEventListener('click', enviarMensagem);
input.addEventListener("keyup", function(event) {
    event.preventDefault();
    if (event.keyCode === 13) {
        botaoEnviar.click();
    }
});

botaoAnexo.addEventListener('click', pegarImagem) // Adicionandon um evento novo, toda vez que clicar no botão ele ira chamar a função pegar imagem e irá abrir a janelinha de arquivos.