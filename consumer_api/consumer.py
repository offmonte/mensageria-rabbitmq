import os
import json
import time
import pika

# Configurações do RabbitMQ
RABBITMQ_HOST = os.environ.get('RABBITMQ_HOST', 'localhost')
RABBITMQ_USER = os.environ.get('RABBITMQ_USER', 'guest')
RABBITMQ_PASS = os.environ.get('RABBITMQ_PASS', 'guest')
QUEUE_NAME = 'task_queue'

def callback(ch, method, properties, body):
    """Função chamada quando uma mensagem é recebida."""
    try:
        message = json.loads(body)
        print(f" [x] Recebido: {message}")
        
        # Simulação de um processamento demorado
        processing_time = len(body) % 5 + 1 # Tempo de 1 a 5 segundos
        print(f" [.] Processando tarefa {message.get('task_id')} por {processing_time} segundos...")
        time.sleep(processing_time)
        
        # Lógica de processamento da mensagem
        payload = message.get('payload', {})
        print(f" [v] Tarefa {message.get('task_id')} concluída. Dados processados: {payload}")

        # Confirma o recebimento da mensagem (ACK)
        ch.basic_ack(delivery_tag=method.delivery_tag)
        
    except json.JSONDecodeError:
        print(f" [!] Erro ao decodificar JSON: {body.decode()}")
        # Rejeita a mensagem (NACK) para que ela possa ser reprocessada ou movida para uma fila de erro (DLQ)
        # Por simplicidade, vamos apenas rejeitar sem re-enfileirar (requeue=False)
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    except Exception as e:
        print(f" [!] Erro durante o processamento: {e}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)


def start_consuming():
    """Inicia o consumidor e espera por mensagens."""
    print(" [*] Tentando conectar ao RabbitMQ...")
    
    # Loop de reconexão
    while True:
        try:
            credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
            parameters = pika.ConnectionParameters(RABBITMQ_HOST, 5672, '/', credentials)
            connection = pika.BlockingConnection(parameters)
            channel = connection.channel()
            
            # Garante que a fila existe e é durável (a mesma da produtora)
            channel.queue_declare(queue=QUEUE_NAME, durable=True)
            
            # Configura o QoS (Quality of Service) para garantir que o consumidor só receba uma nova mensagem
            # após confirmar a anterior (pré-busca de 1 mensagem)
            channel.basic_qos(prefetch_count=1)
            
            # Inicia o consumo
            channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
            
            print(' [*] Esperando por mensagens. Para sair, pressione CTRL+C')
            channel.start_consuming()
            
        except pika.exceptions.AMQPConnectionError as e:
            print(f" [!] Erro de conexão com RabbitMQ: {e}. Tentando reconectar em 5 segundos...")
            time.sleep(5)
        except KeyboardInterrupt:
            print(" [!] Consumidor interrompido.")
            if 'connection' in locals() and connection.is_open:
                connection.close()
            break
        except Exception as e:
            print(f" [!] Erro inesperado: {e}. Tentando reconectar em 5 segundos...")
            time.sleep(5)

if __name__ == '__main__':
    start_consuming()
