"""Metadados de documentação da API (exibidos no Swagger em /docs)."""

TITLE = "Descarte Consciente API"

DESCRIPTION = """
API para gerenciar os **pontos de descarte** de lixo eletrônico no Distrito Federal, as
**regiões** em que cada ponto se localiza (Ex: Samambaia, Sobradinho, etc.) e os **horários de funcionamento**
de cada um desses pontos. Também registra os **descartes** feitos pela empresa e gera **estatísticas**.

## Regras de negócio
* Nome da região é único e obrigatório.
* Nome do ponto de descarte é único e obrigatório.
* Endereço do ponto de descarte é único e obrigatório.
* Todo ponto informa os **tipos aceitos** (ex.: "pilhas, baterias, celulares") e a **fonte** da informação.
* Todo ponto de descarte pertence a uma região existente (FK `regiao_id`).
* Cada horário de funcionamento pertence a um ponto de descarte existente (FK `ponto_id`).
* Dia da semana deve estar entre **0 e 6** (0 = Segunda a 6 = Domingo).
* Ao excluir um ponto de descarte, seus horários de funcionamento também são removidos.
* Uma região que ainda possui pontos não pode ser excluída.
* Descarte: `quilos` deve ser maior que zero; se a data não for enviada, usa-se a data de hoje.

## Login (extra)
`POST /login` devolve um token. Se `AUTH_OBRIGATORIA=true` no `.env`, cadastrar, editar e excluir
exigem o cabeçalho `Authorization: Bearer <token>` (use o botão **Authorize** aqui no Swagger).
"""

VERSION = "1.1.0"

TAGS_METADATA = [
    {
        "name": "Regiões",
        "description": "Cadastro e consulta das regiões administrativas de cada ponto de descarte (Planaltina, Plano Piloto).",
    },
    {
        "name": "Pontos De Descarte",
        "description": "Catálogo de pontos de descarte. Cada ponto está vinculado a uma região. Filtros: ?regiao_id= e ?tipo=.",
    },
    {
        "name": "Horários De Funcionamento",
        "description": "Horários de funcionamento de cada ponto.",
    },
    {
        "name": "Login",
        "description": "Login simples da área administrativa (extra).",
    },
    {
        "name": "Descartes",
        "description": "Registro de quanto lixo eletrônico a empresa já descartou corretamente (extra).",
    },
    {
        "name": "Estatísticas",
        "description": "Totais de descarte por tipo e números gerais do sistema (extra).",
    },
    {
        "name": "Raiz",
        "description": "Verificação de status da API.",
    },
]

# """Metadados de documentação da API (exibidos no Swagger em /docs)."""

# TITLE = "Descarte Consciente API"

# DESCRIPTION = """
# API para gerenciar o **pontos de descarte** de lixo eletrônico no Distrito Federal, as
# **regiões** em que cada ponto de localiza (Ex: Samambaia, Sobradinho, etc.) e os **horários de funcionamento**
# de cada um desses pontos.

# ## Regras de negócio
# * Nome da região é único e obrigatório.
# * Nome do ponto de descarte é único e obrigatório.
# * Endereço do ponto de descarte é único e obrigatório.
# * Todo ponto de descarte pertence a uma região existente (FK `regiao_id`).
# * Um ponto de descarte pode aceitar um ou mais tipos de resíduo eletrônico.
# * Cada horário de funcionamento pertence a um ponto de descarte existente (FK `ponto_id`).
# * Dia da semana deve estar entre **0 e 6** (0 = Segunda a 6 = Domingo).
# * Ao excluir um ponto de descarte, seus horários de funcionamento também são removidos.
# """

# VERSION = "1.0.0"

# TAGS_METADATA = [
#     {
#         "name": "Regiões",
#         "description": "Cadastro e consulta das regiões administrativas de cada ponto de descarte (Planaltina, Plano Piloto).",
#     },
#     {
#         "name": "Pontos De Descarte",
#         "description": "Catálogo de pontos de descarte. Cada ponto está vinculado a uma região.",
#     },
#     {
#         "name": "Horários De Funcionamento",
#         "description": "Horários de funcionamento de cada ponto.",
#     },
#     {
#         "name": "Raiz",
#         "description": "Verificação de status da API.",
#     },
# ]