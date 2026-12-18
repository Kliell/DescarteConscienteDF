from datetime import date, time
from typing import Annotated, List, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

# Texto obrigatório: remove espaços nas pontas e não aceita string vazia.
TextoObrigatorio = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


# ---------- Região ----------
class RegiaoCreate(BaseModel):
    nome: str = Field(..., min_length=1, max_length=50, examples=["Taguatinga"])


class RegiaoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=50)


class RegiaoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str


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
    nome: TextoObrigatorio = Field(..., max_length=100, examples=["Ponto de exemplo"])
    endereco: TextoObrigatorio = Field(..., max_length=150, examples=["Rua Exemplo, 123"])
    tipos_aceitos: TextoObrigatorio = Field(
        ..., max_length=200, examples=["pilhas, baterias, celulares"]
    )
    contato: Optional[str] = Field(None, max_length=100, examples=["(61) 0000-0000"])
    fonte: TextoObrigatorio = Field(..., max_length=200, examples=["slu.df.gov.br"])
    latitude: Optional[float] = Field(None, ge=-90, le=90, examples=[-15.79])
    longitude: Optional[float] = Field(None, ge=-180, le=180, examples=[-47.88])
    regiao_id: int = Field(..., examples=[1])


class PontoDescarteUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=1, max_length=100)
    endereco: Optional[str] = Field(None, min_length=1, max_length=150)
    tipos_aceitos: Optional[str] = Field(None, min_length=1, max_length=200)
    contato: Optional[str] = Field(None, max_length=100)
    fonte: Optional[str] = Field(None, min_length=1, max_length=200)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    regiao_id: Optional[int] = None


class PontoDescarteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    endereco: str
    tipos_aceitos: str
    contato: Optional[str] = None
    fonte: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    regiao_id: int


class PontoDescarteDetalhe(PontoDescarteResponse):
    regiao: RegiaoResponse
    horarios: List[HorarioFuncionamentoResponse] = []


class RegiaoComPontos(RegiaoResponse):
    pontos: List[PontoDescarteResponse] = []


# ---------- Login (extra) ----------
class LoginRequest(BaseModel):
    usuario: str = Field(..., min_length=1, max_length=50, examples=["admin"])
    senha: str = Field(..., min_length=1, max_length=100)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expira_em_horas: int


# ---------- Descartes / Estatísticas (extra: calculadora de descarte) ----------
class DescarteCreate(BaseModel):
    tipo: str = Field(..., min_length=1, max_length=50, examples=["pilhas"])
    quilos: float = Field(..., gt=0, le=100000, examples=[2.5])
    data: Optional[date] = Field(None, description="Se não informada, usa a data de hoje.")

    @field_validator("tipo")
    @classmethod
    def normalizar_tipo(cls, valor: str) -> str:
        valor = valor.strip().lower()
        if not valor:
            raise ValueError("tipo não pode ser vazio.")
        return valor


class DescarteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tipo: str
    quilos: float
    data: date


class TotalPorTipo(BaseModel):
    tipo: str
    quilos: float


class EstatisticasResponse(BaseModel):
    total_quilos: float
    total_registros: int
    por_tipo: List[TotalPorTipo]
    total_pontos: int
    total_regioes_com_pontos: int


# from datetime import date, time
# from typing import Annotated, List, Optional

# from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

# # Texto obrigatório: remove espaços nas pontas e não aceita string vazia.
# TextoObrigatorio = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


# # ---------- Região ----------
# class RegiaoCreate(BaseModel):
#     nome: str = Field(..., min_length=1, max_length=50, examples=["Taguatinga"])


# class RegiaoUpdate(BaseModel):
#     nome: Optional[str] = Field(None, min_length=1, max_length=50)


# class RegiaoResponse(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     nome: str


