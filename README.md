# Projeto CRUD com MongoDB e Python

Este projeto foi desenvolvido para a cadeira de Sistemas de Gerencia de Banco de Dados.

## Alunos

- Enzo Rigon Porto
- Paulo Dalsoto

## Descricao

A aplicacao demonstra operacoes CRUD (Create, Read, Update e Delete) utilizando:

- Python
- MongoDB
- Docker e Docker Compose

O script principal executa uma demonstracao completa sobre as colecoes:

- clientes
- produtos
- pedidos

## Estrutura do Projeto

- docker-compose.yml: orquestracao dos servicos
- app/crud.py: script principal com operacoes CRUD
- app/Dockerfile: configuracao da imagem da aplicacao
- app/requirements.txt: dependencias Python

## Como executar

1. Na raiz do projeto, subir os containers:

~~~bash
docker compose up --build
~~~

2. A aplicacao Python executa automaticamente e imprime no terminal:

- conexao ao MongoDB
- insercao de dados
- consultas
- atualizacoes
- remocoes
- resumo final

## Observacoes

- O servico MongoDB usa o banco loja_db.
- O volume nomeado mongo_data e usado para persistencia dos dados.
