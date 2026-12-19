from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import PontoDescarte, Regiao
from schemas import (
    PontoDescarteResponse,
    RegiaoCreate,
    RegiaoResponse,
    RegiaoUpdate,
)
from seguranca import proteger_escrita

router = APIRouter()


@router.get("/regioes", response_model=List[RegiaoResponse], tags=["Regiões"])
def listar_regioes(db: Session = Depends(get_db)):
    return db.query(Regiao).order_by(Regiao.nome).all()


@router.get("/regioes/{regiao_id}", response_model=RegiaoResponse, tags=["Regiões"])
def buscar_regiao(regiao_id: int, db: Session = Depends(get_db)):
    regiao = db.query(Regiao).filter(Regiao.id == regiao_id).first()
    if not regiao:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Região não encontrada.",
        )
    return regiao


@router.get(
    "/regioes/{regiao_id}/pontos",
    response_model=List[PontoDescarteResponse],
    tags=["Regiões"],
)
def listar_pontos_da_regiao(regiao_id: int, db: Session = Depends(get_db)):
    regiao = db.query(Regiao).filter(Regiao.id == regiao_id).first()
    if not regiao:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Região não encontrada.",
        )
    return db.query(PontoDescarte).filter(PontoDescarte.regiao_id == regiao_id).all()


@router.post(
    "/regioes",
    response_model=RegiaoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Regiões"],
    dependencies=[Depends(proteger_escrita)],
)
def criar_regiao(dados: RegiaoCreate, db: Session = Depends(get_db)):
    existente = db.query(Regiao).filter(Regiao.nome == dados.nome).first()
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe uma região com esse nome.",
        )

    regiao = Regiao(nome=dados.nome)
    db.add(regiao)
    db.commit()
    db.refresh(regiao)
    return regiao


@router.put(
    "/regioes/{regiao_id}",
    response_model=RegiaoResponse,
    tags=["Regiões"],
    dependencies=[Depends(proteger_escrita)],
)
def editar_regiao(
    regiao_id: int, dados: RegiaoUpdate, db: Session = Depends(get_db)
):
    regiao = db.query(Regiao).filter(Regiao.id == regiao_id).first()
    if not regiao:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Região não encontrada.",
        )

    if dados.nome is not None:
        duplicada = (
            db.query(Regiao)
            .filter(Regiao.nome == dados.nome, Regiao.id != regiao_id)
            .first()
        )
        if duplicada:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Já existe uma região com esse nome.",
            )
        regiao.nome = dados.nome

    db.commit()
    db.refresh(regiao)
    return regiao


@router.delete(
    "/regioes/{regiao_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Regiões"],
    dependencies=[Depends(proteger_escrita)],
)
def excluir_regiao(regiao_id: int, db: Session = Depends(get_db)):
    regiao = db.query(Regiao).filter(Regiao.id == regiao_id).first()
    if not regiao:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Região não encontrada.",
        )

    possui_pontos = (
        db.query(PontoDescarte).filter(PontoDescarte.regiao_id == regiao_id).first()
    )
    if possui_pontos:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Não é possível excluir uma região que ainda possui pontos de descarte.",
        )

    db.delete(regiao)
    db.commit()