# Descarte Consciente DF — Sistema Web & Front-end

Aplicação web do projeto **Descarte Consciente DF** voltada à consulta de Pontos de Entrega Voluntária (PEVs) de resíduos eletroeletrônicos (REEE), cadastro de pontos, registro e exportação de descartes, autenticação de usuários, alternância de tema e conteúdo informativo sobre Green IT e logística reversa no Distrito Federal, integrada a uma API REST em FastAPI.

> A documentação detalhada exclusiva da API encontra-se no `README.md` específico do backend.

---

## Sumário

- [Visão Geral do Sistema](#visão-geral-do-sistema)
- [Páginas e Funcionalidades do Front-end](#páginas-e-funcionalidades-do-front-end)
- [Arquitetura e Módulos do Front-end](#arquitetura-e-módulos-do-front-end)
- [Autenticação, Sessão e Interface Dinâmica](#autenticação-sessão-e-interface-dinâmica)
- [Tema Claro / Escuro e Geolocalização](#tema-claro--escuro-e-geolocalização)
- [Integração com a API](#integração-com-a-api)
- [Execução e Deploy](#execução-e-deploy)

---

## Visão Geral do Sistema

O **Descarte Consciente DF** reúne:
- **Front-end estático (HTML, CSS e JavaScript):** interface com páginas de navegação, visualização de pontos no mapa, cálculo do ponto mais próximo, área de login/cadastro, painel do usuário, cadastro de pontos, registro/exportação de descartes em PDF e seção informativa sobre Green IT e legislação ambiental no DF.
- **Back-end (API FastAPI):** responsável pela persistência e regras de negócio no servidor, com proteção de operações de escrita quando `AUTH_OBRIGATORIA=true` e integração com o front-end hospedado.

---

## Páginas e Funcionalidades do Front-end

- **`index.html`:** página inicial com chamada sobre logística reversa no DF, mapa interativo dos pontos e busca/destaque do ponto mais próximo.
- **`login.html`:** formulário de autenticação (`#form-login`, `#login-usuario`, `#login-senha`, `#msg-login`) com envio à API e fallback local quando necessário.
- **`usuario.html`:** painel da sessão autenticada (`#info-usuario`), exibindo o usuário ativo, atalhos para cadastro de ponto e mapa, além de opção para limpar dados locais (`#btn-limpar-cache-local`) e redirecionamento para `login.html` quando não há sessão ativa.
- **`cadastrar_ponto.html`:** formulário (`#form-ponto`) para registrar ou editar pontos de coleta com campos de nome (`#nome`), endereço (`#endereco`), região administrativa (`#regiao_id`), materiais aceitos (`#tipos_aceitos`), horário de funcionamento (`#horario`), contato (`#contato`) e fonte oficial (`#fonte`), feedback em `#msg-feedback` e script `js/cadastrar_pontos.js`.
- **`descartes.html`:** página de registro e consulta de descartes contendo:
  - Formulário (`#form-descarte`) para registrar descarte vinculando ponto de coleta (`#ponto-id`), tipo de material (`#tipo-residuo` — *Pilhas e baterias*, *Celulares*, *Computadores*, *Eletrônicos*, *Cabos e carregadores*), quantidade (`#quantidade`), unidade (`#unidade` — *unidades* ou *kg*) e data (`#data-descarte`), com mensagens em `#mensagem-descarte`.
  - Tabela de histórico (`#lista-descartes`) com colunas *Material*, *Quantidade*, *Unidade* e *Data*, além do botão **Gerar PDF** (`#btn-exportar-pdf`) integrado ao `jsPDF` (`2.5.1`) e `js/pdf.js`.
  - Seção de resumo/gráfico (`#grafico-descartes`) alimentada por `js/descartes.js`.
- **`sobre.html`:** página informativa sobre REEE, conceitos e práticas de Green IT / TI Verde (com referência ao Guia Nacional de Contratações Sustentáveis da AGU), impactos ambientais (SINIR), legislação (Lei nº 12.305/2010 e Decreto nº 10.240/2020), fluxo da logística reversa, categorias aceitas, panorama de PEVs no DF, coleta domiciliar gratuita do GDF e fontes oficiais.
- **`cadastro.html`:** `[CONFIRMAR NO CÓDIGO: verificar nome exato e campos da página de cadastro de usuário]`.

---

## Arquitetura e Módulos do Front-end

```text
frontend/
├── index.html
├── login.html
├── usuario.html
├── cadastrar_ponto.html
├── descartes.html
├── sobre.html
├── cadastro.html           # [CONFIRMAR NO CÓDIGO: verificar nome exato da página de cadastro]
├── css/
│   ├── style.css
│   └── responsive.css
└── js/
    ├── config.js           # URL base da API, chave de token e configurações do mapa
    ├── api.js              # Função apiFetch com envio de Bearer Token e tratamento de erros
    ├── auth.js             # Login, cadastro, sessão, menu de perfil e tema claro/escuro
    ├── geolocalizacao.js   # Cálculo de distância (Haversine) e busca do ponto mais próximo
    ├── cadastrar_pontos.js # Carregamento de regiões e envio/edição de pontos de coleta
    ├── descartes.js        # Registro, listagem e resumo gráfico de descartes
    └── pdf.js              # Exportação do relatório/histórico de descartes em PDF via jsPDF

```

### Papel de cada arquivo JavaScript principal

* **`js/config.js`:** centraliza `CONFIG.API_BASE_URL`, `CONFIG.STORAGE_TOKEN_KEY`, `CONFIG.CIDADE_PADRAO`, `CONFIG.MAPA_CENTRO_DF` e `CONFIG.MAPA_ZOOM_INICIAL`.
* **`js/api.js`:** implementa `obterSessao()` e `apiFetch(endpoint, options)`, adicionando automaticamente o cabeçalho `Authorization: Bearer <token>` quando existe sessão e exibindo alerta em respostas `401`.
* **`js/auth.js`:** gerencia usuários locais no `localStorage` (`usuarios_locais`), leitura do usuário atual (`obterUsuarioAtual()`), visibilidade de elementos (`.somente-logado`, `.somente-admin`, `.somente-visitante`), injeção do menu do perfil no `<header> <nav>`, alternância de tema e fluxos de login/cadastro.
* **`js/geolocalizacao.js`:** implementa `calcularDistanciaKm(lat1, lon1, lat2, lon2)` (fórmula de Haversine com raio terrestre de `6371` km) e `buscarPontoMaisProximo(pontosComCoordenadas, callbackResultado, callbackErro)` usando `navigator.geolocation.getCurrentPosition` (`enableHighAccuracy: true`, `timeout: 10000`).
* **`js/cadastrar_pontos.js`, `js/descartes.js` e `js/pdf.js`:** controlam o formulário de pontos (`#form-ponto`), o registro/tabela/gráfico de descartes (`#form-descarte`, `#lista-descartes`, `#grafico-descartes`) e a geração de PDF (`#btn-exportar-pdf`).

---

## Autenticação, Sessão e Interface Dinâmica

1. **Login (`login.html` + `js/auth.js`):**
* Tenta autenticar na API nas rotas `["/login", "/auth/login", "/token"]` via `POST` com `{ usuario, senha }`.
* Salva `token` e `usuario_logado` no `localStorage` e redireciona para `usuario.html` em caso de sucesso na API (ou no fallback local configurado).


2. **Menu do perfil no cabeçalho (`injetarMenuPerfil`):**
* Quando o usuário está autenticado, oculta o botão antigo `#btn-logout` (se presente) e injeta um avatar circular com a inicial do usuário e o nome exibido.
* Ao clicar no avatar, abre um menu suspenso com **Minha conta** (`usuario.html`), botão de **Tema escuro / Tema claro** (`#btn-alternar-tema`) e **Sair** (`#btn-logout-menu`), que limpa `token` e `usuario_logado` e retorna para `index.html`.


3. **Proteção de rotas de escrita:**
* No back-end, rotas de escrita (como `/pontos` e `/horarios`) usam `Depends(proteger_escrita)` quando `AUTH_OBRIGATORIA=true`; no front-end, `apiFetch` envia o token salvo na sessão.



---

## Tema Claro / Escuro e Geolocalização

### Tema Claro / Escuro

* Controlado por `obterTemaAtual()` e `aplicarTema(tema)` em `js/auth.js`, persistindo a escolha em `localStorage` sob a chave `tema_descarte_df` (`"claro"` ou `"escuro"`).
* Aplica as classes `tema-escuro` em `documentElement` e `body` e injeta/atualiza os estilos correspondentes ao carregar cada página (`DOMContentLoaded`) e ao clicar no botão do menu.

### Geolocalização e Ponto Mais Próximo

* Implementada em `js/geolocalizacao.js` por meio de `buscarPontoMaisProximo` e `calcularDistanciaKm`:
* Valida suporte a `navigator.geolocation` e filtra apenas pontos com coordenadas numéricas (`typeof p.lat === "number" && typeof p.lng === "number"`).
* Consulta a posição do usuário com `enableHighAccuracy: true` e `timeout: 10000`, calcula a distância em quilômetros até cada ponto válido e retorna o ponto de menor distância junto com `{ lat: userLat, lng: userLng }`.


* Caso o navegador não suporte geolocalização, não haja coordenadas válidas carregadas ou a permissão seja negada (`err.message`), o callback de erro dispara a mensagem correspondente; é necessário liberar a permissão de localização do site no navegador e recarregar a página.

---

## Integração com a API

* O front-end comunica-se com o back-end por meio de `CONFIG.API_BASE_URL` (em produção, apontando para a instância hospedada na Render).
* Todas as requisições JSON passam por `apiFetch`, que trata respostas `204` (`null`), faz parse seguro de JSON e dispara erro com o `detail` da API ou código HTTP quando `!response.ok`.
* É indispensável que o back-end tenha o **CORS** configurado para aceitar requisições da origem onde o front-end está hospedado.

---

## Execução e Deploy

### Execução Local

* Sirva a pasta `frontend/` por um servidor HTTP local (como Live Server no VS Code, `npx serve` ou `python -m http.server`) para evitar restrições de `file://` em requisições e geolocalização.
* Ajuste `CONFIG.API_BASE_URL` em `js/config.js` caso aponte para uma instância local da API em vez da URL de produção.

### Deploy e Atualização de Cache

* Ao publicar novas versões no serviço de hospedagem, aguarde a conclusão do build/deploy.
* Após atualizar arquivos `.html`, `.css` ou `.js`, execute um *hard reload* (`Ctrl + Shift + R`) no navegador para garantir que o código mais recente seja carregado sem cache antigo.

```

```