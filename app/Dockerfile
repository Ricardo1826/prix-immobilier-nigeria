FROM python:3.10-slim

# Bibliothèque système nécessaire à XGBoost
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
# Version CPU de XGBoost : même code, image plus légère
RUN sed -i 's/^xgboost==/xgboost-cpu==/' requirements.txt && pip install --no-cache-dir -r requirements.txt

COPY app.py predict.py model.joblib ./

EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501", "--browser.serverAddress=localhost", "--browser.gatherUsageStats=false"]