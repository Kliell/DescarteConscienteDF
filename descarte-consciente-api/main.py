from fastapi import FastAPI

import models  # noqa: F401  (registra os modelos no metadata)
from database import Base, engine
from routers import horarios, regioes, pontos
from tags import DESCRIPTION, TAGS_METADATA, TITLE, VERSION
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=TITLE,
    description=DESCRIPTION,
    version=VERSION,
    openapi_tags=TAGS_METADATA,
)

app.add_middleware(
    CORSMiddleware, 
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(horarios.router)
app.include_router(regioes.router)
app.include_router(pontos.router)


@app.get("/", tags=["Raiz"], summary="Status da API")
def raiz():
    return {"mensagem": "Descarte Consciente API no ar! Acesse /docs para a documentação."}