document.addEventListener("DOMContentLoaded", () => {
  const btnGerarPdf = document.getElementById("btn-gerar-pdf");
  if (!btnGerarPdf) return;

  btnGerarPdf.addEventListener("click", () => {
    if (typeof window.jspdf === "undefined") {
      alert("Biblioteca jsPDF não carregada na página.");
      return;
    }

    if (!pontosAtuais || pontosAtuais.length === 0) {
      alert("Não há pontos listados para exportar no PDF.");
      return;
    }

    const { jsPDF } = window.jspdf;
    const doc = new jsPDF();

    doc.setFontSize(16);
    doc.text("Descarte Consciente DF - Pontos de Coleta", 14, 18);

    doc.setFontSize(10);
    doc.text(`Gerado em: ${new Date().toLocaleDateString("pt-BR")} | Total: ${pontosAtuais.length} ponto(s)`, 14, 25);

    let y = 35;

    pontosAtuais.forEach((ponto, index) => {
      if (y > 265) {
        doc.addPage();
        y = 20;
      }

      doc.setFont("helvetica", "bold");
      doc.setFontSize(11);
      doc.text(`${index + 1}. ${ponto.nome} (${ponto._nomeRegiao})`, 14, y);
      y += 6;

      doc.setFont("helvetica", "normal");
      doc.setFontSize(9);
      doc.text(`Endereço: ${ponto.endereco || "Não informado"}`, 18, y);
      y += 5;
      doc.text(`Materiais: ${ponto._materiais}`, 18, y);
      y += 5;
      doc.text(`Horário: ${ponto._horarios} | Fonte: ${ponto.fonte || "Não informada"}`, 18, y);
      y += 9;
    });

    doc.save("pontos-descarte-df.pdf");
  });
});