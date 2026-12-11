# Descarte Consciente API

API REST (FastAPI + SQLAlchemy) para gerenciar o catálogo de pontos de descarte, as RA's (Riacho Fundo, Taguatinga...) e os horarios de funcionamento de cada ponto.

## Como rodar

```bash
python -m venv venv
source venv/Scripts/activate     # Windows (Git Bash)
# source venv/bin/activate       # Linux / macOS
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Acesse a documentação interativa em **http://127.0.0.1:8000/docs**.
O banco SQLite (`descarte_consciente.db`) é criado automaticamente na primeira execução.

## Relacionamentos
- `Regiao` 1 — N `PontoDescarte`
- `PontoDescarte` 1 — N `HorarioFuncionamento`
- `PontoDescarte` N — N `TipoResiduo`

## Endpoints
| Recurso | Endpoints |
|---|---|
| Regiões | `POST/GET /regioes`, `GET/PUT/DELETE /regioes/{id}`, `GET /regioes/{id}/pontos` |
| Pontos de Descarte | `POST/GET /pontos` (filtros: `regiao_id`, `tipo_residuo_id`), `GET/PUT/DELETE /pontos/{id}`, `GET /pontos/{id}/horarios` |
| Horários de Funcionamento | `POST/GET /horarios` (filtros: `ponto_id`, `dia_semana`), `GET/PUT/DELETE /horarios/{id}` |
| Tipos de Resíduo | `POST/GET /tipos-residuo`, `GET/PUT/DELETE /tipos-residuo/{id}` |

## Regras de negócio
- Nome da região único e obrigatório (409 se duplicado).
- Nome e endereço do ponto de descarte únicos (409 se duplicados).
- Ponto de descarte exige `regiao_id` existente (404 se não existir).
- Ponto de descarte pode aceitar um ou mais tipos de resíduo existentes (404 se algum ID não existir).
- Horário de funcionamento exige `ponto_id` existente (404 se não existir); `dia_semana` entre 0 e 6 (422).
- Região com pontos de descarte não pode ser excluída (409).
- Excluir um ponto de descarte remove seus horários de funcionamento (cascade).