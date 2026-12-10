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
        None, description="Filtra pelo tipo de resíduo aceito (ex.: pilhas)"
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
    ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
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

# from typing import List, Optional

# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from sqlalchemy.orm import Session

# from database import get_db
# from models import PontoDescarte, Regiao
# from schemas import (
#     PontoDescarteCreate,
#     PontoDescarteDetalhe,
#     PontoDescarteResponse,
#     PontoDescarteUpdate,
# )

# router = APIRouter()


# @router.get(
#     "/pontos",
#     response_model=List[PontoDescarteResponse],
#     tags=["Pontos De Descarte"],
# )
# def listar_pontos(
#     regiao_id: Optional[int] = Query(None, description="Filtra pelo ID da região"),
#     tipo: Optional[str] = Query(
#         None, description="Filtra pelo tipo de resíduo (ex.: pilhas)"
#     ),
#     db: Session = Depends(get_db),
# ):
#     query = db.query(PontoDescarte)

#     if regiao_id is not None:
#         query = query.filter(PontoDescarte.regiao_id == regiao_id)

#     if tipo is not None and tipo.strip():
#         query = query.filter(PontoDescarte.tipo_residuo.ilike(f"%{tipo.strip()}%"))

#     return query.all()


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
# )
# def criar_ponto(dados: PontoDescarteCreate, db: Session = Depends(get_db)):
#     regiao = db.query(Regiao).filter(Regiao.id == dados.regiao_id).first()
#     if not regiao:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Região informada não existe.",
#         )

#     if db.query(PontoDescarte).filter(PontoDescarte.nome == dados.nome).first():
#         raise HTTPException(
#             status_code=status.HTTP_409_CONFLICT,
#             detail="Já existe um ponto de descarte com esse nome.",
#         )

#     if dados.endereco and (
#         db.query(PontoDescarte).filter(PontoDescarte.endereco == dados.endereco).first()
#     ):
#         raise HTTPException(
#             status_code=status.HTTP_409_CONFLICT,
#             detail="Já existe um ponto de descarte com esse endereço.",
#         )

#     ponto = PontoDescarte(
#         nome=dados.nome,
#         endereco=dados.endereco,
#         contato=dados.contato,
#         tipo_residuo=dados.tipo_residuo,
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
#         regiao = db.query(Regiao).filter(Regiao.id == dados.regiao_id).first()
#         if not regiao:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Região informada não existe.",
#             )
#         ponto.regiao_id = dados.regiao_id

#     if dados.nome is not None:
#         duplicado_nome = (
#             db.query(PontoDescarte)
#             .filter(PontoDescarte.nome == dados.nome, PontoDescarte.id != ponto_id)
#             .first()
#         )
#         if duplicado_nome:
#             raise HTTPException(
#                 status_code=status.HTTP_409_CONFLICT,
#                 detail="Já existe um ponto de descarte com esse nome.",
#             )
#         ponto.nome = dados.nome

#     if dados.endereco is not None:
#         duplicado_end = (
#             db.query(PontoDescarte)
#             .filter(PontoDescarte.endereco == dados.endereco, PontoDescarte.id != ponto_id)
#             .first()
#         )
#         if duplicado_end:
#             raise HTTPException(
#                 status_code=status.HTTP_409_CONFLICT,
#                 detail="Já existe um ponto de descarte com esse endereço.",
#             )
#         ponto.endereco = dados.endereco

#     if dados.contato is not None:
#         ponto.contato = dados.contato

#     if dados.tipo_residuo is not None:
#         ponto.tipo_residuo = dados.tipo_residuo

#     db.commit()
#     db.refresh(ponto)
#     return ponto


# @router.delete(
#     "/pontos/{ponto_id}",
#     status_code=status.HTTP_204_NO_CONTENT,
#     tags=["Pontos De Descarte"],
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