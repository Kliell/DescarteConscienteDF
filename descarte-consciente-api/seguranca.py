"""Login simples (extra). Token assinado com HMAC, sem bibliotecas extras.

As credenciais ficam no arquivo .env (que NÃO vai para o GitHub) ou, na Render,
em Environment Variables: ADMIN_USER, ADMIN_PASSWORD, SECRET_KEY, TOKEN_HORAS e AUTH_OBRIGATORIA.
"""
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

ADMIN_USER = os.getenv("ADMIN_USER", "").strip()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "").strip()

_SECRET_KEY_ENV = os.getenv("SECRET_KEY", "").strip()
# Sem SECRET_KEY, a chave muda a cada reinício (ou a cada reload do uvicorn) e todo token
# emitido antes disso passa a dar 401. Por isso avisamos no log.
SECRET_KEY = _SECRET_KEY_ENV or secrets.token_hex(32)
if not _SECRET_KEY_ENV:
    print(
        "[AVISO] SECRET_KEY não definida: gerando chave temporária. "
        "Os logins serão invalidados a cada reinício. Defina SECRET_KEY no .env / Render."
    )
if not ADMIN_USER or not ADMIN_PASSWORD:
    print("[AVISO] ADMIN_USER/ADMIN_PASSWORD não definidos: POST /login responderá 503.")

TOKEN_HORAS = int(os.getenv("TOKEN_HORAS", "8"))
# false = qualquer um escreve. true = só quem fez login.
AUTH_OBRIGATORIA = os.getenv("AUTH_OBRIGATORIA", "true").strip().lower() == "true"

_bearer = HTTPBearer(auto_error=False)


def _assinar(corpo: str) -> str:
    return hmac.new(SECRET_KEY.encode(), corpo.encode(), hashlib.sha256).hexdigest()


def credenciais_validas(usuario: str, senha: str) -> bool:
    if not ADMIN_USER or not ADMIN_PASSWORD:
        return False
    ok_usuario = hmac.compare_digest(usuario.encode(), ADMIN_USER.encode())
    ok_senha = hmac.compare_digest(senha.encode(), ADMIN_PASSWORD.encode())
    return ok_usuario and ok_senha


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
    """Exige login em POST/PUT/DELETE quando AUTH_OBRIGATORIA=true. GET continua livre."""
    if not AUTH_OBRIGATORIA or request.method in ("GET", "HEAD", "OPTIONS"):
        return
    if credenciais is None or validar_token(credenciais.credentials) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login necessário. Envie o cabeçalho Authorization: Bearer <token>.",
            headers={"WWW-Authenticate": "Bearer"},
        )


# """Login simples (extra). Token assinado com HMAC, sem bibliotecas extras.

# As credenciais ficam no arquivo .env (que NÃO vai para o GitHub):
# ADMIN_USER, ADMIN_PASSWORD, SECRET_KEY, TOKEN_HORAS e AUTH_OBRIGATORIA.
# """
# import base64
# import hashlib
# import hmac
# import json
# import os
# import secrets
# import time
# from typing import Optional

# from dotenv import load_dotenv
# from fastapi import Depends, HTTPException, Request, status
# from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# load_dotenv()

# ADMIN_USER = os.getenv("ADMIN_USER", "")
# ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
# # Sem SECRET_KEY no .env, gera uma chave temporária (os tokens caem ao reiniciar a API).
# SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
# TOKEN_HORAS = int(os.getenv("TOKEN_HORAS", "8"))
# # false = qualquer um escreve (modo atual do front). true = só quem fez login.
# AUTH_OBRIGATORIA = os.getenv("AUTH_OBRIGATORIA", "true").strip().lower() == "true"

# _bearer = HTTPBearer(auto_error=False)


# def _assinar(corpo: str) -> str:
#     return hmac.new(SECRET_KEY.encode(), corpo.encode(), hashlib.sha256).hexdigest()


# def credenciais_validas(usuario: str, senha: str) -> bool:
#     if not ADMIN_USER or not ADMIN_PASSWORD:
#         return False
#     ok_usuario = hmac.compare_digest(usuario.encode(), ADMIN_USER.encode())
#     ok_senha = hmac.compare_digest(senha.encode(), ADMIN_PASSWORD.encode())
#     return ok_usuario and ok_senha


# def criar_token(usuario: str) -> str:
#     payload = {"sub": usuario, "exp": int(time.time()) + TOKEN_HORAS * 3600}
#     corpo = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
#     return f"{corpo}.{_assinar(corpo)}"


# def validar_token(token: str) -> Optional[str]:
#     try:
#         corpo, assinatura = token.split(".", 1)
#         if not hmac.compare_digest(assinatura, _assinar(corpo)):
#             return None
#         payload = json.loads(base64.urlsafe_b64decode(corpo + "=" * (-len(corpo) % 4)))
#         if payload["exp"] < time.time():
#             return None
#         return payload["sub"]
#     except Exception:
#         return None


# def proteger_escrita(
#     request: Request,
#     credenciais: Optional[HTTPAuthorizationCredentials] = Depends(_bearer),
# ):
#     """Exige login em POST/PUT/DELETE quando AUTH_OBRIGATORIA=true. GET continua livre."""
#     if not AUTH_OBRIGATORIA or request.method in ("GET", "HEAD", "OPTIONS"):
#         return
#     if credenciais is None or validar_token(credenciais.credentials) is None:
#         raise HTTPException(
#             status_code=status.HTTP_401_UNAUTHORIZED,
#             detail="Login necessário. Envie o cabeçalho Authorization: Bearer <token>.",
#             headers={"WWW-Authenticate": "Bearer"},
#         )