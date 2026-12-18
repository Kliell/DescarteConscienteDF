from datetime import date

from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, Time
from sqlalchemy.orm import relationship

from database import Base


class Regiao(Base):
    __tablename__ = "regioes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(50), unique=True, nullable=False)

    pontos = relationship("PontoDescarte", back_populates="regiao")


class PontoDescarte(Base):
    __tablename__ = "pontos_descarte"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False, unique=True)
    endereco = Column(String(150), nullable=False, unique=True)
    tipos_aceitos = Column(String(200), nullable=False)  # ex.: "pilhas, baterias, celulares"
    contato = Column(String(100), nullable=True)
    fonte = Column(String(200), nullable=False)  # site/link de onde veio a informação
    # Coordenadas (opcionais): o mapa do front usa quando existirem.
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    regiao_id = Column(Integer, ForeignKey("regioes.id"), nullable=False)

    regiao = relationship("Regiao", back_populates="pontos")
    horarios = relationship(
        "HorarioFuncionamento",
        back_populates="ponto",
        cascade="all, delete-orphan",
    )


class HorarioFuncionamento(Base):
    __tablename__ = "horarios_funcionamento"

    id = Column(Integer, primary_key=True, index=True)
    dia_semana = Column(Integer, nullable=False)  # 0 = Segunda ... 6 = Domingo
    hora_abertura = Column(Time, nullable=True)
    hora_fechamento = Column(Time, nullable=True)
    ponto_id = Column(Integer, ForeignKey("pontos_descarte.id"), nullable=False)

    ponto = relationship("PontoDescarte", back_populates="horarios")


class Descarte(Base):
    """Registro de quanto lixo eletrônico a empresa já descartou (calculadora de descarte)."""

    __tablename__ = "descartes"

    id = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(50), nullable=False, index=True)  # ex.: "pilhas", "celulares"
    quilos = Column(Float, nullable=False)
    data = Column(Date, nullable=False, default=date.today)


# from datetime import date

# from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String, Time
# from sqlalchemy.orm import relationship

# from database import Base


# class Regiao(Base):
#     __tablename__ = "regioes"

#     id = Column(Integer, primary_key=True, index=True)
#     nome = Column(String(50), unique=True, nullable=False)

#     pontos = relationship("PontoDescarte", back_populates="regiao")


# class PontoDescarte(Base):
#     __tablename__ = "pontos_descarte"

#     id = Column(Integer, primary_key=True, index=True)
#     nome = Column(String(100), nullable=False, unique=True)
#     endereco = Column(String(150), nullable=False, unique=True)
#     tipos_aceitos = Column(String(200), nullable=False)  # ex.: "pilhas, baterias, celulares"
#     contato = Column(String(100), nullable=True)
#     fonte = Column(String(200), nullable=False)  # site/link de onde veio a informação
#     regiao_id = Column(Integer, ForeignKey("regioes.id"), nullable=False)

#     regiao = relationship("Regiao", back_populates="pontos")
#     horarios = relationship(
#         "HorarioFuncionamento",
#         back_populates="ponto",
#         cascade="all, delete-orphan",
#     )


# class HorarioFuncionamento(Base):
#     __tablename__ = "horarios_funcionamento"

#     id = Column(Integer, primary_key=True, index=True)
#     dia_semana = Column(Integer, nullable=False)  # 0 = Segunda ... 6 = Domingo
#     hora_abertura = Column(Time, nullable=True)
#     hora_fechamento = Column(Time, nullable=True)
#     ponto_id = Column(Integer, ForeignKey("pontos_descarte.id"), nullable=False)

#     ponto = relationship("PontoDescarte", back_populates="horarios")


# class Descarte(Base):
#     """Registro de quanto lixo eletrônico a empresa já descartou (calculadora de descarte)."""

#     __tablename__ = "descartes"

#     id = Column(Integer, primary_key=True, index=True)
#     tipo = Column(String(50), nullable=False, index=True)  # ex.: "pilhas", "celulares"
#     quilos = Column(Float, nullable=False)
#     data = Column(Date, nullable=False, default=date.today)
