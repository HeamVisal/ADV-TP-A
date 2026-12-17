FROM python:3.11-slim

WORKDIR /app

# Git downloads the Spark-TTS code. libsndfile supports WAV files.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Use the same Spark-TTS version as the inference notebook.
RUN git clone https://github.com/SparkAudio/Spark-TTS.git /opt/Spark-TTS \
    && git -C /opt/Spark-TTS checkout 2f1ea9082400547242641f5271b6f941c9f439d1

ENV PYTHONPATH=/opt/Spark-TTS

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py speech.py index.html ./

EXPOSE 7860

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "7860"]