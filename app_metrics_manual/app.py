from flask import Flask, jsonify
from monitoring.metrics import setup_metrics, DATABASE_CALLS # Importe suas métricas e setup

app = Flask(__name__)

# Configura o monitoramento
setup_metrics(app) 

@app.route('/')
def home():
    # Exemplo de uso de métrica personalizada
    DATABASE_CALLS.labels('select').inc() 
    return "Home Page. DB call registered."

@app.route('/users/<int:user_id>')
def get_user(user_id):
    DATABASE_CALLS.labels('select').inc() 
    if user_id == 500:
        # Erros aqui são automaticamente contados por `record_request_metrics`
        raise Exception("Database Error")
    
    return jsonify({"id": user_id, "name": f"User {user_id}"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)