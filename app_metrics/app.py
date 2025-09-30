from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics
import time

app = Flask(__name__)

# 1. Inicialize a extensão
# Ela configura automaticamente:
# - O endpoint /metrics
# - Métricas de Latência (Histogram) e Contagem/Erros (Counter) por rota.
metrics = PrometheusMetrics(app)


# 2. Exemplo de Rota Simples
@app.route('/')
def home():
    time.sleep(0.01)
    return "Home Page"

# 3. Exemplo de Rota com Erro (simulando um problema no servidor)
@app.route('/fail')
def fail_route():
    # Isso será contado automaticamente como um erro 500
    raise Exception("Simulated Server Error")

# 4. Exemplo de Métrica Personalizada (Opcional)
# Você pode registrar um contador personalizado se precisar rastrear eventos de negócio
@app.route('/login')
@metrics.counter('login_attempts', 'Número de tentativas de login')
def login():
    return jsonify({"status": "ok"})


if __name__ == '__main__':
    # Execute a aplicação. O endpoint /metrics está ativo!
    app.run(host='0.0.0.0', port=5000)