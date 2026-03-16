import time
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# ─────────────────────────────────────────
# CONEXÃO
# ─────────────────────────────────────────

def conectar():
    """Aguarda o MongoDB iniciar e retorna o banco de dados."""
    print("\n🔌 Conectando ao MongoDB...")
    for tentativa in range(10):
        try:
            client = MongoClient("mongodb://mongodb:27017/", serverSelectionTimeoutMS=3000)
            client.admin.command("ping")
            db = client["loja_db"]
            print("✅ Conexão estabelecida com sucesso!\n")
            return db
        except ConnectionFailure:
            print(f"   Aguardando MongoDB... ({tentativa + 1}/10)")
            time.sleep(3)
    raise Exception("❌ Não foi possível conectar ao MongoDB.")


# ─────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────

def inserir_dados(db):
    print("=" * 50)
    print("📥 CREATE — Inserindo documentos")
    print("=" * 50)

    # Limpa coleções para reexecução limpa
    db.clientes.drop()
    db.produtos.drop()
    db.pedidos.drop()

    # Clientes
    clientes = [
        {
            "nome": "Ana Souza",
            "email": "ana@email.com",
            "endereco": {"cidade": "Porto Alegre", "estado": "RS"},
            "telefone": "(51) 99999-0001"
        },
        {
            "nome": "Bruno Lima",
            "email": "bruno@email.com",
            "endereco": {"cidade": "São Paulo", "estado": "SP"},
            "telefone": "(11) 98888-0002"
        },
        {
            "nome": "Carla Dias",
            "email": "carla@email.com",
            "endereco": {"cidade": "Curitiba", "estado": "PR"},
            "telefone": "(41) 97777-0003"
        },
    ]
    resultado = db.clientes.insert_many(clientes)
    print(f"✔ {len(resultado.inserted_ids)} clientes inseridos.")

    # Produtos — note que cada produto tem atributos diferentes (schema flexível)
    produtos = [
        {
            "nome": "Camiseta Básica",
            "categoria": "Vestuário",
            "preco": 49.90,
            "atributos": {"tamanho": "M", "cor": "azul", "material": "algodão"}
        },
        {
            "nome": "Notebook Dell",
            "categoria": "Eletrônicos",
            "preco": 3999.00,
            "atributos": {"processador": "Intel i5", "ram": "8GB", "armazenamento": "256GB SSD"}
        },
        {
            "nome": "Clean Code",
            "categoria": "Livros",
            "preco": 89.90,
            "atributos": {"autor": "Robert C. Martin", "isbn": "978-0132350884", "paginas": 431}
        },
    ]
    resultado = db.produtos.insert_many(produtos)
    ids_produtos = resultado.inserted_ids
    print(f"✔ {len(ids_produtos)} produtos inseridos.")

    # Pedidos — usa referências para clientes e embedding para itens do pedido
    id_ana = db.clientes.find_one({"nome": "Ana Souza"})["_id"]
    id_bruno = db.clientes.find_one({"nome": "Bruno Lima"})["_id"]

    pedidos = [
        {
            "cliente_id": id_ana,
            "status": "entregue",
            "total": 139.80,
            "itens": [
                {"produto_id": ids_produtos[0], "nome": "Camiseta Básica", "qtd": 2, "preco_unit": 49.90},
                {"produto_id": ids_produtos[2], "nome": "Clean Code",      "qtd": 1, "preco_unit": 89.90},
            ]
        },
        {
            "cliente_id": id_bruno,
            "status": "processando",
            "total": 3999.00,
            "itens": [
                {"produto_id": ids_produtos[1], "nome": "Notebook Dell", "qtd": 1, "preco_unit": 3999.00},
            ]
        },
    ]
    resultado = db.pedidos.insert_many(pedidos)
    print(f"✔ {len(resultado.inserted_ids)} pedidos inseridos.")


# ─────────────────────────────────────────
# READ
# ─────────────────────────────────────────

def consultar_dados(db):
    print("\n" + "=" * 50)
    print("🔍 READ — Consultando documentos")
    print("=" * 50)

    print("\n📋 Todos os clientes:")
    for c in db.clientes.find({}, {"_id": 0, "nome": 1, "email": 1, "endereco": 1}):
        print(f"   {c['nome']} | {c['email']} | {c['endereco']['cidade']}/{c['endereco']['estado']}")

    print("\n🏷️  Produtos com preço abaixo de R$ 100,00:")
    for p in db.produtos.find({"preco": {"$lt": 100}}, {"_id": 0, "nome": 1, "preco": 1}):
        print(f"   {p['nome']} — R$ {p['preco']:.2f}")

    print("\n📦 Pedidos com status 'entregue':")
    for p in db.pedidos.find({"status": "entregue"}):
        cliente = db.clientes.find_one({"_id": p["cliente_id"]})
        print(f"   Cliente: {cliente['nome']} | Total: R$ {p['total']:.2f} | Itens: {len(p['itens'])}")


# ─────────────────────────────────────────
# UPDATE
# ─────────────────────────────────────────

def atualizar_dados(db):
    print("\n" + "=" * 50)
    print("✏️  UPDATE — Atualizando documentos")
    print("=" * 50)

    # Atualiza telefone de um cliente
    resultado = db.clientes.update_one(
        {"email": "ana@email.com"},
        {"$set": {"telefone": "(51) 91111-9999"}}
    )
    print(f"✔ Telefone da Ana atualizado. Documentos modificados: {resultado.modified_count}")

    # Reajuste de preço: aumenta 10% nos eletrônicos
    resultado = db.produtos.update_many(
        {"categoria": "Eletrônicos"},
        {"$mul": {"preco": 1.10}}
    )
    print(f"✔ Preço dos eletrônicos reajustado em 10%. Documentos modificados: {resultado.modified_count}")

    # Confirma o reajuste
    notebook = db.produtos.find_one({"nome": "Notebook Dell"}, {"_id": 0, "nome": 1, "preco": 1})
    print(f"   Notebook Dell — novo preço: R$ {notebook['preco']:.2f}")

    # Atualiza status do pedido
    resultado = db.pedidos.update_one(
        {"status": "processando"},
        {"$set": {"status": "enviado"}}
    )
    print(f"✔ Status do pedido atualizado para 'enviado'. Documentos modificados: {resultado.modified_count}")


# ─────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────

def deletar_dados(db):
    print("\n" + "=" * 50)
    print("🗑️  DELETE — Removendo documentos")
    print("=" * 50)

    resultado = db.clientes.delete_one({"email": "carla@email.com"})
    print(f"✔ Cliente Carla removida. Documentos removidos: {resultado.deleted_count}")

    resultado = db.produtos.delete_many({"preco": {"$lt": 50}})
    print(f"✔ Produtos abaixo de R$ 50,00 removidos. Documentos removidos: {resultado.deleted_count}")


# ─────────────────────────────────────────
# RESUMO FINAL
# ─────────────────────────────────────────

def resumo(db):
    print("\n" + "=" * 50)
    print("📊 RESUMO FINAL — Contagem por coleção")
    print("=" * 50)
    print(f"   Clientes : {db.clientes.count_documents({})} documentos")
    print(f"   Produtos : {db.produtos.count_documents({})} documentos")
    print(f"   Pedidos  : {db.pedidos.count_documents({})} documentos")
    print("\n✅ Demonstração CRUD concluída com sucesso!")


# ─────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────

if __name__ == "__main__":
    db = conectar()
    inserir_dados(db)
    consultar_dados(db)
    atualizar_dados(db)
    deletar_dados(db)
    resumo(db)
