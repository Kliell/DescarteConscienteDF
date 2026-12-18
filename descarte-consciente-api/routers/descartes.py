from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from database import get_db
from models import Descarte, PontoDescarte
from schemas import DescarteCreate, DescarteResponse, EstatisticasResponse
from seguranca import proteger_escrita

router = APIRouter()


# POST fica aberto de propósito: qualquer visitante pode usar a calculadora de descarte.
@router.post(
    "/descartes",
    response_model=DescarteResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Descartes"],
)
def registrar_descarte(dados: DescarteCreate, db: Session = Depends(get_db)):
    descarte = Descarte(
        tipo=dados.tipo,
        quilos=dados.quilos,
        data=dados.data or date.today(),
    )
    db.add(descarte)
    db.commit()
    db.refresh(descarte)
    return descarte


@router.get("/descartes", response_model=List[DescarteResponse], tags=["Descartes"])
def listar_descartes(
    tipo: Optional[str] = Query(None, description="Filtra pelo tipo (ex.: pilhas)"),
    db: Session = Depends(get_db),
):
    query = db.query(Descarte)
    if tipo is not None and tipo.strip():
        query = query.filter(Descarte.tipo == tipo.strip().lower())
    return query.order_by(Descarte.data.desc(), Descarte.id.desc()).all()


# Excluir exige login (antes qualquer pessoa conseguia apagar registros).
@router.delete(
    "/descartes/{descarte_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Descartes"],
    dependencies=[Depends(proteger_escrita)],
)
def excluir_descarte(descarte_id: int, db: Session = Depends(get_db)):
    descarte = db.query(Descarte).filter(Descarte.id == descarte_id).first()
    if not descarte:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Registro de descarte não encontrado.",
        )
    db.delete(descarte)
    db.commit()


@router.get("/estatisticas", response_model=EstatisticasResponse, tags=["Estatísticas"])
def estatisticas(db: Session = Depends(get_db)):
    total_quilos = db.query(func.coalesce(func.sum(Descarte.quilos), 0.0)).scalar()
    total_registros = db.query(func.count(Descarte.id)).scalar()

    por_tipo = (
        db.query(Descarte.tipo, func.sum(Descarte.quilos).label("quilos"))
        .group_by(Descarte.tipo)
        .order_by(func.sum(Descarte.quilos).desc())
        .all()
    )

    return {
        "total_quilos": round(total_quilos, 2),
        "total_registros": total_registros,
        "por_tipo": [{"tipo": t, "quilos": round(q, 2)} for t, q in por_tipo],
        "total_pontos": db.query(func.count(PontoDescarte.id)).scalar(),
        "total_regioes_com_pontos": db.query(
            func.count(func.distinct(PontoDescarte.regiao_id))
        ).scalar(),
    }


# from datetime import date
# from typing import List, Optional

# from fastapi import APIRouter, Depends, HTTPException, Query, status
# from sqlalchemy import func
# from sqlalchemy.orm import Session

# from database import get_db
# from models import Descarte, PontoDescarte
# from schemas import DescarteCreate, DescarteResponse, EstatisticasResponse

# router = APIRouter()


# @router.post(
#     "/descartes",
#     response_model=DescarteResponse,
#     status_code=status.HTTP_201_CREATED,
#     tags=["Descartes"],
# )
# def registrar_descarte(dados: DescarteCreate, db: Session = Depends(get_db)):
#     descarte = Descarte(
#         tipo=dados.tipo,
#         quilos=dados.quilos,
#         data=dados.data or date.today(),
#     )
#     db.add(descarte)
#     db.commit()
#     db.refresh(descarte)
#     return descarte


# @router.get("/descartes", response_model=List[DescarteResponse], tags=["Descartes"])
# def listar_descartes(
#     tipo: Optional[str] = Query(None, description="Filtra pelo tipo (ex.: pilhas)"),
#     db: Session = Depends(get_db),
# ):
#     query = db.query(Descarte)
#     if tipo is not None and tipo.strip():
#         query = query.filter(Descarte.tipo == tipo.strip().lower())
#     return query.order_by(Descarte.data.desc(), Descarte.id.desc()).all()


# @router.delete(
#     "/descartes/{descarte_id}",
#     status_code=status.HTTP_204_NO_CONTENT,
#     tags=["Descartes"],
# )
# def excluir_descarte(descarte_id: int, db: Session = Depends(get_db)):
#     descarte = db.query(Descarte).filter(Descarte.id == descarte_id).first()
#     if not descarte:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Registro de descarte não encontrado.",
#         )
#     db.delete(descarte)
#     db.commit()


# @router.get("/estatisticas", response_model=EstatisticasResponse, tags=["Estatísticas"])
# def estatisticas(db: Session = Depends(get_db)):
#     total_quilos = db.query(func.coalesce(func.sum(Descarte.quilos), 0.0)).scalar()
#     total_registros = db.query(func.count(Descarte.id)).scalar()

#     por_tipo = (
#         db.query(Descarte.tipo, func.sum(Descarte.quilos).label("quilos"))
#         .group_by(Descarte.tipo)
#         .order_by(func.sum(Descarte.quilos).desc())
#         .all()
#     )

#     return {
#         "total_quilos": round(total_quilos, 2),
#         "total_registros": total_registros,
#         "por_tipo": [{"tipo": t, "quilos": round(q, 2)} for t, q in por_tipo],
#         "total_pontos": db.query(func.count(PontoDescarte.id)).scalar(),
#         "total_regioes_com_pontos": db.query(
#             func.count(func.distinct(PontoDescarte.regiao_id))
#         ).scalar(),
#     }