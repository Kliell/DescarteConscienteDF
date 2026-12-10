from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from database import get_db
from models import HorarioFuncionamento, PontoDescarte
from schemas import (
    HorarioFuncionamentoCreate,
    HorarioFuncionamentoResponse,
    HorarioFuncionamentoUpdate,
)
from seguranca import proteger_escrita

router = APIRouter()


def _validar_intervalo_horas(abertura, fechamento):
    if abertura is not None and fechamento is not None and fechamento <= abertura:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="hora_fechamento deve ser maior que hora_abertura.",
        )


@router.get(
    "/horarios",
    response_model=List[HorarioFuncionamentoResponse],
    tags=["Horários De Funcionamento"],
)
def listar_horarios(
    ponto_id: Optional[int] = Query(None, description="Filtra pelo ID do ponto"),
    dia_semana: Optional[int] = Query(
        None, ge=0, le=6, description="0 = Segunda ... 6 = Domingo"
    ),
    db: Session = Depends(get_db),
):
    query = db.query(HorarioFuncionamento)

    if ponto_id is not None:
        query = query.filter(HorarioFuncionamento.ponto_id == ponto_id)

    if dia_semana is not None:
        query = query.filter(HorarioFuncionamento.dia_semana == dia_semana)

    return query.order_by(
        HorarioFuncionamento.dia_semana, HorarioFuncionamento.hora_abertura
    ).all()


@router.get(
    "/pontos/{ponto_id}/horarios",
    response_model=List[HorarioFuncionamentoResponse],
    tags=["Horários De Funcionamento"],
)
def listar_horarios_do_ponto(ponto_id: int, db: Session = Depends(get_db)):
    ponto = db.query(PontoDescarte).filter(PontoDescarte.id == ponto_id).first()
    if not ponto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ponto de descarte não encontrado.",
        )

    return (
        db.query(HorarioFuncionamento)
        .filter(HorarioFuncionamento.ponto_id == ponto_id)
        .order_by(HorarioFuncionamento.dia_semana)
        .all()
    )


@router.get(
    "/horarios/{horario_id}",
    response_model=HorarioFuncionamentoResponse,
    tags=["Horários De Funcionamento"],
)
def buscar_horario(horario_id: int, db: Session = Depends(get_db)):
    horario = (
        db.query(HorarioFuncionamento)
        .filter(HorarioFuncionamento.id == horario_id)
        .first()
    )
    if not horario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Horário não encontrado.",
        )
    return horario


@router.post(
    "/horarios",
    response_model=HorarioFuncionamentoResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Horários De Funcionamento"],
    dependencies=[Depends(proteger_escrita)],
)
def criar_horario(dados: HorarioFuncionamentoCreate, db: Session = Depends(get_db)):
    ponto = db.query(PontoDescarte).filter(PontoDescarte.id == dados.ponto_id).first()
    if not ponto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ponto de descarte não existe.",
        )

    _validar_intervalo_horas(dados.hora_abertura, dados.hora_fechamento)

    horario = HorarioFuncionamento(
        dia_semana=dados.dia_semana,
        hora_abertura=dados.hora_abertura,
        hora_fechamento=dados.hora_fechamento,
        ponto_id=dados.ponto_id,
    )
    db.add(horario)
    db.commit()
    db.refresh(horario)
    return horario


@router.put(
    "/horarios/{horario_id}",
    response_model=HorarioFuncionamentoResponse,
    tags=["Horários De Funcionamento"],
    dependencies=[Depends(proteger_escrita)],
)
def editar_horario(
    horario_id: int,
    dados: HorarioFuncionamentoUpdate,
    db: Session = Depends(get_db),
):
    horario = (
        db.query(HorarioFuncionamento)
        .filter(HorarioFuncionamento.id == horario_id)
        .first()
    )
    if not horario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Horário não encontrado.",
        )

    if dados.ponto_id is not None:
        ponto = (
            db.query(PontoDescarte).filter(PontoDescarte.id == dados.ponto_id).first()
        )
        if not ponto:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Ponto de descarte não existe.",
            )
        horario.ponto_id = dados.ponto_id

    if dados.dia_semana is not None:
        horario.dia_semana = dados.dia_semana

    nova_abertura = (
        dados.hora_abertura if dados.hora_abertura is not None else horario.hora_abertura
    )
    novo_fechamento = (
        dados.hora_fechamento
        if dados.hora_fechamento is not None
        else horario.hora_fechamento
    )
    _validar_intervalo_horas(nova_abertura, novo_fechamento)

    if dados.hora_abertura is not None:
        horario.hora_abertura = dados.hora_abertura
    if dados.hora_fechamento is not None:
        horario.hora_fechamento = dados.hora_fechamento

    db.commit()
    db.refresh(horario)
    return horario


@router.delete(
    "/horarios/{horario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Horários De Funcionamento"],
    dependencies=[Depends(proteger_escrita)],
)
def excluir_horario(horario_id: int, db: Session = Depends(get_db)):
    horario = (
        db.query(HorarioFuncionamento)
        .filter(HorarioFuncionamento.id == horario_id)
        .first()
    )
    if not horario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Horário não encontrado.",
        )

    db.delete(horario)
    db.commit()