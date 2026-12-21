FROM python:3.11-slim

WORKDIR /app

# Installation des dependances Python
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copie du dashboard
COPY dashboard/ /app/dashboard/

# Repertoire des resultats MapReduce
RUN mkdir -p /app/results

ENV PYTHONUNBUFFERED=1
ENV RESULTS_DIR=/app/results

WORKDIR /app/dashboard

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]