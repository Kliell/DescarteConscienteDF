from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload, selectinload

from database import get_db
from models import PontoDescarte, Regiao
from schemas import (
    PontoDescarteCreate,
    PontoDescarteDetalhe,
    PontoDescarteResponse,
    PontoDescarteUpdate,
)
from seguranca import proteger_escrita

router = APIRouter()


@router.get(
    "/pontos",
    response_model=List[PontoDescarteDetalhe],
    tags=["Pontos De Descarte"],
)
def listar_pontos(
    regiao_id: Optional[int] = Query(None, description="Filtra pelo ID da região"),
    tipo: Optional[str] = Query(
        None, description="Filtra pelo tipo de resíduo aceito (ex.: celulares)"
    ),
    db: Session = Depends(get_db),
):
    # Já devolve região e horários para o front montar a lista numa chamada só.
    query = db.query(PontoDescarte).options(
        joinedload(PontoDescarte.regiao),
        selectinload(PontoDescarte.horarios),
    )

    if regiao_id is not None:
        query = query.filter(PontoDescarte.regiao_id == regiao_id)

    if tipo is not None and tipo.strip():
        query = query.filter(PontoDescarte.tipos_aceitos.ilike(f"%{tipo.strip()}%"))

    return query.order_by(PontoDescarte.nome).all()


@router.get(
    "/pontos/{ponto_id}",
    response_model=PontoDescarteDetalhe,
    tags=["Pontos De Descarte"],
)
def buscar_ponto(ponto_id: int, db: Session = Depends(get_db)):
    ponto = (
        db.query(PontoDescarte)
        .options(joinedload(PontoDescarte.regiao), selectinload(PontoDescarte.horarios))
        .filter(PontoDescarte.id == ponto_id)
        .first()
    )
    if not ponto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ponto de descarte não encontrado.",
        )
    return ponto


@router.post(
    "/pontos",
    response_model=PontoDescarteResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Pontos De Descarte"],
    dependencies=[Depends(proteger_escrita)],
)
def criar_ponto(dados: PontoDescarteCreate, db: Session = Depends(get_db)):
    if not db.query(Regiao).filter(Regiao.id == dados.regiao_id).first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Região informada não existe.",
        )

    if db.query(PontoDescarte).filter(PontoDescarte.nome == dados.nome).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um ponto de descarte com esse nome.",
        )

    if db.query(PontoDescarte).filter(PontoDescarte.endereco == dados.endereco).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um ponto de descarte com esse endereço.",
        )

    ponto = PontoDescarte(
        nome=dados.nome,
        endereco=dados.endereco,
        tipos_aceitos=dados.tipos_aceitos,
        contato=dados.contato,
        fonte=dados.fonte,
        latitude=dados.latitude,
        longitude=dados.longitude,
        regiao_id=dados.regiao_id,
    )
    db.add(ponto)
    db.commit()
    db.refresh(ponto)
    return ponto


@router.put(
    "/pontos/{ponto_id}",
    response_model=PontoDescarteResponse,
    tags=["Pontos De Descarte"],
    dependencies=[Depends(proteger_escrita)],
)
def editar_ponto(
    ponto_id: int, dados: PontoDescarteUpdate, db: Session = Depends(get_db)
):
    ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
    if not ponto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ponto de descarte não encontrado.",
        )

    if dados.regiao_id is not None:
        if not db.query(Regiao).filter(Regiao.id == dados.regiao_id).first():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Região informada não existe.",
            )
        ponto.regiao_id = dados.regiao_id

    if dados.nome is not None:
        duplicado = (
            db.query(PontoDescarte)
            .filter(PontoDescarte.nome == dados.nome, PontoDescarte.id != ponto_id)
            .first()
        )
        if duplicado:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um ponto de descarte com esse nome.",
            )
        ponto.nome = dados.nome

    if dados.endereco is not None:
        duplicado = (
            db.query(PontoDescarte)
            .filter(
                PontoDescarte.endereco == dados.endereco,
                PontoDescarte.id != ponto_id,
            )
            .first()
        )
        if duplicado:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe um ponto de descarte com esse endereço.",
            )
        ponto.endereco = dados.endereco

    if dados.tipos_aceitos is not None:
        ponto.tipos_aceitos = dados.tipos_aceitos

    if dados.contato is not None:
        ponto.contato = dados.contato

    if dados.fonte is not None:
        ponto.fonte = dados.fonte

    if dados.latitude is not None:
        ponto.latitude = dados.latitude

    if dados.longitude is not None:
        ponto.longitude = dados.longitude

    db.commit()
    db.refresh(ponto)
    return ponto


