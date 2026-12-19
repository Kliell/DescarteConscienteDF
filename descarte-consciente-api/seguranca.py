import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Optional

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

load_dotenv()

_SECRET_KEY_ENV = os.getenv("SECRET_KEY", "").strip()
SECRET_KEY = _SECRET_KEY_ENV or secrets.token_hex(32)
if not _SECRET_KEY_ENV:
    print(
        "[AVISO] SECRET_KEY não definida: gerando chave temporária. "
        "Defina SECRET_KEY nas variáveis de ambiente para manter tokens após reinícios."
    )

TOKEN_HORAS = int(os.getenv("TOKEN_HORAS", "8"))
AUTH_OBRIGATORIA = os.getenv("AUTH_OBRIGATORIA", "true").strip().lower() == "true"

_bearer = HTTPBearer(auto_error=False)


def hash_senha(senha: str) -> str:
    salt = secrets.token_hex(16)
    derivado = hashlib.pbkdf2_hmac("sha256", senha.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${derivado}"


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        salt, esperado = senha_hash.split("$", 1)
        calculado = hashlib.pbkdf2_hmac(
            "sha256", senha.encode(), salt.encode(), 100_000
        ).hex()
        return hmac.compare_digest(calculado, esperado)
    except Exception:
        return False


def _assinar(corpo: str) -> str:
    return hmac.new(SECRET_KEY.encode(), corpo.encode(), hashlib.sha256).hexdigest()


def criar_token(usuario: str) -> str:
    payload = {"sub": usuario, "exp": int(time.time()) + TOKEN_HORAS * 3600}
    corpo = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    return f"{corpo}.{_assinar(corpo)}"


def validar_token(token: str) -> Optional[str]:
    try:
        corpo, assinatura = token.split(".", 1)
        if not hmac.compare_digest(assinatura, _assinar(corpo)):
            return None
        payload = json.loads(base64.urlsafe_b64decode(corpo + "=" * (-len(corpo) % 4)))
        if payload["exp"] < time.time():
            return None
        return payload["sub"]
    except Exception:
        return None


def proteger_escrita(
    request: Request,
    credenciais: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
):
    if not AUTH_OBRIGATORIA or request.method in ("GET", "HEAD", "OPTIONS"):
        return
    if credenciais is None or validar_token(credenciais.credentials) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login necessário. Envie o cabeçalho Authorization: Bearer <token>.",
            headers={"WWW-Authenticate": "Bearer"},
        )