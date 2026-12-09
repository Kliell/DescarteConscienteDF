let pontosAtuais = [];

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
  let mapaRegioes = {};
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
    return ponto.horario || "Horário não informado";
  }

  function formatarMateriais(ponto) {
    if (Array.isArray(ponto.tipos_residuo) && ponto.tipos_residuo.length > 0) {
      return ponto.tipos_residuo.map((t) => t.tipo_residuo).join(", ");
    }
    return ponto.tipos_aceitos || ponto.tipo_residuo || "Não especificado";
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
    return null;
  }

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

  async function carregarRegioes() {
    try {
      const regioes = await apiFetch("/regioes");
      selectRegiao.innerHTML = '<option value="">Todas as regiões</option>';
      regioes.forEach((regiao) => {
        mapaRegioes[regiao.id] = regiao.nome;
        const option = document.createElement("option");
        option.value = regiao.id;
        option.textContent = regiao.nome;
        selectRegiao.appendChild(option);
      });
    } catch (erro) {
      mostrarMensagem(`Erro ao carregar regiões: ${erro.message}`, "erro");
    }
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
          <p><strong>Contato:</strong> ${ponto.contato || "Não informado"}</p>
          <p><strong>Fonte:</strong> ${ponto.fonte || "Não informada"}</p>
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
    } catch (erro) {
      containerPontos.innerHTML = "";
      mostrarMensagem(`Erro ao buscar pontos: ${erro.message}`, "erro");
    }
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