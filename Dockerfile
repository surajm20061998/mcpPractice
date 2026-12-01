FROM python:3.13-slim 

WORKDIR /app

RUN pip install --no-cache-dir "mcp>=1.12,<2"

COPY lab08_server.py .

EXPOSE 8000

CMD ["python", "lab08_server.py"]