@router.delete(
    "/pontos/{ponto_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Pontos De Descarte"],
    dependencies=[Depends(proteger_escrita)],
)
def excluir_ponto(ponto_id: int, db: Session = Depends(get_db)):
    ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
    if not ponto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ponto de descarte não encontrado.",
        )

    db.delete(ponto)
    db.commit()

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


# from typing import List, Optional

# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from sqlalchemy.orm import Session, joinedload, selectinload

# from database import get_db
# from models import PontoDescarte, Regiao
# from schemas import (
#     PontoDescarteCreate,
#     PontoDescarteDetalhe,
#     PontoDescarteResponse,
#     PontoDescarteUpdate,
# )
# from seguranca import proteger_escrita

# router = APIRouter()


# @router.get(
#     "/pontos",
#     response_model=List[PontoDescarteDetalhe],
#     tags=["Pontos De Descarte"],
# )
# def listar_pontos(
#     regiao_id: Optional[int] = Query(None, description="Filtra pelo ID da região"),
#     tipo: Optional[str] = Query(
#         None, description="Filtra pelo tipo de resíduo aceito (ex.: celulares)"
#     ),
#     db: Session = Depends(get_db),
# ):
#     # Já devolve região e horários para o front montar a lista numa chamada só.
#     query = db.query(PontoDescarte).options(
#         joinedload(PontoDescarte.regiao),
#         selectinload(PontoDescarte.horarios),
#     )

#     if regiao_id is not None:
#         query = query.filter(PontoDescarte.regiao_id == regiao_id)

#     if tipo is not None and tipo.strip():
#         query = query.filter(PontoDescarte.tipos_aceitos.ilike(f"%{tipo.strip()}%"))

#     return query.order_by(PontoDescarte.nome).all()


# @router.get(
#     "/pontos/{ponto_id}",
#     response_model=PontoDescarteDetalhe,
#     tags=["Pontos De Descarte"],
# )
# def buscar_ponto(ponto_id: int, db: Session = Depends(get_db)):
#     ponto = (
#         db.query(PontoDescarte)
#         .options(joinedload(PontoDescarte.regiao), selectinload(PontoDescarte.horarios))
#         .filter(PontoDescarte.id == ponto_id)
#         .first()
#     )
#     if not ponto:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Ponto de descarte não encontrado.",
#         )
#     return ponto


# @router.post(
#     "/pontos",
#     response_model=PontoDescarteResponse,
#     status_code=status.HTTP_201_CREATED,
#     tags=["Pontos De Descarte"],
#     dependencies=[Depends(proteger_escrita)],
# )
# def criar_ponto(dados: PontoDescarteCreate, db: Session = Depends(get_db)):
#     if not db.query(Regiao).filter(Regiao.id == dados.regiao_id).first():
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Região informada não existe.",
#         )

#     if db.query(PontoDescarte).filter(PontoDescarte.nome == dados.nome).first():
#         raise HTTPException(
#             status_code=status.HTTP_409_CONFLICT,
#             detail="Já existe um ponto de descarte com esse nome.",
#         )

#     if db.query(PontoDescarte).filter(PontoDescarte.endereco == dados.endereco).first():
#         raise HTTPException(
#             status_code=status.HTTP_409_CONFLICT,
#             detail="Já existe um ponto de descarte com esse endereço.",
#         )

#     ponto = PontoDescarte(
#         nome=dados.nome,
#         endereco=dados.endereco,
#         tipos_aceitos=dados.tipos_aceitos,
#         contato=dados.contato,
#         fonte=dados.fonte,
#         latitude=dados.latitude,
#         longitude=dados.longitude,
#         regiao_id=dados.regiao_id,
#     )
#     db.add(ponto)
#     db.commit()
#     db.refresh(ponto)
#     return ponto


