function obterSessao() {
  try {
    const raw = localStorage.getItem(CONFIG.STORAGE_TOKEN_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed?.token) return parsed;
    }
  } catch {
  }

  const tokenDireto = localStorage.getItem("token");
  const usuarioDireto = localStorage.getItem("usuario_logado");
  if (tokenDireto) {
    return { token: tokenDireto, usuario: usuarioDireto };
  }
  return null;
}

function limparSessao() {
  localStorage.removeItem(CONFIG.STORAGE_TOKEN_KEY);
  localStorage.removeItem("token");
  localStorage.removeItem("usuario_logado");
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
    if (response.status === 401) {
      limparSessao();
      alert("Acesso negado: faça login para realizar esta ação.");
    }
    const detalhe =
      typeof data?.detail === "string"
        ? data.detail
        : `Erro HTTP ${response.status} ao acessar ${endpoint}`;
    throw new Error(detalhe);
  }

  return data;
}