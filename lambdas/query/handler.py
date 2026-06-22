import json
import boto3
import os

bedrock = boto3.client("bedrock-runtime", region_name=os.environ["REGION"])
dynamodb = boto3.resource("dynamodb", region_name=os.environ["REGION"])

def get_embedding(text):
    response = bedrock.invoke_model(
        modelId="amazon.titan-embed-text-v1",
        body=json.dumps({"inputText": text})
    )
    result = json.loads(response["body"].read())
    return result["embedding"]

def cosine_similarity(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    mag_a = sum(x**2 for x in a) ** 0.5
    mag_b = sum(x**2 for x in b) ** 0.5
    return dot / (mag_a * mag_b) if mag_a and mag_b else 0

def buscar_chunks_relevantes(pergunta_embedd
@'
import json
import boto3
import os

bedrock = boto3.client("bedrock-runtime", region_name=os.environ["REGION"])
dynamodb = boto3.resource("dynamodb", region_name=os.environ["REGION"])

def get_embedding(text):
    response = bedrock.invoke_model(
        modelId="amazon.titan-embed-text-v1",
        body=json.dumps({"inputText": text})
    )
    result = json.loads(response["body"].read())
    return result["embedding"]

def cosine_similarity(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    mag_a = sum(x**2 for x in a) ** 0.5
    mag_b = sum(x**2 for x in b) ** 0.5
    return dot / (mag_a * mag_b) if mag_a and mag_b else 0

def buscar_chunks_relevantes(pergunta_embedding, table, top_k=3):
    response = table.scan(
        FilterExpression="begins_with(conversation_id, :prefix)",
        ExpressionAttributeValues={":prefix": "doc#"}
    )
    items = response.get("Items", [])
    scored = []
    for item in items:
        embedding = json.loads(item["embedding"])
        score = cosine_similarity(pergunta_embedding, embedding)
        scored.append((score, item["text"], item["source"]))
    scored.sort(reverse=True)
    return scored[:top_k]

def lambda_handler(event, context):
    body = json.loads(event.get("body", "{}"))
    pergunta = body.get("pergunta", "")
    if not pergunta:
        return {"statusCode": 400, "body": json.dumps({"erro": "Campo pergunta e obrigatorio"})}
    print(f"Pergunta: {pergunta}")
    table = dynamodb.Table(os.environ["TABLE_NAME"])
    pergunta_embedding = get_embedding(pergunta)
    chunks_relevantes = buscar_chunks_relevantes(pergunta_embedding, table)
    if not chunks_relevantes:
        return {"statusCode": 200, "body": json.dumps({"resposta": "Nenhum documento encontrado. Envie um PDF primeiro."})}
    contexto = "\n\n".join([f"Trecho de {src}:\n{text}" for _, text, src in chunks_relevantes])
    prompt = f"Voce e um assistente que responde perguntas com base em documentos.\n\nUse apenas as informacoes abaixo para responder.\n\n{contexto}\n\nPergunta: {pergunta}\n\nResposta:"
    response = bedrock.invoke_model(
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
        body=json.dumps({"anthropic_version": "bedrock-2023-05-31", "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]})
    )
    result = json.loads(response["body"].read())
    resposta = result["content"][0]["text"]
    return {"statusCode": 200, "body": json.dumps({"resposta": resposta, "fontes": list(set([src for _, _, src in chunks_relevantes]))})}
