import time
from prometheus_client import make_wsgi_app, Counter, Histogram, generate_latest, REGISTRY
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from flask import request, make_response

# -------------------------------------------------------------
# 1. Definição das Métricas Padrão (4 Sinais de Ouro)
# -------------------------------------------------------------
REQUEST_LATENCY = Histogram(
    'http_request_duration_seconds',
    'Latência das requisições HTTP (em segundos)',
    ['method', 'endpoint']
)

REQUEST_COUNT = Counter(
    'http_requests_total',
    'Contagem de requisições HTTP',
    ['method', 'endpoint', 'status']
)

# -------------------------------------------------------------
# 2. Métricas Personalizadas (Se precisar)
# -------------------------------------------------------------
DATABASE_CALLS = Counter(
    'db_calls_total',
    'Total de chamadas ao banco de dados',
    ['operation']
)

# -------------------------------------------------------------
# 3. Funções de Registro e Exposição
# -------------------------------------------------------------

def start_timer():
    """Registra o tempo de início da requisição."""
    request.start_time = time.time()

def record_request_metrics(response):
    """Calcula latência e incrementa contadores."""
    endpoint = request.path
    
    # 1. Latência
    resp_time = time.time() - request.start_time
    REQUEST_LATENCY.labels(
        method=request.method,
        endpoint=endpoint
    ).observe(resp_time)

    # 2. Contagem e Erros
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status=response.status_code
    ).inc()
    
    return response

def setup_metrics(app):
    """
    Função principal para anexar o monitoramento à aplicação Flask.
    """
    # Adiciona as funções de timer e registro aos hooks do Flask
    app.before_request(start_timer)
    app.after_request(record_request_metrics)

    # Cria o endpoint /metrics para ser raspado pelo Prometheus
    @app.route('/metrics')
    def metrics():
        res = generate_latest(REGISTRY)
        return make_response(res, 200, {'Content-Type': 'text/plain; version=0.0.4; charset=utf-8'})

    print("Métricas do Prometheus configuradas com sucesso nos hooks do Flask.")