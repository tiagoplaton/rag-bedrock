import json
import boto3
import os
import re
from pypdf import PdfReader
from io import BytesIO

s3 = boto3.client('s3')
bedrock = boto3.client('bedrock-runtime', region_name=os.environ['REGION'])
dynamodb = boto3.resource('dynamodb', region_name=os.environ['REGION'])

def chunk_text(text, chunk_size=500, overlap=50):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = ' '.join(words[i:i+chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

def get_embedding(text):
    response = bedrock.invoke_model(
        modelId='amazon.titan-embed-text-v1',
        body=json.dumps({'inputText': text})
    )
    result = json.loads(response['body'].read())
    return result['embedding']

def cosine_similarity(a, b):
    dot = sum(x*y for x, y in zip(a, b))
    mag_a = sum(x**2 for x in a) ** 0.5
    mag_b = sum(x**2 for x in b) ** 0.5
    return dot / (mag_a * mag_b) if mag_a and mag_b else 0

def lambda_handler(event, context):
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = event['Records'][0]['s3']['object']['key']
    
    print(f"Processando: {key}")
    
    # Baixa o PDF do S3
    response = s3.get_object(Bucket=bucket, Key=key)
    pdf_bytes = response['Body'].read()
    
    # Extrai texto do PDF
    reader = PdfReader(BytesIO(pdf_bytes))
    full_text = ''
    for page in reader.pages:
        full_text += page.extract_text() + ' '
    
    print(f"Texto extraído: {len(full_text)} caracteres")
    
    # Divide em chunks
    chunks = chunk_text(full_text)
    print(f"Chunks gerados: {len(chunks)}")
    
    # Gera embeddings e salva no DynamoDB
    table = dynamodb.Table(os.environ['TABLE_NAME'])
    doc_name = key.replace('.pdf', '')
    
    for i, chunk in enumerate(chunks):
        embedding = get_embedding(chunk)
        
        table.put_item(Item={
            'conversation_id': f"doc#{doc_name}#chunk#{i}",
            'timestamp': str(i).zfill(5),
            'text': chunk,
            'embedding': json.dumps(embedding),
            'source': key
        })
    
    print(f"Embeddings salvos: {len(chunks)}")
    
    return {
        'statusCode': 200,
        'body': json.dumps(f'{len(chunks)} chunks processados de {key}')
    }