# @router.put(
#     "/pontos/{ponto_id}",
#     response_model=PontoDescarteResponse,
#     tags=["Pontos De Descarte"],
#     dependencies=[Depends(proteger_escrita)],
# )
# def editar_ponto(
#     ponto_id: int, dados: PontoDescarteUpdate, db: Session = Depends(get_db)
# ):
#     ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
#     if not ponto:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Ponto de descarte não encontrado.",
#         )

#     if dados.regiao_id is not None:
#         if not db.query(Regiao).filter(Regiao.id == dados.regiao_id).first():
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Região informada não existe.",
#             )
#         ponto.regiao_id = dados.regiao_id

#     if dados.nome is not None:
#         duplicado = (
#             db.query(PontoDescarte)
#             .filter(PontoDescarte.nome == dados.nome, PontoDescarte.id != ponto_id)
#             .first()
#         )
#         if duplicado:
#             raise HTTPException(
#                 status_code=status.HTTP_409_CONFLICT,
#                 detail="Já existe um ponto de descarte com esse nome.",
#             )
#         ponto.nome = dados.nome

#     if dados.endereco is not None:
#         duplicado = (
#             db.query(PontoDescarte)
#             .filter(
#                 PontoDescarte.endereco == dados.endereco,
#                 PontoDescarte.id != ponto_id,
#             )
#             .first()
#         )
#         if duplicado:
#             raise HTTPException(
#                 status_code=status.HTTP_409_CONFLICT,
#                 detail="Já existe um ponto de descarte com esse endereço.",
#             )
#         ponto.endereco = dados.endereco

#     if dados.tipos_aceitos is not None:
#         ponto.tipos_aceitos = dados.tipos_aceitos

#     if dados.contato is not None:
#         ponto.contato = dados.contato

#     if dados.fonte is not None:
#         ponto.fonte = dados.fonte

#     if dados.latitude is not None:
#         ponto.latitude = dados.latitude

#     if dados.longitude is not None:
#         ponto.longitude = dados.longitude

#     db.commit()
#     db.refresh(ponto)
#     return ponto


# @router.delete(
#     "/pontos/{ponto_id}",
#     status_code=status.HTTP_204_NO_CONTENT,
#     tags=["Pontos De Descarte"],
#     dependencies=[Depends(proteger_escrita)],
# )
# def excluir_ponto(ponto_id: int, db: Session = Depends(get_db)):
#     ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
#     if not ponto:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Ponto de descarte não encontrado.",
#         )

#     db.delete(ponto)
#     db.commit()


# from typing import List, Optional

# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from sqlalchemy.orm import Session, joinedload, selectinload

# from database import get_db
# from models import PontoDescarte, Regiao
# from schemas import (
#     PontoDescarteCreate,
#     PontoDescarteDetalhe,
#     PontoDescarteResponse,
#     PontoDescarteUpdate,
# )
# from seguranca import proteger_escrita

# router = APIRouter()


# @router.get(
#     "/pontos",
#     response_model=List[PontoDescarteDetalhe],
#     tags=["Pontos De Descarte"],
# )
# def listar_pontos(
#     regiao_id: Optional[int] = Query(None, description="Filtra pelo ID da região"),
#     tipo: Optional[str] = Query(
#         None, description="Filtra pelo tipo de resíduo aceito (ex.: pilhas)"
#     ),
#     db: Session = Depends(get_db),
# ):
#     # Já devolve região e horários para o front montar a lista numa chamada só.
#     query = db.query(PontoDescarte).options(
#         joinedload(PontoDescarte.regiao),
#         selectinload(PontoDescarte.horarios),
#     )

#     if regiao_id is not None:
#         query = query.filter(PontoDescarte.regiao_id == regiao_id)

#     if tipo is not None and tipo.strip():
#         query = query.filter(PontoDescarte.tipos_aceitos.ilike(f"%{tipo.strip()}%"))

#     return query.order_by(PontoDescarte.nome).all()


