from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

import models  # noqa: F401  (registra os modelos no metadata)
from database import Base, SessionLocal, engine
from routers import descartes, horarios, login, pontos, regioes
from seguranca import proteger_escrita
from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION

Base.metadata.create_all(bind=engine)


def _migrar_colunas():
    """Bancos criados antes das colunas latitude/longitude ganham as colunas sem perder dados.

    (create_all só cria tabelas novas; ele não altera tabelas que já existem.)
    """
    inspetor = inspect(engine)
    if "pontos_descarte" not in inspetor.get_table_names():
        return
    existentes = {c["name"] for c in inspetor.get_columns("pontos_descarte")}
    with engine.begin() as conexao:
        for coluna in ("latitude", "longitude"):
            if coluna not in existentes:
                conexao.execute(text(f"ALTER TABLE pontos_descarte ADD COLUMN {coluna} FLOAT"))


_migrar_colunas()


# ----------------------------------------------------------------------------
# Dados iniciais (pesquisa da equipe: rede Programando o Futuro / PEVs DF)
# ----------------------------------------------------------------------------
REGIOES_INICIAIS = [
    "Plano Piloto",
    "Gama",
    "Planaltina",
    "Ceilândia",
    "Guará",
    "Águas Claras",
    "Taguatinga",
    "Sobradinho",
]

TIPOS_PADRAO = (
    "Informática (computadores, notebooks, monitores, impressoras), "
    "telefonia (celulares, carregadores), áudio e vídeo (televisores, som), "
    "eletroeletrônicos, baterias e cabos"
)
CONTATO_PADRAO = "(61) 3559-1111"
FONTE_PADRAO = "https://www.programandoofuturo.org.br/descartar/"

# (nome, endereço, região, latitude, longitude)
PONTOS_INICIAIS = [
    ("Centro Cultural Banco do Brasil (CCBB)", "Trecho 2, Asa Sul", "Plano Piloto", -15.7745, -47.8294),
    ("Shopping Conjunto Nacional", "SDN, lote único, s/n, Asa Norte", "Plano Piloto", -15.7916, -47.8829),
    ("Sesc 504 Sul", "CRS 504, Bloco A, s/n, Asa Sul", "Plano Piloto", -15.8058, -47.9012),
    ("Senado Federal – Senado Verde", "Praça dos Três Poderes, s/n", "Plano Piloto", -15.7997, -47.8641),
    ("Administração Regional do Gama", "Área Especial, s/n, Gama Leste", "Gama", -16.0175, -48.0598),
    ("Programando o Futuro – Sede", "QI 06, lote 20/80, Setor de Indústria, Gama Leste", "Gama", -16.0211, -48.0532),
    ("SESI/SENAI Gama", "Praça 2, Área Especial SENAI, 2, Setor Sul", "Gama", -16.0268, -48.0645),
    ("Universidade de Brasília – Campus Gama", "Setor Leste, Projeção A, Gama Leste", "Gama", -15.9896, -48.0444),
    ("Casas Bahia Planaltina", "Setor de Hotéis e Diversões, 07/08/09", "Planaltina", -15.6172, -47.6548),
    ("Laboratório Águas Emendadas", "Quadra 3, Conjunto D, lote 1, SRL, Vila Buritis", "Planaltina", -15.6234, -47.6612),
    ("Universidade de Brasília – Campus Planaltina", "Vila Nossa Senhora de Fátima", "Planaltina", -15.6009, -47.6584),
    ("Sesc Ceilândia Norte", "QNN 27, s/n, Ceilândia Norte", "Ceilândia", -15.8089, -48.1112),
    # O endereço é único no banco: o sufixo evita conflito com o Sesc (mesmo endereço).
    ("Edusesc Ceilândia Norte", "QNN 27, s/n, Ceilândia Norte (Edusesc)", "Ceilândia", -15.8095, -48.1120),
    ("Estação Ceilândia Sul – Metrô", "Setor N, QNN 16, Conjunto P", "Ceilândia", -15.8398, -48.1185),
    ("Sesc Guará", "QE 4, Área Especial A, s/n, Guará I", "Guará", -15.8145, -47.9812),
    ("Estação Guará – Metrô", "QE 22, Guará I", "Guará", -15.8264, -47.9821),
    ("Leroy Merlin", "SMAS, Trecho 1, Zona Industrial, Guará", "Guará", -15.8312, -47.9548),
    ("McDonald's (Instituto Levo)", "Rua das Pitangueiras, 16", "Águas Claras", -15.8361, -48.0265),
    ("Estação Águas Claras – Metrô", "Av. das Araucárias, 1835/2005", "Águas Claras", -15.8394, -48.0278),
    ("Estação Arniqueiras – Metrô", "Entre a Rua 9 e 11 Sul, Av. Parque Águas Claras", "Águas Claras", -15.8365, -48.0124),
    ("Águas Claras Shopping", "Av. das Castanheiras, s/n, lotes 200 e 280, loja 01", "Águas Claras", -15.8342, -48.0251),
]


