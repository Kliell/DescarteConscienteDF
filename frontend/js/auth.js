function estaLogado() {
  return Boolean(obterSessao());
}

function atualizarInterfaceAuth() {
  const logado = estaLogado();
  const sessao = obterSessao();

  document.querySelectorAll(".somente-admin, .somente-logado").forEach((el) => {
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

  // --- LOGIN ---
  const formLogin = document.getElementById("form-login");
  const msgLogin = document.getElementById("msg-login");

  if (formLogin) {
    formLogin.addEventListener("submit", async (e) => {
      e.preventDefault();
      const usuario = document.getElementById("login-usuario").value.trim();
      const senha = document.getElementById("login-senha").value.trim();

      if (!usuario || !senha) {
        msgLogin.textContent = "Preencha usuário e senha.";
        msgLogin.className = "mensagem-erro";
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
        msgLogin.className = "mensagem-sucesso";
        msgLogin.style.display = "block";

        setTimeout(() => {
          window.location.href = "index.html";
        }, 800);
      } catch (erro) {
        msgLogin.textContent = erro.message;
        msgLogin.className = "mensagem-erro";
        msgLogin.style.display = "block";
      }
    });
  }

  // --- CADASTRO DE USUÁRIO ---
  const formCadastro = document.getElementById("form-cadastro");
  const msgCadastro = document.getElementById("msg-cadastro");

  if (formCadastro) {
    formCadastro.addEventListener("submit", async (e) => {
      e.preventDefault();
      const usuario = document.getElementById("cad-usuario").value.trim();
      const senha = document.getElementById("cad-senha").value.trim();
      const confirmarSenha = document.getElementById("cad-confirmar-senha").value.trim();

      if (!usuario || !senha) {
        msgCadastro.textContent = "Preencha usuário e senha.";
        msgCadastro.className = "mensagem-erro";
        msgCadastro.style.display = "block";
        return;
      }

      if (senha !== confirmarSenha) {
        msgCadastro.textContent = "As senhas não coincidem.";
        msgCadastro.className = "mensagem-erro";
        msgCadastro.style.display = "block";
        return;
      }

      try {
        try {
          await apiFetch("/usuarios", {
            method: "POST",
            body: JSON.stringify({ usuario, senha }),
          });
        } catch (errRota) {
          if (errRota.message.includes("404")) {
            await apiFetch("/cadastro", {
              method: "POST",
              body: JSON.stringify({ usuario, senha }),
            });
          } else {
            throw errRota;
          }
        }

        msgCadastro.textContent = "Conta criada com sucesso! Redirecionando para o login...";
        msgCadastro.className = "mensagem-sucesso";
        msgCadastro.style.display = "block";

        setTimeout(() => {
          window.location.href = "login.html";
        }, 1200);
      } catch (erro) {
        msgCadastro.textContent = erro.message;
        msgCadastro.className = "mensagem-erro";
        msgCadastro.style.display = "block";
      }
    });
  }
});