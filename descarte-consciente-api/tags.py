"""Metadados de documentação da API (exibidos no Swagger em /docs)."""

TITLE = "Descarte Consciente API"

DESCRIPTION = """
API para gerenciar o **pontos de descarte** de lixo eletrônico no Distrito Federal, as
**regiões** em que cada ponto de localiza (Ex: Samambaia, Sobradinho, etc.) e os **horários de funcionamento**
de cada um desses pontos.

## Regras de negócio
* Nome da região é único e obrigatório.
* Nome do ponto de descarte é único e obrigatório.
* Endereço do ponto de descarte é único e obrigatório.
* Todo ponto de descarte pertence a uma região existente (FK `regiao_id`).
* Um ponto de descarte pode aceitar um ou mais tipos de resíduo eletrônico.
* Cada horário de funcionamento pertence a um ponto de descarte existente (FK `ponto_id`).
* Dia da semana deve estar entre **0 e 6** (0 = Segunda a 6 = Domingo).
* Ao excluir um ponto de descarte, seus horários de funcionamento também são removidos.
"""

VERSION = "1.0.0"

TAGS_METADATA = [
    {
        "name": "Regiões",
        "description": "Cadastro e consulta das regiões administrativas de cada ponto de descarte (Planaltina, Plano Piloto).",
    },
    {
        "name": "Pontos De Descarte",
        "description": "Catálogo de pontos de descarte. Cada ponto está vinculado a uma região.",
    },
    {
        "name": "Horários De Funcionamento",
        "description": "Horários de funcionamento de cada ponto.",
    },
    {
        "name": "Raiz",
        "description": "Verificação de status da API.",
    },
]