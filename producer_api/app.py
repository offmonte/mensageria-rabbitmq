import os
import json
import pika
from flask import Flask, request, jsonify

app = Flask(__name__)

# Configurações do RabbitMQ
RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'localhost')
RABBITMQ_USER = os.environ.get('RABBITMQ_USER', 'guest')
RABBITMQ_PASS = os.environ.get('RABBITMQ_PASS', 'guest')
QUEUE_NAME = 'task_queue'

def connect_rabbitmq():
    """Estabelece a conexão com o RabbitMQ."""
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parameters = pika.ConnectionParameters(RABBITMQ_HOST, 5672, '/', credentials)
    connection = pika.BlockingConnection(parameters)
    channel = connection.channel()
    # Garante que a fila existe. durable=True torna a fila persistente.
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    return connection, channel

@app.route('/publish', methods=['POST'])
def publish_message():
    """Endpoint para receber dados e publicar uma mensagem no RabbitMQ."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Nenhum dado JSON fornecido"}), 400

        message = {
            "task_id": os.urandom(8).hex(),
            "payload": data
        }
        
        message_body = json.dumps(message)

        connection, channel = connect_rabbitmq()
        
        # Publica a mensagem
        channel.basic_publish(
            exchange='', # Usa o exchange padrão (default exchange)
            routing_key=QUEUE_NAME,
            body=message_body,
            properties=pika.BasicProperties(
                delivery_mode=pika.spec.PERSISTENT_DELIVERY_MODE # Torna a mensagem persistente
            )
        )
        
        connection.close()
        
        print(f" [x] Enviado '{message_body}'")
        return jsonify({
            "status": "Mensagem enviada com sucesso",
            "message": message
        }), 200

    except Exception as e:
        print(f"Erro ao publicar mensagem: {e}")
        return jsonify({"error": f"Erro interno: {str(e)}"}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de health check."""
    return jsonify({"status": "ok", "service": "producer_api"}), 200

if __name__ == '__main__':
    # A API será executada na porta 5000 dentro do container
    app.run(host='0.0.0.0', port=5000)
