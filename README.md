# Exemplo de Comunicação entre APIs com RabbitMQ

Este repositório contém um exemplo funcional de duas APIs (uma Produtora e uma Consumidora) que se comunicam de forma assíncrona utilizando o **RabbitMQ** como Message Broker.

## ⚙️ Arquitetura

O projeto é orquestrado via Docker Compose e consiste em três serviços principais:

| Serviço | Tecnologia | Função | Porta Exposta |
| :--- | :--- | :--- | :--- |
| `rabbitmq` | RabbitMQ (com Management UI) | Message Broker. Garante a entrega e persistência das mensagens. | 5672 (AMQP), 15672 (UI) |
| `producer_api` | Python (Flask, pika) | API REST que recebe requisições HTTP e publica mensagens na fila do RabbitMQ. | 5000 |
| `consumer_api` | Python (pika) | Serviço que escuta a fila do RabbitMQ, consome as mensagens e simula o processamento. | Nenhuma |

A comunicação segue o padrão **Produtor-Consumidor** (Publisher-Subscriber), onde a `producer_api` envia mensagens para uma fila (`task_queue`) e a `consumer_api` as retira para processamento.

## 🚀 Como Rodar o Projeto

O projeto é totalmente conteinerizado e requer apenas o **Docker** e o **Docker Compose** instalados em sua máquina.

1.  **Clone o Repositório:**
    ```bash
    git clone https://github.com/offmonte/mensageria-rabbitmq.git
    cd mensageria-rabbitmq
    ```

2.  **Subir os Serviços:**
    Execute o comando abaixo para construir as imagens e iniciar os três containers em modo *detached* (segundo plano):
    ```bash
    docker compose up --build -d
    ```
    *Nota: O `producer_api` e o `consumer_api` só iniciam após o `rabbitmq` estar saudável, garantindo a conexão.*

3.  **Verificar o Status:**
    Confirme que todos os serviços estão rodando:
    ```bash
    docker compose ps
    ```

## 🧪 Como Testar a Comunicação

### 1. Acessar a Interface de Gerenciamento do RabbitMQ

Você pode monitorar a fila e as mensagens acessando a interface web:

*   **URL:** `http://localhost:15672`
*   **Usuário:** `user`
*   **Senha:** `password`

### 2. Enviar uma Mensagem (Via Producer API)

Use o `curl` ou uma ferramenta como Postman para enviar uma requisição `POST` para a `producer_api`. O corpo da requisição será o payload da mensagem.

**Exemplo de Requisição:**

```bash
curl -X POST http://localhost:5000/publish \
-H "Content-Type: application/json" \
-d '{"tipo_tarefa": "gerar_relatorio", "dados": {"usuario_id": 123, "periodo": "2025-11"}}'
```

**Resposta Esperada (JSON):**

```json
{
  "status": "Mensagem enviada com sucesso",
  "message": {
    "task_id": "...",
    "payload": {
      "tipo_tarefa": "gerar_relatorio",
      "dados": {
        "usuario_id": 123,
        "periodo": "2025-11"
      }
    }
  }
}
```

### 3. Observar o Consumidor

Ao enviar a requisição, a `producer_api` publica a mensagem na fila. A `consumer_api` irá automaticamente:

1.  Receber a mensagem.
2.  Simular um tempo de processamento (1 a 5 segundos).
3.  Imprimir no log a conclusão da tarefa.

Você pode acompanhar os logs do consumidor em tempo real:

```bash
docker compose logs -f consumer_api
```

Você verá logs como:

```
consumer_api |  [*] Esperando por mensagens. Para sair, pressione CTRL+C
consumer_api |  [x] Recebido: {'task_id': '...', 'payload': {'tipo_tarefa': 'gerar_relatorio', 'dados': {'usuario_id': 123, 'periodo': '2024-10'}}}
consumer_api |  [.] Processando tarefa ... por 3 segundos...
consumer_api |  [v] Tarefa ... concluída. Dados processados: {'tipo_tarefa': 'gerar_relatorio', 'dados': {'usuario_id': 123, 'periodo': '2024-10'}}
```

## 🛑 Como Parar e Limpar

Para parar e remover os containers, redes e volumes criados pelo Docker Compose:

```bash
docker compose down
```

## 📂 Estrutura do Projeto

```
messaging_apis/
├── consumer_api/
│   ├── consumer.py         # Lógica do consumidor RabbitMQ
│   └── Dockerfile
│   └── requirements.txt
├── producer_api/
│   ├── app.py              # API Flask (Produtora)
│   └── Dockerfile
│   └── requirements.txt
├── docker-compose.yml      # Orquestração dos 3 serviços (RabbitMQ, Producer, Consumer)
└── README.md               # Este arquivo
```
