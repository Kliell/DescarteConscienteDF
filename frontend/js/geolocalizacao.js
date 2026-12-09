function calcularDistanciaKm(lat1, lon1, lat2, lon2) {
  const R = 6371;
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLon = ((lon2 - lon1) * Math.PI) / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos((lat1 * Math.PI) / 180) *
      Math.cos((lat2 * Math.PI) / 180) *
      Math.sin(dLon / 2) *
      Math.sin(dLon / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}

function buscarPontoMaisProximo(pontosComCoordenadas, callbackResultado, callbackErro) {
  if (!navigator.geolocation) {
    callbackErro("Seu navegador não suporta geolocalização.");
    return;
  }

  const validos = pontosComCoordenadas.filter(
    (p) => typeof p.lat === "number" && typeof p.lng === "number"
  );

  if (validos.length === 0) {
    callbackErro("Ainda não há coordenadas carregadas para calcular a distância.");
    return;
  }

  navigator.geolocation.getCurrentPosition(
    (pos) => {
      const userLat = pos.coords.latitude;
      const userLng = pos.coords.longitude;

      let maisProximo = null;
      let menorDistancia = Infinity;

      validos.forEach((ponto) => {
        const dist = calcularDistanciaKm(userLat, userLng, ponto.lat, ponto.lng);
        if (dist < menorDistancia) {
          menorDistancia = dist;
          maisProximo = { ...ponto, distanciaKm: dist };
        }
      });

      callbackResultado(maisProximo, { lat: userLat, lng: userLng });
    },
    (err) => {
      callbackErro(`Não foi possível obter sua localização (${err.message}).`);
    },
    { enableHighAccuracy: true, timeout: 10000 }
  );
}