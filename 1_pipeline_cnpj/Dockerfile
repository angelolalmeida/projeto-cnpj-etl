FROM python:3.12.3-slim

# 1. Definir o Workdir para /app
WORKDIR /app

# 2. Copia o requirements.txt da nossa maquina para o /app dentor do container
# (O "." significa "copie para o WORKDIR atual")
COPY requirements.txt .

# 3. Instale as depdendências
RUN pip install -r requirements.txt

# Copia a pasta do código para dentro do container
COPY /scr . 
