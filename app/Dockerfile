FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt --quiet

CMD ["python", "crud.py"]