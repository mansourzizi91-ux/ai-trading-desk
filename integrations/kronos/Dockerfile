FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends git libgomp1 && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 app
USER app
ENV HOME=/home/app PATH=/home/app/.local/bin:$PATH KRONOS_DIR=/home/app/Kronos KRONOS_DEVICE=cpu
WORKDIR /home/app
RUN git clone --depth 1 https://github.com/shiyu-coder/Kronos.git && pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir -r Kronos/requirements.txt
WORKDIR /home/app/dashboard
COPY --chown=app:app . .
RUN pip install --no-cache-dir -r dashboard-requirements.txt
EXPOSE 7860
CMD ["streamlit","run","dashboard.py","--server.address=0.0.0.0","--server.port=7860","--server.maxUploadSize=10"]
