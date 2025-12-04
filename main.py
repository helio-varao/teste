import os
import boto3
import psycopg2
from flask import Flask
from botocore.client import Config

app = Flask(__name__)

@app.route('/')
def home():
    status_msg = "<h1>Teste de Conectividade (Infra Existente)</h1>"
    
    # --- TESTE 1: Conexão com SEU Banco Postgres Existente ---
    try:
        # Pega a URL de conexão inteira que o Coolify fornece
        db_url = os.environ.get('DATABASE_URL')
        
        if not db_url:
            return status_msg + "<p style='color:red'>ERRO: Variável DATABASE_URL não encontrada.</p>"

        conn = psycopg2.connect(db_url)
        cur = conn.cursor()
        cur.execute("SELECT version();")
        db_version = cur.fetchone()
        conn.close()
        status_msg += f"<p style='color:green'>✅ <b>Postgres:</b> Conectado com sucesso! <br>Versão: {db_version[0]}</p>"
    except Exception as e:
        status_msg += f"<p style='color:red'>❌ <b>Postgres:</b> Falha. Erro: {str(e)}</p>"

    # --- TESTE 2: Conexão com SEU MinIO Existente ---
    try:
        minio_endpoint = os.environ.get('MINIO_ENDPOINT')
        minio_access = os.environ.get('MINIO_ACCESS_KEY')
        minio_secret = os.environ.get('MINIO_SECRET_KEY')
        bucket_name = os.environ.get('MINIO_BUCKET')

        s3 = boto3.client('s3',
            endpoint_url=minio_endpoint,
            aws_access_key_id=minio_access,
            aws_secret_access_key=minio_secret,
            config=Config(signature_version='s3v4'),
            region_name='us-east-1'
        )
        
        # Tenta listar objetos no bucket
        s3.list_objects_v2(Bucket=bucket_name)
        status_msg += f"<p style='color:green'>✅ <b>MinIO:</b> Conectado ao bucket '{bucket_name}' com sucesso!</p>"
    except Exception as e:
        status_msg += f"<p style='color:red'>❌ <b>MinIO:</b> Falha. Erro: {str(e)}</p>"

    return status_msg

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)