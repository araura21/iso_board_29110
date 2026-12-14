// Dibuja con Chart.js cada <canvas data-grafico> a partir del JSON que indica data-fuente.
// Los datos llegan ya calculados desde el servidor; aquí solo se presentan.
(function () {
  if (typeof Chart === "undefined") return;

  // Mismos colores que las marcas C, P, NC, NA y sin respuesta de app.css.
  const COLORES = ["#1b6b3a", "#e0a526", "#b42318", "#5b6470", "#e3e6ea"];
  Chart.defaults.font.family = getComputedStyle(document.body).fontFamily;
  Chart.defaults.color = "#4a525c";
  Chart.defaults.borderColor = "#e3e6ea";

  document.querySelectorAll("canvas[data-grafico]").forEach(function (canvas) {
    const datos = JSON.parse(document.getElementById(canvas.dataset.fuente).textContent);
    const tipo = canvas.dataset.grafico;
    const esPorcentaje = canvas.dataset.porcentaje === "1";
    const esCircular = tipo === "doughnut" || tipo === "pie";

    const opciones = { responsive: true, plugins: { legend: { display: esCircular, position: "bottom", labels: { boxWidth: 12, boxHeight: 12 } } } };
    if (esPorcentaje) {
      opciones.scales = { y: { min: 0, max: 100, ticks: { callback: (v) => v + " %" } } };
    }

    new Chart(canvas, {
      type: tipo,
      data: {
        labels: datos.etiquetas,
        datasets: [{
          label: canvas.dataset.titulo,
          data: datos.valores,
          backgroundColor: esCircular ? COLORES : "#1f4e8c",
          borderColor: esCircular ? "#ffffff" : "#1f4e8c",
          borderWidth: esCircular ? 2 : 2,
          pointBackgroundColor: "#d52b1e",
          maxBarThickness: 64,
          spanGaps: true,
        }],
      },
      options: opciones,
    });
  });
})();
