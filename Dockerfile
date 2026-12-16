FROM python:3.13-slim

WORKDIR /app

COPY . /app

ENV PORT=7860
ENV HOST=0.0.0.0
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

EXPOSE 7860

CMD ["python", "-B", "-m", "engineering.chatbot.web"]
