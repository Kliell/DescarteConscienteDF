function obterSessao() {
  try {
    const raw = localStorage.getItem(CONFIG.STORAGE_TOKEN_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

async function apiFetch(endpoint, options = {}) {
  const url = `${CONFIG.API_BASE_URL}${endpoint}`;
  const sessao = obterSessao();

  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  if (sessao?.token) {
    headers["Authorization"] = `Bearer ${sessao.token}`;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const detalhe =
      typeof data?.detail === "string"
        ? data.detail
        : `Erro HTTP ${response.status} ao acessar ${endpoint}`;
    throw new Error(detalhe);
  }

  return data;
}