# @router.get(
#     "/pontos/{ponto_id}",
#     response_model=PontoDescarteDetalhe,
#     tags=["Pontos De Descarte"],
# )
# def buscar_ponto(ponto_id: int, db: Session = Depends(get_db)):
#     ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
#     if not ponto:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Ponto de descarte não encontrado.",
#         )
#     return ponto


# @router.post(
#     "/pontos",
#     response_model=PontoDescarteResponse,
#     status_code=status.HTTP_201_CREATED,
#     tags=["Pontos De Descarte"],
#     dependencies=[Depends(proteger_escrita)],
# )
# def criar_ponto(dados: PontoDescarteCreate, db: Session = Depends(get_db)):
#     if not db.query(Regiao).filter(Regiao.id == dados.regiao_id).first():
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Região informada não existe.",
#         )

#     if db.query(PontoDescarte).filter(PontoDescarte.nome == dados.nome).first():
#         raise HTTPException(
#             status_code=status.HTTP_409_CONFLICT,
#             detail="Já existe um ponto de descarte com esse nome.",
#         )

#     if db.query(PontoDescarte).filter(PontoDescarte.endereco == dados.endereco).first():
#         raise HTTPException(
#             status_code=status.HTTP_409_CONFLICT,
#             detail="Já existe um ponto de descarte com esse endereço.",
#         )

#     ponto = PontoDescarte(
#         nome=dados.nome,
#         endereco=dados.endereco,
#         tipos_aceitos=dados.tipos_aceitos,
#         contato=dados.contato,
#         fonte=dados.fonte,
#         regiao_id=dados.regiao_id,
#     )
#     db.add(ponto)
#     db.commit()
#     db.refresh(ponto)
#     return ponto


# @router.put(
#     "/pontos/{ponto_id}",
#     response_model=PontoDescarteResponse,
#     tags=["Pontos De Descarte"],
#     dependencies=[Depends(proteger_escrita)],
# )
# def editar_ponto(
#     ponto_id: int, dados: PontoDescarteUpdate, db: Session = Depends(get_db)
# ):
#     ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
#     if not ponto:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Ponto de descarte não encontrado.",
#         )

#     if dados.regiao_id is not None:
#         if not db.query(Regiao).filter(Regiao.id == dados.regiao_id).first():
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Região informada não existe.",
#             )
#         ponto.regiao_id = dados.regiao_id

#     if dados.nome is not None:
#         duplicado = (
#             db.query(PontoDescarte)
#             .filter(PontoDescarte.nome == dados.nome, PontoDescarte.id != ponto_id)
#             .first()
#         )
#         if duplicado:
#             raise HTTPException(
#                 status_code=status.HTTP_409_CONFLICT,
#                 detail="Já existe um ponto de descarte com esse nome.",
#             )
#         ponto.nome = dados.nome

#     if dados.endereco is not None:
#         duplicado = (
#             db.query(PontoDescarte)
#             .filter(
#                 PontoDescarte.endereco == dados.endereco,
#                 PontoDescarte.id != ponto_id,
#             )
#             .first()
#         )
#         if duplicado:
#             raise HTTPException(
#                 status_code=status.HTTP_409_CONFLICT,
#                 detail="Já existe um ponto de descarte com esse endereço.",
#             )
#         ponto.endereco = dados.endereco

#     if dados.tipos_aceitos is not None:
#         ponto.tipos_aceitos = dados.tipos_aceitos

#     if dados.contato is not None:
#         ponto.contato = dados.contato

#     if dados.fonte is not None:
#         ponto.fonte = dados.fonte

#     db.commit()
#     db.refresh(ponto)
#     return ponto


# @router.delete(
#     "/pontos/{ponto_id}",
#     status_code=status.HTTP_204_NO_CONTENT,
#     tags=["Pontos De Descarte"],
#     dependencies=[Depends(proteger_escrita)],
# )
# def excluir_ponto(ponto_id: int, db: Session = Depends(get_db)):
#     ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
#     if not ponto:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Ponto de descarte não encontrado.",
#         )

#     db.delete(ponto)
#     db.commit()