def popular(db):
    """Cria regiões e pontos iniciais.

    Só roda quando o banco está sem regiões ou sem pontos (ex.: banco novo ou zerado na Render).
    Se a equipe já tiver pontos cadastrados, nada é recriado nem duplicado.
    """
    regioes_por_nome = {}
    for nome_regiao in REGIOES_INICIAIS:
        existente = db.query(models.Regiao).filter(models.Regiao.nome == nome_regiao).first()
        if not existente:
            existente = models.Regiao(nome=nome_regiao)
            db.add(existente)
            db.flush()
        regioes_por_nome[nome_regiao] = existente

    if db.query(models.PontoDescarte).count() == 0:
        for nome, endereco, regiao, latitude, longitude in PONTOS_INICIAIS:
            db.add(
                models.PontoDescarte(
                    nome=nome,
                    endereco=endereco,
                    tipos_aceitos=TIPOS_PADRAO,
                    contato=CONTATO_PADRAO,
                    fonte=FONTE_PADRAO,
                    latitude=latitude,
                    longitude=longitude,
                    regiao_id=regioes_por_nome[regiao].id,
                )
            )

    db.commit()


def _carga_inicial():
    db = SessionLocal()
    try:
        sem_regioes = db.query(models.Regiao).count() == 0
        sem_pontos = db.query(models.PontoDescarte).count() == 0
        if sem_regioes or sem_pontos:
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

# Com AUTH_OBRIGATORIA=true, POST/PUT/DELETE exigem login. GET segue livre.
# pontos.py e horarios.py já protegem as próprias rotas de escrita; aqui só falta regioes.
app.include_router(horarios.router)
app.include_router(pontos.router)
app.include_router(regioes.router, dependencies=[Depends(proteger_escrita)])

app.include_router(login.router)
app.include_router(descartes.router)


@app.get("/", tags=["Raiz"], summary="Status da API")
def raiz():
    return {"mensagem": "Descarte Consciente API no ar! Acesse /docs para a documentação."}

# from fastapi import Depends, FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy import inspect, text

# import models  # noqa: F401  (registra os modelos no metadata)
# from database import Base, SessionLocal, engine
# from routers import descartes, horarios, login, pontos, regioes
# from seguranca import proteger_escrita
# from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION

# Base.metadata.create_all(bind=engine)


# def _migrar_colunas():
#     """Bancos criados antes das colunas latitude/longitude ganham as colunas sem perder dados.

#     (create_all só cria tabelas novas; ele não altera tabelas que já existem.)
#     """
#     inspetor = inspect(engine)
#     if "pontos_descarte" not in inspetor.get_table_names():
#         return
#     existentes = {c["name"] for c in inspetor.get_columns("pontos_descarte")}
#     with engine.begin() as conexao:
#         for coluna in ("latitude", "longitude"):
#             if coluna not in existentes:
#                 conexao.execute(text(f"ALTER TABLE pontos_descarte ADD COLUMN {coluna} FLOAT"))


