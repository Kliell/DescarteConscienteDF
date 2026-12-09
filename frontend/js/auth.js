function estaLogado() {
  return Boolean(obterSessao());
}

function atualizarInterfaceAuth() {
  const logado = estaLogado();
  const sessao = obterSessao();

  document.querySelectorAll(".somente-admin").forEach((el) => {
    el.style.display = logado ? "" : "none";
  });

  document.querySelectorAll(".somente-visitante").forEach((el) => {
    el.style.display = logado ? "none" : "";
  });

  const infoUsuario = document.getElementById("usuario-logado-info");
  if (infoUsuario) {
    infoUsuario.textContent = logado ? `Admin: ${sessao.usuario || "Conectado"}` : "";
  }
}

function encerrarSessao() {
  localStorage.removeItem(CONFIG.STORAGE_TOKEN_KEY);
  atualizarInterfaceAuth();
  window.location.href = "index.html";
}

document.addEventListener("DOMContentLoaded", () => {
  atualizarInterfaceAuth();

  const btnLogout = document.getElementById("btn-logout");
  if (btnLogout) {
    btnLogout.addEventListener("click", (e) => {
      e.preventDefault();
      encerrarSessao();
    });
  }

  const formLogin = document.getElementById("form-login");
  const msgLogin = document.getElementById("msg-login");

  if (formLogin) {
    formLogin.addEventListener("submit", async (e) => {
      e.preventDefault();
      const usuario = document.getElementById("login-usuario").value.trim();
      const senha = document.getElementById("login-senha").value.trim();

      if (!usuario || !senha) {
        msgLogin.textContent = "Preencha usuário e senha.";
        msgLogin.className = "alerta alerta-erro";
        msgLogin.style.display = "block";
        return;
      }

      try {
        const resposta = await apiFetch("/login", {
          method: "POST",
          body: JSON.stringify({ usuario, senha }),
        });

        localStorage.setItem(
          CONFIG.STORAGE_TOKEN_KEY,
          JSON.stringify({
            usuario: resposta?.usuario || usuario,
            token: resposta?.access_token || resposta?.token || "autenticado",
          })
        );

        msgLogin.textContent = "Login realizado! Redirecionando...";
        msgLogin.className = "alerta alerta-sucesso";
        msgLogin.style.display = "block";

        setTimeout(() => {
          window.location.href = "index.html";
        }, 800);
      } catch (erro) {
        msgLogin.textContent = erro.message;
        msgLogin.className = "alerta alerta-erro";
        msgLogin.style.display = "block";
      }
    });
  }
});