# # ---------- Horário de Funcionamento ----------
# class HorarioFuncionamentoCreate(BaseModel):
#     dia_semana: int = Field(..., ge=0, le=6, examples=[0])  # 0 = Segunda ... 6 = Domingo
#     hora_abertura: Optional[time] = Field(None, examples=["08:00:00"])
#     hora_fechamento: Optional[time] = Field(None, examples=["18:00:00"])
#     ponto_id: int = Field(..., examples=[1])


# class HorarioFuncionamentoUpdate(BaseModel):
#     dia_semana: Optional[int] = Field(None, ge=0, le=6)
#     hora_abertura: Optional[time] = None
#     hora_fechamento: Optional[time] = None
#     ponto_id: Optional[int] = None


# class HorarioFuncionamentoResponse(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     dia_semana: int
#     hora_abertura: Optional[time] = None
#     hora_fechamento: Optional[time] = None
#     ponto_id: int


# # ---------- Ponto de Descarte ----------
# class PontoDescarteCreate(BaseModel):
#     nome: TextoObrigatorio = Field(..., max_length=100, examples=["Ponto de exemplo"])
#     endereco: TextoObrigatorio = Field(..., max_length=150, examples=["Rua Exemplo, 123"])
#     tipos_aceitos: TextoObrigatorio = Field(
#         ..., max_length=200, examples=["pilhas, baterias, celulares"]
#     )
#     contato: Optional[str] = Field(None, max_length=100, examples=["(61) 0000-0000"])
#     fonte: TextoObrigatorio = Field(..., max_length=200, examples=["slu.df.gov.br"])
#     regiao_id: int = Field(..., examples=[1])


# class PontoDescarteUpdate(BaseModel):
#     nome: Optional[str] = Field(None, min_length=1, max_length=100)
#     endereco: Optional[str] = Field(None, min_length=1, max_length=150)
#     tipos_aceitos: Optional[str] = Field(None, min_length=1, max_length=200)
#     contato: Optional[str] = Field(None, max_length=100)
#     fonte: Optional[str] = Field(None, min_length=1, max_length=200)
#     regiao_id: Optional[int] = None


# class PontoDescarteResponse(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     nome: str
#     endereco: str
#     tipos_aceitos: str
#     contato: Optional[str] = None
#     fonte: str
#     regiao_id: int


# class PontoDescarteDetalhe(PontoDescarteResponse):
#     regiao: RegiaoResponse
#     horarios: List[HorarioFuncionamentoResponse] = []


# class RegiaoComPontos(RegiaoResponse):
#     pontos: List[PontoDescarteResponse] = []


# # ---------- Login (extra) ----------
# class LoginRequest(BaseModel):
#     usuario: str = Field(..., min_length=1, max_length=50, examples=["admin"])
#     senha: str = Field(..., min_length=1, max_length=100)


# class LoginResponse(BaseModel):
#     access_token: str
#     token_type: str = "bearer"
#     expira_em_horas: int


# # ---------- Descartes / Estatísticas (extra: calculadora de descarte) ----------
# class DescarteCreate(BaseModel):
#     tipo: str = Field(..., min_length=1, max_length=50, examples=["pilhas"])
#     quilos: float = Field(..., gt=0, le=100000, examples=[2.5])
#     data: Optional[date] = Field(None, description="Se não informada, usa a data de hoje.")

#     @field_validator("tipo")
#     @classmethod
#     def normalizar_tipo(cls, valor: str) -> str:
#         valor = valor.strip().lower()
#         if not valor:
#             raise ValueError("tipo não pode ser vazio.")
#         return valor


# class DescarteResponse(BaseModel):
#     model_config = ConfigDict(from_attributes=True)

#     id: int
#     tipo: str
#     quilos: float
#     data: date


# class TotalPorTipo(BaseModel):
#     tipo: str
#     quilos: float


# class EstatisticasResponse(BaseModel):
#     total_quilos: float
#     total_registros: int
#     por_tipo: List[TotalPorTipo]
#     total_pontos: int
#     total_regioes_com_pontos: int

