import os
import pandas as pd
import time
from sqlalchemy import create_engine


def connect_to_db(db_url, retries=5, delay=5):
    """ Tenta conectar ao banco de dados com multiplas tentativas """
    for i in range(retries):
        try:
            # Tenta criar a engine
            engine = create_engine(db_url)
            with engine.connect():
                print("✅ Conexão com o banco de dados estabelecida com sucesso!")
                return engine
        except Exception as e:
            print(f"⚠️ Tentativa {i+1} falhou. Erro: {e}")
            print(f"Aguardando {delay} segundos antes de tentar novamente...")
            time.sleep(delay)

    print("❌ Não foi possível conectar ao banco de dados após várias tentativas.")
    return None

def main():
    # Lendo as variaveis do ambiente
    POSTGRES_USER = os.getenv('POSTGRES_USER')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')
    POSTGRES_DB = os.getenv('POSTGRES_DB')
    POSTGRES_HOST = os.getenv('POSTGRES_HOST')
    DATABASE_URL = f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}/{POSTGRES_DB}"

    # Conectando com o banco de dados:
    print("Iniciando conexão com o banco de dados...")
    engine = connect_to_db(DATABASE_URL)

    if engine is None:
        print("Encerrando o script.")
        return

    colunas_empresas = [
        'cnpj_basico',
        'razao_social',
        'natureza_juridica',
        'qualificacao_responsavel',
        'capital_social',
        'porte_empresa',
        'ente_federativo_responsavel'
    ]

    url_empresas = 'https://arquivos.receitafederal.gov.br/dados/cnpj/dados_abertos_cnpj/2025-10/Empresas0.zip'
    print(f"Baixando empresas e lendo arquivo de dados de: {url_empresas}")

    chunk_count = 0

    try:        
        iterador_empresas = pd.read_csv(
            url_empresas,
            sep=';',
            header=None,
            names=colunas_empresas,
            encoding='latin-1',
            compression='zip',
            chunksize=100000)
        print("Dados lidos com sucesso.")       
    except Exception as e:
        print(f"❌ Erro ao ler o arquivo CSV: {e}")
        return

    print("Carregando os dados para o banco de dados SQL na tabela empresas...")
    try:
        for chunk in iterador_empresas:
            if chunk_count == 0:
                acao_sql = 'replace'
            else:
                acao_sql = 'append'
            chunk_count = chunk_count + 1
            chunk.to_sql(
                name='empresas',
                con=engine,
                if_exists=acao_sql,
                index=False
            )
            print("🚀 Dados carregados com sucesso no Postgres!")
    except Exception as e:
        print(f"❌ Erro ao carregar dados no banco: {e}")


if __name__ == "__main__":
    main()
