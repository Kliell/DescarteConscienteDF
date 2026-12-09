document.addEventListener("DOMContentLoaded", () => {
  if (typeof estaLogado === "function" && !estaLogado()) {
    alert("Você precisa fazer login para cadastrar ou editar pontos.");
    window.location.href = "login.html";
    return;
  }

  const form = document.getElementById("form-ponto");
  const tituloPagina = document.getElementById("titulo-formulario");
  const inputNome = document.getElementById("nome");
  const inputEndereco = document.getElementById("endereco");
  const selectRegiao = document.getElementById("regiao_id");
  const inputTipos = document.getElementById("tipos_aceitos");
  const inputContato = document.getElementById("contato");
  const inputFonte = document.getElementById("fonte");
  const msgFeedback = document.getElementById("msg-feedback");

  const urlParams = new URLSearchParams(window.location.search);
  const pontoId = urlParams.get("id");

  function exibirFeedback(texto, tipo = "erro") {
    if (!msgFeedback) return;
    msgFeedback.textContent = texto;
    msgFeedback.className = `alerta alerta-${tipo}`;
    msgFeedback.style.display = "block";
  }

  async function carregarRegioes() {
    try {
      const regioes = await apiFetch("/regioes");
      selectRegiao.innerHTML = '<option value="">Selecione uma região...</option>';
      regioes.forEach((regiao) => {
        const option = document.createElement("option");
        option.value = regiao.id;
        option.textContent = regiao.nome;
        selectRegiao.appendChild(option);
      });
    } catch (erro) {
      exibirFeedback(`Erro ao carregar regiões: ${erro.message}`, "erro");
    }
  }

  async function carregarDadosParaEdicao() {
    if (!pontoId) return;
    if (tituloPagina) tituloPagina.textContent = "Editar Ponto de Descarte";

    try {
      const ponto = await apiFetch(`/pontos/${pontoId}`);
      inputNome.value = ponto.nome || "";
      inputEndereco.value = ponto.endereco || "";
      selectRegiao.value = ponto.regiao_id || "";
      inputContato.value = ponto.contato || "";
      if (inputFonte) inputFonte.value = ponto.fonte || "";

      if (Array.isArray(ponto.tipos_residuo) && ponto.tipos_residuo.length > 0) {
        inputTipos.value = ponto.tipos_residuo.map((t) => t.tipo_residuo).join(", ");
      } else {
        inputTipos.value = ponto.tipos_aceitos || ponto.tipo_residuo || "";
      }
    } catch (erro) {
      exibirFeedback(`Erro ao carregar ponto: ${erro.message}`, "erro");
    }
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    msgFeedback.style.display = "none";

    const nome = inputNome.value.trim();
    const endereco = inputEndereco.value.trim();
    const regiao_id = Number(selectRegiao.value);
    const tipos = inputTipos.value.trim();
    const contato = inputContato.value.trim();
    const fonte = inputFonte ? inputFonte.value.trim() : "";

    if (!nome || !endereco || !regiao_id || !tipos) {
      exibirFeedback("Preencha todos os campos obrigatórios (Nome, Endereço, Região e Materiais).", "erro");
      return;
    }

    if (inputFonte && !fonte) {
      exibirFeedback("Informe a fonte oficial da informação (ex: SLU-DF, Green Eletron).", "erro");
      return;
    }

    const payload = {
      nome,
      endereco,
      regiao_id,
      tipos_aceitos: tipos,
      contato: contato || null,
      fonte,
    };


    // const payload = {
    //   nome,
    //   endereco,
    //   regiao_id,
    //   tipo_residuo: tipos,
    //   contato: contato || null,
    //   fonte: fonte || null,
    // };

    try {
      if (pontoId) {
        await apiFetch(`/pontos/${pontoId}`, {
          method: "PUT",
          body: JSON.stringify(payload),
        });
        exibirFeedback("Ponto atualizado com sucesso! Redirecionando...", "sucesso");
      } else {
        await apiFetch("/pontos", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        exibirFeedback("Ponto cadastrado com sucesso! Redirecionando...", "sucesso");
      }

      setTimeout(() => {
        window.location.href = "index.html";
      }, 1200);
    } catch (erro) {
      exibirFeedback(`Erro ao salvar: ${erro.message}`, "erro");
    }
  });

  carregarRegioes().then(carregarDadosParaEdicao);
});