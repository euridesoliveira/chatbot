from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Respostas do chatbot
respostas = {
    "oi": "Olá! Como posso ajudar?",
    "olá": "Oi! Tudo bem?",
    "obrigado": "De nada!",
    "tchau": "Até logo!",
    "adeus": "Até mais! 😊"
}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    # Recebe a mensagem do usuário
    mensagem = request.form.get("mensagem", "").strip().lower()
    
    # Procura a resposta ou devolve mensagem padrão
    resposta = respostas.get(mensagem, "Não entendi. Pode repetir?")
    
    # Retorna a resposta como texto
    return resposta

if __name__ == "__main__":
    app.run(debug=True)