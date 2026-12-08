from datetime import time
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


# ---------- Região ----------
class RegiaoCreate(BaseModel):
    nome: str = Field(..., min_length=1, max_length=50, examples=["Zona Sul"])


class RegiaoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=50)


class RegiaoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str


# ---------- Tipo de Resíduo ----------
class TipoResiduoCreate(BaseModel):
    tipo_residuo: str = Field(
        ..., min_length=1, max_length=100, examples=["Pilhas e Baterias"]
    )


class TipoResiduoUpdate(BaseModel):
    tipo_residuo: Optional[str] = Field(None, min_length=1, max_length=100)


class TipoResiduoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tipo_residuo: str


# ---------- Horário de Funcionamento ----------
class HorarioFuncionamentoCreate(BaseModel):
    dia_semana: int = Field(..., ge=0, le=6, examples=[0])  # 0 = Segunda ... 6 = Domingo
    hora_abertura: Optional[time] = Field(None, examples=["08:00:00"])
    hora_fechamento: Optional[time] = Field(None, examples=["18:00:00"])
    ponto_id: int = Field(..., examples=[1])


class HorarioFuncionamentoUpdate(BaseModel):
    dia_semana: Optional[int] = Field(None, ge=0, le=6)
    hora_abertura: Optional[time] = None
    hora_fechamento: Optional[time] = None
    ponto_id: Optional[int] = None


class HorarioFuncionamentoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    dia_semana: int
    hora_abertura: Optional[time] = None
    hora_fechamento: Optional[time] = None
    ponto_id: int


# ---------- Ponto de Descarte ----------
class PontoDescarteCreate(BaseModel):
    nome: str = Field(
        ..., min_length=1, max_length=100, examples=["Ecoponto Central"]
    )
    endereco: Optional[str] = Field(
        None, max_length=100, examples=["Av. Paulista, 1000"]
    )
    contato: Optional[str] = Field(
        None, max_length=100, examples=["(11) 99999-9999"]
    )
    regiao_id: int = Field(..., examples=[1])
    tipos_residuo_ids: List[int] = Field(default_factory=list, examples=[[1, 2]])


class PontoDescarteUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    endereco: Optional[str] = Field(None, max_length=100)
    contato: Optional[str] = Field(None, max_length=100)
    regiao_id: Optional[int] = None
    tipos_residuo_ids: Optional[List[int]] = None


class PontoDescarteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    endereco: Optional[str] = None
    contato: Optional[str] = None
    regiao_id: int


class PontoDescarteDetalhe(PontoDescarteResponse):
    regiao: RegiaoResponse
    tipos_residuo: List[TipoResiduoResponse] = []
    horarios: List[HorarioFuncionamentoResponse] = []


class RegiaoComPontos(RegiaoResponse):
    pontos: List[PontoDescarteResponse] = []