from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Usuario
from schemas import LoginRequest, LoginResponse, UsuarioCreate, UsuarioResponse
from seguranca import TOKEN_HORAS, criar_token, hash_senha, verificar_senha

router = APIRouter()


@router.post(
    "/usuarios",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Login"],
)
def cadastrar_usuario(dados: UsuarioCreate, db: Session = Depends(get_db)):
    nome_limpo = dados.usuario.strip()
    existente = db.query(Usuario).filter(Usuario.usuario == nome_limpo).first()
    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este usuário já está cadastrado.",
        )

    novo_usuario = Usuario(
        usuario=nome_limpo,
        senha_hash=hash_senha(dados.senha),
    )
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)
    return novo_usuario


@router.post("/login", response_model=LoginResponse, tags=["Login"])
def login(dados: LoginRequest, db: Session = Depends(get_db)):
    nome_limpo = dados.usuario.strip()
    usuario_db = db.query(Usuario).filter(Usuario.usuario == nome_limpo).first()

    if not usuario_db or not verificar_senha(dados.senha, usuario_db.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos.",
        )

    return LoginResponse(
        access_token=criar_token(usuario_db.usuario),
        expira_em_horas=TOKEN_HORAS,
    )