# _migrar_colunas()


# # ----------------------------------------------------------------------------
# # Dados iniciais (pesquisa da equipe: rede Programando o Futuro / PEVs DF)
# # ----------------------------------------------------------------------------
# REGIOES_INICIAIS = [
#     "Plano Piloto",
#     "Gama",
#     "Planaltina",
#     "Ceilândia",
#     "Guará",
#     "Águas Claras",
#     "Taguatinga",
#     "Sobradinho",
# ]

# TIPOS_PADRAO = (
#     "Informática (computadores, notebooks, monitores, impressoras), "
#     "telefonia (celulares, carregadores), áudio e vídeo (televisores, som), "
#     "eletroeletrônicos, baterias e cabos"
# )
# CONTATO_PADRAO = "(61) 3559-1111"
# FONTE_PADRAO = "https://www.programandoofuturo.org.br/descartar/"

# # (nome, endereço, região, latitude, longitude)
# PONTOS_INICIAIS = [
#     ("Centro Cultural Banco do Brasil (CCBB)", "Trecho 2, Asa Sul", "Plano Piloto", -15.7745, -47.8294),
#     ("Shopping Conjunto Nacional", "SDN, lote único, s/n, Asa Norte", "Plano Piloto", -15.7916, -47.8829),
#     ("Sesc 504 Sul", "CRS 504, Bloco A, s/n, Asa Sul", "Plano Piloto", -15.8058, -47.9012),
#     ("Senado Federal – Senado Verde", "Praça dos Três Poderes, s/n", "Plano Piloto", -15.7997, -47.8641),
#     ("Administração Regional do Gama", "Área Especial, s/n, Gama Leste", "Gama", -16.0175, -48.0598),
#     ("Programando o Futuro – Sede", "QI 06, lote 20/80, Setor de Indústria, Gama Leste", "Gama", -16.0211, -48.0532),
#     ("SESI/SENAI Gama", "Praça 2, Área Especial SENAI, 2, Setor Sul", "Gama", -16.0268, -48.0645),
#     ("Universidade de Brasília – Campus Gama", "Setor Leste, Projeção A, Gama Leste", "Gama", -15.9896, -48.0444),
#     ("Casas Bahia Planaltina", "Setor de Hotéis e Diversões, 07/08/09", "Planaltina", -15.6172, -47.6548),
#     ("Laboratório Águas Emendadas", "Quadra 3, Conjunto D, lote 1, SRL, Vila Buritis", "Planaltina", -15.6234, -47.6612),
#     ("Universidade de Brasília – Campus Planaltina", "Vila Nossa Senhora de Fátima", "Planaltina", -15.6009, -47.6584),
#     ("Sesc Ceilândia Norte", "QNN 27, s/n, Ceilândia Norte", "Ceilândia", -15.8089, -48.1112),
#     # O endereço é único no banco: o sufixo evita conflito com o Sesc (mesmo endereço).
#     ("Edusesc Ceilândia Norte", "QNN 27, s/n, Ceilândia Norte (Edusesc)", "Ceilândia", -15.8095, -48.1120),
#     ("Estação Ceilândia Sul – Metrô", "Setor N, QNN 16, Conjunto P", "Ceilândia", -15.8398, -48.1185),
#     ("Sesc Guará", "QE 4, Área Especial A, s/n, Guará I", "Guará", -15.8145, -47.9812),
#     ("Estação Guará – Metrô", "QE 22, Guará I", "Guará", -15.8264, -47.9821),
#     ("Leroy Merlin", "SMAS, Trecho 1, Zona Industrial, Guará", "Guará", -15.8312, -47.9548),
#     ("McDonald's (Instituto Levo)", "Rua das Pitangueiras, 16", "Águas Claras", -15.8361, -48.0265),
#     ("Estação Águas Claras – Metrô", "Av. das Araucárias, 1835/2005", "Águas Claras", -15.8394, -48.0278),
#     ("Estação Arniqueiras – Metrô", "Entre a Rua 9 e 11 Sul, Av. Parque Águas Claras", "Águas Claras", -15.8365, -48.0124),
#     ("Águas Claras Shopping", "Av. das Castanheiras, s/n, lotes 200 e 280, loja 01", "Águas Claras", -15.8342, -48.0251),
# ]


