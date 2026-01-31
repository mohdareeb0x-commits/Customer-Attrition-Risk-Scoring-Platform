FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml ./

RUN pip install --no-cache-dir uv

RUN pip install --no-cache-dir .

COPY . . 

EXPOSE 8000

CMD ["uv", "run", "main.py"]