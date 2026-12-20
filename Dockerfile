FROM python:3.13-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY application.py .
COPY src ./src
COPY templates ./templates
COPY artifacts/model.pkl artifacts/preprocessor.pkl ./artifacts/

EXPOSE 5000
CMD ["python", "application.py"]