# def popular(db):
#     """Cria regiões e pontos iniciais.

#     Só roda quando o banco está sem regiões ou sem pontos (ex.: banco novo ou zerado na Render).
#     Se a equipe já tiver pontos cadastrados, nada é recriado nem duplicado.
#     """
#     regioes_por_nome = {}
#     for nome_regiao in REGIOES_INICIAIS:
#         existente = db.query(models.Regiao).filter(models.Regiao.nome == nome_regiao).first()
#         if not existente:
#             existente = models.Regiao(nome=nome_regiao)
#             db.add(existente)
#             db.flush()
#         regioes_por_nome[nome_regiao] = existente

#     if db.query(models.PontoDescarte).count() == 0:
#         for nome, endereco, regiao, latitude, longitude in PONTOS_INICIAIS:
#             db.add(
#                 models.PontoDescarte(
#                     nome=nome,
#                     endereco=endereco,
#                     tipos_aceitos=TIPOS_PADRAO,
#                     contato=CONTATO_PADRAO,
#                     fonte=FONTE_PADRAO,
#                     latitude=latitude,
#                     longitude=longitude,
#                     regiao_id=regioes_por_nome[regiao].id,
#                 )
#             )

#     db.commit()


# def _carga_inicial():
#     db = SessionLocal()
#     try:
#         sem_regioes = db.query(models.Regiao).count() == 0
#         sem_pontos = db.query(models.PontoDescarte).count() == 0
#         if sem_regioes or sem_pontos:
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

# # Com AUTH_OBRIGATORIA=true, POST/PUT/DELETE exigem login. GET segue livre.
# # pontos.py e horarios.py já protegem as próprias rotas de escrita; aqui só falta regioes.
# app.include_router(horarios.router)
# app.include_router(pontos.router)
# app.include_router(regioes.router, dependencies=[Depends(proteger_escrita)])

# app.include_router(login.router)
# app.include_router(descartes.router)


# @app.get("/", tags=["Raiz"], summary="Status da API")
# def raiz():
#     return {"mensagem": "Descarte Consciente API no ar! Acesse /docs para a documentação."}


# from fastapi import Depends, FastAPI
# from fastapi.middleware.cors import CORSMiddleware

# import models  # noqa: F401  (registra os modelos no metadata)
# from database import Base, SessionLocal, engine
# from routers import descartes, horarios, login, pontos, regioes
# from seguranca import proteger_escrita
# from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION

# Base.metadata.create_all(bind=engine)


# def popular(db):
#     """Popula regiões e pontos iniciais quando o banco estiver vazio."""
#     regioes_iniciais = [
#         "Plano Piloto",
#         "Taguatinga",
#         "Ceilândia",
#         "Águas Claras",
#         "Sobradinho",
#     ]

#     regioes_por_nome = {}
#     for nome_regiao in regioes_iniciais:
#         existente = db.query(models.Regiao).filter(models.Regiao.nome == nome_regiao).first()
#         if not existente:
#             nova_regiao = models.Regiao(nome=nome_regiao)
#             db.add(nova_regiao)
#             db.flush()
#             regioes_por_nome[nome_regiao] = nova_regiao
#         else:
#             regioes_por_nome[nome_regiao] = existente

#     # Substitua e complete com os 15+ pontos reais confirmados na pesquisa da equipe
#     # (o documento proíbe dados inventados ou pontos de exemplo fictícios).
#     pontos_iniciais = []

#     for dados_ponto in pontos_iniciais:
#         db.add(models.PontoDescarte(**dados_ponto))

#     db.commit()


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
