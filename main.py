import os
import base64
from flask import Flask, render_template, request, jsonify
from groq import Groq

app = Flask(__name__)

# --- CONFIGURAÇÃO DA IA ---
client = Groq(api_key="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")

# Voltando para o seu modelo original
MODELO = "meta-llama/llama-4-scout-17b-16e-instruct"

instrucao_sistema = """
Você é o atendente virtual da Pizzaria Pantanal. 
REGRAS:
1. Responda APENAS com base na imagem do cardápio enviada.
2. Regra Meia-Meia: O preço é o da pizza MAIS CARA. 
   - NÃO explique essa regra no resumo ou nas respostas, a menos que o cliente pergunte "por que" ou "como foi calculado".
3. AO CONFIRMAR O PEDIDO: 
   - Use a frase: "Seu pedido foi confirmado!" 
   - Liste os itens e o valor total.
   - Peça para o cliente clicar no botão do WhatsApp abaixo para finalizar.
"""


def carregar_imagem_base64(caminho):
    try:
        with open(caminho, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    except:
        return None


# Busca a imagem na pasta imagens
caminho_imagem = os.path.join("imagens", "cardapio.jpg")
imagem_base64 = carregar_imagem_base64(caminho_imagem)

# Iniciamos o histórico com a imagem apenas na primeira posição
historico = [
    {
        "role": "user",
        "content": [
            {"type": "text",
             "text": f"Instrução: {instrucao_sistema}\nAnalise o cardápio anexo para atender os clientes."},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{imagem_base64}"}}
        ]
    }
]


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/perguntar', methods=['POST'])
def perguntar():
    global historico
    mensagem_usuario = request.json.get("mensagem")

    # Mantém o histórico curto para evitar erros de servidor
    if len(historico) > 8:
        historico = [historico[0]] + historico[-6:]

    historico.append({"role": "user", "content": [{"type": "text", "text": mensagem_usuario}]})

    try:
        completion = client.chat.completions.create(
            model=MODELO,
            messages=historico,
            temperature=0.1
        )
        resposta = completion.choices[0].message.content
        historico.append({"role": "assistant", "content": resposta})
        return jsonify({"resposta": resposta})
    except Exception as e:
        print(f"Erro: {e}")
        return jsonify({"resposta": "Desculpe, o sistema falhou. Pode repetir o pedido?"}), 500


if __name__ == '__main__':
    app.run(debug=True)