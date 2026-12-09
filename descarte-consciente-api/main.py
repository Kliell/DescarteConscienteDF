from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models  # noqa: F401  (registra os modelos no metadata)
from database import Base, SessionLocal, engine
from routers import descartes, horarios, login, pontos, regioes
from seguranca import proteger_escrita
from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION

Base.metadata.create_all(bind=engine)


def popular(db):
    """Popula regiões e pontos iniciais quando o banco estiver vazio."""
    regioes_iniciais = [
        "Plano Piloto",
        "Taguatinga",
        "Ceilândia",
        "Águas Claras",
        "Sobradinho",
    ]

    regioes_por_nome = {}
    for nome_regiao in regioes_iniciais:
        existente = db.query(models.Regiao).filter(models.Regiao.nome == nome_regiao).first()
        if not existente:
            nova_regiao = models.Regiao(nome=nome_regiao)
            db.add(nova_regiao)
            db.flush()
            regioes_por_nome[nome_regiao] = nova_regiao
        else:
            regioes_por_nome[nome_regiao] = existente

    # Substitua e complete com os 15+ pontos reais confirmados na pesquisa da equipe
    # (o documento proíbe dados inventados ou pontos de exemplo fictícios).
    pontos_iniciais = []

    for dados_ponto in pontos_iniciais:
        db.add(models.PontoDescarte(**dados_ponto))

    db.commit()


def _carga_inicial():
    """Banco novo (ou zerado, como na Render)? Carrega regiões e pontos reais."""
    db = SessionLocal()
    try:
        if db.query(models.Regiao).count() == 0:
            popular(db)
    finally:
        db.close()


_carga_inicial()

app = FastAPI(
    title=TITLE,
    description=DESCRIPTION,
    version=VERSION,
    openapi_tags=TAGS_METADATA,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Com AUTH_OBRIGATORIA=true, POST/PUT/DELETE destas rotas exigem login. GET segue livre.
_protegido = [Depends(proteger_escrita)]
app.include_router(horarios.router, dependencies=_protegido)
app.include_router(regioes.router, dependencies=_protegido)
app.include_router(pontos.router, dependencies=_protegido)

app.include_router(login.router)
app.include_router(descartes.router)


@app.get("/", tags=["Raiz"], summary="Status da API")
def raiz():
    return {"mensagem": "Descarte Consciente API no ar! Acesse /docs para a documentação."}

# from fastapi import Depends, FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# import models  # noqa: F401  (registra os modelos no metadata)
# from database import Base, SessionLocal, engine
# from popular_banco import popular
# from routers import descartes, horarios, login, pontos, regioes
# from seguranca import proteger_escrita
# from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION

# Base.metadata.create_all(bind=engine)


# def _carga_inicial():
#     """Banco novo (ou zerado, como na Render)? Carrega regiões e pontos reais."""
#     db = SessionLocal()
#     try:
#         if db.query(models.Regiao).count() == 0:
#             popular(db)
#     finally:
#         db.close()


# _carga_inicial()

# app = FastAPI(
#     title=TITLE,
#     description=DESCRIPTION,
#     version=VERSION,
#     openapi_tags=TAGS_METADATA,
# )

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Com AUTH_OBRIGATORIA=true, POST/PUT/DELETE destas rotas exigem login. GET segue livre.
# _protegido = [Depends(proteger_escrita)]
# app.include_router(horarios.router, dependencies=_protegido)
# app.include_router(regioes.router, dependencies=_protegido)
# app.include_router(pontos.router, dependencies=_protegido)

# app.include_router(login.router)
# app.include_router(descartes.router)


# @app.get("/", tags=["Raiz"], summary="Status da API")
# def raiz():
#     return {"mensagem": "Descarte Consciente API no ar! Acesse /docs para a documentação."}

# from fastapi import FastAPI

# import models  # noqa: F401  (registra os modelos no metadata)
# from database import Base, engine
# from routers import horarios, regioes, pontos
# from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION
# from fastapi.middleware.cors import CORSMiddleware

# Base.metadata.create_all(bind=engine)

# app = FastAPI(
#     title=TITLE,
#     description=DESCRIPTION,
#     version=VERSION,
#     openapi_tags=TAGS_METADATA,
# )

# app.add_middleware(
#     CORSMiddleware, 
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# app.include_router(horarios.router)
# app.include_router(regioes.router)
# app.include_router(pontos.router)


# @app.get("/", tags=["Raiz"], summary="Status da API")
# def raiz():
#     return {"mensagem": "Descarte Consciente API no ar! Acesse /docs para a documentação."}