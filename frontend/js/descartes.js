document.addEventListener("DOMContentLoaded", () => {
  const formDescarte = document.getElementById("form-descarte");
  const msgDescarte = document.getElementById("msg-descarte");
  const totalGeralEl = document.getElementById("total-descartado");
  const graficoContainer = document.getElementById("grafico-descartes");

  async function carregarEstatisticas() {
    if (!totalGeralEl && !graficoContainer) return;

    try {
      const stats = await apiFetch("/estatisticas");
      const totalKg = Number(stats?.total_quilos ?? stats?.total_kg ?? 0);

      if (totalGeralEl) {
        totalGeralEl.textContent = `${totalKg.toFixed(2)} kg`;
      }

      if (graficoContainer) {
        let entradas = [];
        if (Array.isArray(stats?.por_tipo)) {
          entradas = stats.por_tipo.map((item) => [item.tipo, Number(item.quilos || 0)]);
        } else if (stats?.por_tipo && typeof stats.por_tipo === "object") {
          entradas = Object.entries(stats.por_tipo).map(([tipo, kg]) => [tipo, Number(kg || 0)]);
        }

        if (entradas.length === 0) {
          graficoContainer.innerHTML = "<p>Nenhum descarte registrado ainda.</p>";
          return;
        }

        const maiorValor = Math.max(...entradas.map(([, kg]) => kg), 1);
        graficoContainer.innerHTML = "";

        entradas.forEach(([tipo, kg]) => {
          const percentual = Math.round((kg / maiorValor) * 100);
          const linha = document.createElement("div");
          linha.className = "barra-item";
          linha.innerHTML = `
            <div class="barra-label">
              <span>${tipo}</span>
              <strong>${kg.toFixed(2)} kg</strong>
            </div>
            <div class="barra-fundo">
              <div class="barra-preenchimento" style="width: ${percentual}%"></div>
            </div>
          `;
          graficoContainer.appendChild(linha);
        });
      }
    } catch (erro) {
      if (graficoContainer) {
        graficoContainer.innerHTML = `<p>Não foi possível carregar estatísticas: ${erro.message}</p>`;
      }
    }
  }

  if (formDescarte) {
    formDescarte.addEventListener("submit", async (e) => {
      e.preventDefault();
      const tipo = document.getElementById("descarte-tipo").value.trim();
      const quilos = parseFloat(document.getElementById("descarte-quilos").value);
      const data = document.getElementById("descarte-data").value;

      if (!tipo || isNaN(quilos) || quilos <= 0 || !data) {
        msgDescarte.textContent = "Informe o tipo, uma quantidade válida (> 0 kg) e a data.";
        msgDescarte.className = "alerta alerta-erro";
        msgDescarte.style.display = "block";
        return;
      }

      try {
        await apiFetch("/descartes", {
          method: "POST",
          body: JSON.stringify({ tipo, quilos, data }),
        });

        msgDescarte.textContent = "Descarte registrado com sucesso!";
        msgDescarte.className = "alerta alerta-sucesso";
        msgDescarte.style.display = "block";
        formDescarte.reset();
        await carregarEstatisticas();
      } catch (erro) {
        msgDescarte.textContent = `Erro ao registrar: ${erro.message}`;
        msgDescarte.className = "alerta alerta-erro";
        msgDescarte.style.display = "block";
      }
    });
  }

  carregarEstatisticas();
});