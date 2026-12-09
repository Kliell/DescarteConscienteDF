from fastapi import APIRouter, HTTPException, status

import seguranca
from schemas import LoginRequest, LoginResponse

router = APIRouter()


@router.post("/login", response_model=LoginResponse, tags=["Login"])
def login(dados: LoginRequest):
    if not seguranca.ADMIN_USER or not seguranca.ADMIN_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Login não configurado. Defina ADMIN_USER e ADMIN_PASSWORD no .env.",
        )

    if not seguranca.credenciais_validas(dados.usuario, dados.senha):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha inválidos.",
        )

    return LoginResponse(
        access_token=seguranca.criar_token(dados.usuario),
        expira_em_horas=seguranca.TOKEN_HORAS,
    )