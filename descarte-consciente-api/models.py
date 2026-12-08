from sqlalchemy import Column, ForeignKey, Integer, String, Time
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
    endereco = Column(String(150), nullable=False)
    tipo_residuo = Column(String(50), nullable=False)  # ex.: "Eletrônicos", "Óleo", "Pilhas"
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
   
   
    # plataforma_id = Column(Integer, ForeignKey("plataformas.id"), nullable=False)

    # plataforma = relationship("Plataforma", back_populates="jogos")
    # avaliacoes = relationship(
    #     "Avaliacao", back_populates="jogo", cascade="all, delete-orphan"
    # )


# class Avaliacao(Base):
#     __tablename__ = "avaliacoes"

#     id = Column(Integer, primary_key=True, index=True)
#     nota = Column(Integer, nullable=False)
#     comentario = Column(String(500), nullable=False)
#     jogo_id = Column(Integer, ForeignKey("jogos.id"), nullable=False)

    # jogo = relationship("Jogo", back_populates="avaliacoes")