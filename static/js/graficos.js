// Dibuja con Chart.js cada <canvas data-grafico> a partir del JSON que indica data-fuente.
// Los datos llegan ya calculados desde el servidor; aquí solo se presentan.
(function () {
  if (typeof Chart === "undefined") return;

  const COLORES = ["#198754", "#0dcaf0", "#dc3545", "#6c757d", "#adb5bd"];

  document.querySelectorAll("canvas[data-grafico]").forEach(function (canvas) {
    const datos = JSON.parse(document.getElementById(canvas.dataset.fuente).textContent);
    const tipo = canvas.dataset.grafico;
    const esPorcentaje = canvas.dataset.porcentaje === "1";
    const esCircular = tipo === "doughnut" || tipo === "pie";

    const opciones = { responsive: true, plugins: { legend: { display: esCircular } } };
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
          backgroundColor: esCircular ? COLORES : "#0d6efd",
          borderColor: "#0d6efd",
          spanGaps: true,
        }],
      },
      options: opciones,
    });
  });
})();
