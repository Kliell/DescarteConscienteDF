
let pontosAtuais = [];

const PONTOS_PESQUISA_OFICIAL = [
  { id: 101, nome: "Centro Cultural Banco do Brasil (CCBB)", endereco: "Trecho 2, Asa Sul", regiao_id: 1, regiao: { nome: "Plano Piloto" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.7745, longitude: -47.8294 },
  { id: 102, nome: "Shopping Conjunto Nacional", endereco: "SDN, lote único, s/n, Asa Norte", regiao_id: 1, regiao: { nome: "Plano Piloto" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.7916, longitude: -47.8829 },
  { id: 103, nome: "Sesc 504 Sul", endereco: "CRS 504, Bloco A, s/n, Asa Sul", regiao_id: 1, regiao: { nome: "Plano Piloto" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8058, longitude: -47.9012 },
  { id: 104, nome: "Senado Federal – Senado Verde", endereco: "Praça dos Três Poderes, s/n", regiao_id: 1, regiao: { nome: "Plano Piloto" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.7997, longitude: -47.8641 },
  { id: 105, nome: "Administração Regional do Gama", endereco: "Área Especial, s/n, Gama Leste", regiao_id: 2, regiao: { nome: "Gama" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -16.0175, longitude: -48.0598 },
  { id: 106, nome: "Programando o Futuro – Sede", endereco: "QI 06, lote 20/80, Setor de Indústria, Gama Leste", regiao_id: 2, regiao: { nome: "Gama" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -16.0211, longitude: -48.0532 },
  { id: 107, nome: "SESI/SENAI Gama", endereco: "Praça 2, Área Especial SENAI, 2, Setor Sul", regiao_id: 2, regiao: { nome: "Gama" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -16.0268, longitude: -48.0645 },
  { id: 108, nome: "Universidade de Brasília – Campus Gama", endereco: "Setor Leste, Projeção A, Gama Leste", regiao_id: 2, regiao: { nome: "Gama" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.9896, longitude: -48.0444 },
  { id: 109, nome: "Casas Bahia Planaltina", endereco: "Setor de Hotéis e Diversões, 07/08/09", regiao_id: 6, regiao: { nome: "Planaltina" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.6172, longitude: -47.6548 },
  { id: 110, nome: "Laboratório Águas Emendadas", endereco: "Quadra 3, Conjunto D, lote 1, SRL, Vila Buritis", regiao_id: 6, regiao: { nome: "Planaltina" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.6234, longitude: -47.6612 },
  { id: 111, nome: "Universidade de Brasília – Campus Planaltina", endereco: "Vila Nossa Senhora de Fátima", regiao_id: 6, regiao: { nome: "Planaltina" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.6009, longitude: -47.6584 },
  { id: 112, nome: "Sesc Ceilândia Norte", endereco: "QNN 27, s/n, Ceilândia Norte", regiao_id: 9, regiao: { nome: "Ceilândia" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8089, longitude: -48.1112 },
  { id: 113, nome: "Edusesc Ceilândia Norte", endereco: "QNN 27, s/n, Ceilândia Norte", regiao_id: 9, regiao: { nome: "Ceilândia" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8095, longitude: -48.1120 },
  { id: 114, nome: "Estação Ceilândia Sul – Metrô", endereco: "Setor N, QNN 16, Conjunto P", regiao_id: 9, regiao: { nome: "Ceilândia" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8398, longitude: -48.1185 },
  { id: 115, nome: "Sesc Guará", endereco: "QE 4, Área Especial A, s/n, Guará I", regiao_id: 10, regiao: { nome: "Guará" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8145, longitude: -47.9812 },
  { id: 116, nome: "Estação Guará – Metrô", endereco: "QE 22, Guará I", regiao_id: 10, regiao: { nome: "Guará" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8264, longitude: -47.9821 },
  { id: 117, nome: "Leroy Merlin", endereco: "SMAS, Trecho 1, Zona Industrial, Guará", regiao_id: 10, regiao: { nome: "Guará" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8312, longitude: -47.9548 },
  { id: 118, nome: "McDonald's (Instituto Levo)", endereco: "Rua das Pitangueiras, 16", regiao_id: 20, regiao: { nome: "Águas Claras" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8361, longitude: -48.0265 },
  { id: 119, nome: "Estação Águas Claras – Metrô", endereco: "Av. das Araucárias, 1835/2005", regiao_id: 20, regiao: { nome: "Águas Claras" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8394, longitude: -48.0278 },
  { id: 120, nome: "Estação Arniqueiras – Metrô", endereco: "Entre a Rua 9 e 11 Sul, Av. Parque Águas Claras", regiao_id: 20, regiao: { nome: "Águas Claras" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8365, longitude: -48.0124 },
  { id: 121, nome: "Águas Claras Shopping", endereco: "Av. das Castanheiras, s/n, lotes 200 e 280, loja 01", regiao_id: 20, regiao: { nome: "Águas Claras" }, tipos_aceitos: "Informática, telefonia, áudio e vídeo, eletroeletrônicos, baterias e cabos", contato: "(61) 3559-1111", fonte: "https://www.programandoofuturo.org.br/descartar/", latitude: -15.8342, longitude: -48.0251 }
];

document.addEventListener("DOMContentLoaded", () => {
  const selectRegiao = document.getElementById("filtro-regiao");
  const inputTipo = document.getElementById("filtro-tipo");
  const btnFiltrar = document.getElementById("btn-filtrar");
  const btnLimpar = document.getElementById("btn-limpar");
  const btnMaisProximo = document.getElementById("btn-mais-proximo");
  const boxMaisProximo = document.getElementById("resultado-mais-proximo");
  const containerPontos = document.getElementById("lista-pontos");
  const msgStatus = document.getElementById("msg-status");

  const DIAS_SEMANA = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"];
  const COORDENADAS_REGIAO_DF = {
    "Plano Piloto": { lat: -15.7942, lng: -47.8825 },
    "Gama": { lat: -16.0175, lng: -48.0598 },
    "Planaltina": { lat: -15.6172, lng: -47.6548 },
    "Ceilândia": { lat: -15.8178, lng: -48.1069 },
    "Guará": { lat: -15.8264, lng: -47.9821 },
    "Águas Claras": { lat: -15.8361, lng: -48.0265 },
    "Taguatinga": { lat: -15.8333, lng: -48.0564 },
    "Sobradinho": { lat: -15.6536, lng: -47.7897 },
  };
  let mapaRegioes = {
    1: "Plano Piloto",
    2: "Gama",
    6: "Planaltina",
    9: "Ceilândia",
    10: "Guará",
    20: "Águas Claras"
  };
  let mapaLeaflet = null;
  let camadaMarcadores = null;

  function mostrarMensagem(texto, tipo = "info") {
    if (!msgStatus) return;
    msgStatus.textContent = texto;
    msgStatus.className = `alerta alerta-${tipo}`;
    msgStatus.style.display = texto ? "block" : "none";
  }

  function formatarHorarios(ponto) {
    if (Array.isArray(ponto.horarios) && ponto.horarios.length > 0) {
      return ponto.horarios
        .map((h) => {
          const dia = DIAS_SEMANA[h.dia_semana] ?? `Dia ${h.dia_semana}`;
          const abre = h.hora_abertura ? h.hora_abertura.slice(0, 5) : "--:--";
          const fecha = h.hora_fechamento ? h.hora_fechamento.slice(0, 5) : "--:--";
          return `${dia}: ${abre} às ${fecha}`;
        })
        .join(" | ");
    }
    return ponto.horario || "Não informado individualmente pela fonte";
  }

  function formatarMateriais(ponto) {
    if (Array.isArray(ponto.tipos_residuo) && ponto.tipos_residuo.length > 0) {
      return ponto.tipos_residuo.map((t) => t.tipo_residuo).join(", ");
    }
    return ponto.tipos_aceitos || ponto.tipo_residuo || "Resíduos eletroeletrônicos (Programando o Futuro)";
  }

  function gerarLinkGoogleMaps(ponto, nomeRegiao) {
    if (ponto.latitude && ponto.longitude) {
      return `https://www.google.com/maps/dir/?api=1&destination=${ponto.latitude},${ponto.longitude}`;
    }
    const destino = encodeURIComponent(
      `${ponto.nome}, ${ponto.endereco || ""}, ${nomeRegiao}, ${CONFIG.CIDADE_PADRAO}`
    );
    return `https://www.google.com/maps/dir/?api=1&destination=${destino}`;
  }

  function inicializarMapa() {
    const elMapa = document.getElementById("mapa");
    if (!elMapa || typeof L === "undefined") return;

    mapaLeaflet = L.map("mapa").setView(CONFIG.MAPA_CENTRO_DF, CONFIG.MAPA_ZOOM_INICIAL);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(mapaLeaflet);

    camadaMarcadores = L.layerGroup().addTo(mapaLeaflet);
  }

  async function resolverCoordenadas(ponto, nomeRegiao) {
    if (typeof ponto.latitude === "number" && typeof ponto.longitude === "number") {
      return { lat: ponto.latitude, lng: ponto.longitude };
    }

    const cacheKey = `geo_ponto_${ponto.id}`;
    const salvo = sessionStorage.getItem(cacheKey);
    if (salvo) return JSON.parse(salvo);

    try {
      const query = encodeURIComponent(`${ponto.endereco || ponto.nome}, ${nomeRegiao}, Brasília, DF`);
      const res = await fetch(`https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${query}`);
      const dados = await res.json();
      if (dados && dados[0]) {
        const coords = { lat: parseFloat(dados[0].lat), lng: parseFloat(dados[0].lon) };
        sessionStorage.setItem(cacheKey, JSON.stringify(coords));
        return coords;
      }
    } catch {
    }

    if (COORDENADAS_REGIAO_DF[nomeRegiao]) {
      return { ...COORDENADAS_REGIAO_DF[nomeRegiao], aproximada: true };
    }

    return null;
  }

  // async function resolverCoordenadas(ponto, nomeRegiao) {
  //   if (typeof ponto.latitude === "number" && typeof ponto.longitude === "number") {
  //     return { lat: ponto.latitude, lng: ponto.longitude };
  //   }

  //   const cacheKey = `geo_ponto_${ponto.id}`;
  //   const salvo = sessionStorage.getItem(cacheKey);
  //   if (salvo) return JSON.parse(salvo);

  //   try {
  //     const query = encodeURIComponent(`${ponto.endereco || ponto.nome}, ${nomeRegiao}, Brasília, DF`);
  //     const res = await fetch(`https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${query}`);
  //     const dados = await res.json();
  //     if (dados && dados[0]) {
  //       const coords = { lat: parseFloat(dados[0].lat), lng: parseFloat(dados[0].lon) };
  //       sessionStorage.setItem(cacheKey, JSON.stringify(coords));
  //       return coords;
  //     }
  //   } catch {
  //   }
  //   return null;
  // }

  async function atualizarMarcadoresMapa(lista) {
    if (!mapaLeaflet || !camadaMarcadores) return;
    camadaMarcadores.clearLayers();

    const bounds = [];
    for (const ponto of lista) {
      const coords = await resolverCoordenadas(ponto, ponto._nomeRegiao);
      if (coords) {
        ponto.lat = coords.lat;
        ponto.lng = coords.lng;
        const marker = L.marker([coords.lat, coords.lng]).bindPopup(`
          <strong>${ponto.nome}</strong><br>
          ${ponto.endereco || ""}<br>
          <a href="${ponto._linkRota}" target="_blank" rel="noopener">Como chegar</a>
        `);
        camadaMarcadores.addLayer(marker);
        bounds.push([coords.lat, coords.lng]);
      }
    }

    if (bounds.length > 0) {
      mapaLeaflet.fitBounds(bounds, { padding: [30, 30] });
    }
  }

  function preencherSelectRegioes(listaRegioes) {
    selectRegiao.innerHTML = '<option value="">Todas as regiões</option>';
    listaRegioes.forEach((regiao) => {
      mapaRegioes[regiao.id] = regiao.nome;
      const option = document.createElement("option");
      option.value = regiao.id;
      option.textContent = regiao.nome;
      selectRegiao.appendChild(option);
    });
  }

  async function carregarRegioes() {
    try {
      const regioes = await apiFetch("/regioes");
      if (Array.isArray(regioes) && regioes.length > 0) {
        preencherSelectRegioes(regioes);
        return;
      }
    } catch {
    }
    preencherSelectRegioes([
      { id: 1, nome: "Plano Piloto" },
      { id: 2, nome: "Gama" },
      { id: 6, nome: "Planaltina" },
      { id: 9, nome: "Ceilândia" },
      { id: 10, nome: "Guará" },
      { id: 20, nome: "Águas Claras" }
    ]);
  }

  function filtrarFallbackLocal() {
    const regiaoFiltro = selectRegiao.value;
    const tipoFiltro = inputTipo.value.trim().toLowerCase();

    return PONTOS_PESQUISA_OFICIAL.filter((p) => {
      const bateRegiao = !regiaoFiltro || String(p.regiao_id) === String(regiaoFiltro);
      const textoBusca = `${p.nome} ${p.endereco} ${p.tipos_aceitos} ${p.regiao.nome}`.toLowerCase();
      const bateTipo = !tipoFiltro || textoBusca.includes(tipoFiltro);
      return bateRegiao && bateTipo;
    });
  }

  async function renderizarPontos(pontos) {
    if (!pontos || pontos.length === 0) {
      pontosAtuais = [];
      containerPontos.innerHTML = "";
      mostrarMensagem("Nenhum ponto de descarte encontrado com esses filtros.", "aviso");
      return;
    }

    containerPontos.innerHTML = "";
    pontosAtuais = pontos.map((ponto) => {
      const nomeRegiao =
        ponto.regiao?.nome || mapaRegioes[ponto.regiao_id] || `Região #${ponto.regiao_id}`;
      const materiais = formatarMateriais(ponto);
      const horarios = formatarHorarios(ponto);
      const linkRota = gerarLinkGoogleMaps(ponto, nomeRegiao);

      return {
        ...ponto,
        _nomeRegiao: nomeRegiao,
        _materiais: materiais,
        _horarios: horarios,
        _linkRota: linkRota,
      };
    });

    pontosAtuais.forEach((ponto) => {
      const card = document.createElement("article");
      card.className = "card-ponto";
      card.id = `card-ponto-${ponto.id}`;
      card.innerHTML = `
        <div class="card-header">
          <h3>${ponto.nome}</h3>
          <span class="badge-regiao">${ponto._nomeRegiao}</span>
        </div>
        <p><strong>Endereço:</strong> ${ponto.endereco || "Não informado"}</p>
        <p><strong>Materiais aceitos:</strong> ${ponto._materiais}</p>
        <p><strong>Horário:</strong> ${ponto._horarios}</p>
        <p><strong>Contato:</strong> ${ponto.contato || "(61) 3559-1111 – organização gestora"}</p>
        <p><strong>Fonte:</strong> ${ponto.fonte || "Programando o Futuro"}</p>
        <div class="card-acoes">
          <a href="${ponto._linkRota}" target="_blank" rel="noopener" class="btn btn-rota">
            Como chegar
          </a>
          <a href="cadastrar_ponto.html?id=${ponto.id}" class="btn btn-editar somente-admin">
            Editar
          </a>
          <button type="button" class="btn btn-excluir somente-admin" data-id="${ponto.id}" data-nome="${ponto.nome}">
            Excluir
          </button>
        </div>
      `;
      containerPontos.appendChild(card);
    });

    if (typeof atualizarInterfaceAuth === "function") {
      atualizarInterfaceAuth();
    }

    document.querySelectorAll(".btn-excluir").forEach((btn) => {
      btn.addEventListener("click", () => {
        excluirPonto(btn.dataset.id, btn.dataset.nome);
      });
    });

    await atualizarMarcadoresMapa(pontosAtuais);
  }

  async function carregarPontos() {
    containerPontos.innerHTML = "<p>Carregando pontos de descarte...</p>";
    mostrarMensagem("");

    const params = new URLSearchParams();
    if (selectRegiao.value) params.append("regiao_id", selectRegiao.value);
    if (inputTipo.value.trim()) params.append("tipo", inputTipo.value.trim());

    const queryString = params.toString();
    const endpoint = queryString ? `/pontos?${queryString}` : "/pontos";

    try {
      const pontos = await apiFetch(endpoint);
      if (Array.isArray(pontos) && pontos.length > 0) {
        await renderizarPontos(pontos);
        return;
      }
    } catch {
    }

    const pontosLocais = filtrarFallbackLocal();
    await renderizarPontos(pontosLocais);
  }

  async function excluirPonto(id, nome) {
    const confirmou = window.confirm(
      `Tem certeza que deseja excluir o ponto "${nome}"? Essa ação não pode ser desfeita.`
    );
    if (!confirmou) return;

    try {
      await apiFetch(`/pontos/${id}`, { method: "DELETE" });
      mostrarMensagem(`Ponto "${nome}" excluído com sucesso!`, "sucesso");
      await carregarPontos();
    } catch (erro) {
      mostrarMensagem(`Não foi possível excluir: ${erro.message}`, "erro");
    }
  }

  btnMaisProximo?.addEventListener("click", () => {
    if (boxMaisProximo) {
      boxMaisProximo.style.display = "block";
      boxMaisProximo.textContent = "Obtendo sua localização...";
    }

    buscarPontoMaisProximo(
      pontosAtuais,
      (maisProximo, userCoords) => {
        if (boxMaisProximo) {
          boxMaisProximo.innerHTML = `
            <strong>Ponto mais próximo:</strong> ${maisProximo.nome} (${maisProximo._nomeRegiao}) —
            aprox. <strong>${maisProximo.distanciaKm.toFixed(1)} km</strong> de você.
            <a href="${maisProximo._linkRota}" target="_blank" rel="noopener" class="btn btn-rota">Traçar rota</a>
          `;
        }
        if (mapaLeaflet) {
          L.circleMarker([userCoords.lat, userCoords.lng], { radius: 8, color: "#1d4ed8" })
            .addTo(mapaLeaflet)
            .bindPopup("Você está aqui")
            .openPopup();
          mapaLeaflet.setView([maisProximo.lat, maisProximo.lng], 14);
        }
      },
      (erroTexto) => {
        if (boxMaisProximo) boxMaisProximo.textContent = erroTexto;
      }
    );
  });

  btnFiltrar?.addEventListener("click", (e) => {
    e.preventDefault();
    carregarPontos();
  });

  btnLimpar?.addEventListener("click", () => {
    selectRegiao.value = "";
    inputTipo.value = "";
    carregarPontos();
  });

  inicializarMapa();
  carregarRegioes().then(carregarPontos);
});