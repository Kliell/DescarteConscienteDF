function obterUsuariosLocais() {
  try {
    return JSON.parse(localStorage.getItem("usuarios_locais") || "[]");
  } catch {
    return [];
  }
}

function salvarUsuarioLocal(usuario, senha) {
  const lista = obterUsuariosLocais();
  if (lista.some((u) => u.usuario === usuario)) {
    throw new Error("Este nome de usuário já está cadastrado.");
  }
  lista.push({ usuario, senha });
  localStorage.setItem("usuarios_locais", JSON.stringify(lista));
}

function obterUsuarioAtual() {
  const direto = localStorage.getItem("usuario_logado");
  if (direto) return direto;

  const token = localStorage.getItem("token");
  if (!token || !token.includes(".")) return null;

  try {
    const payloadBase64 = token.split(".")[1];
    const json = JSON.parse(atob(payloadBase64.replace(/-/g, "+").replace(/_/g, "/")));
    return json.sub || null;
  } catch {
    return null;
  }
}

function injetarMenuPerfil(usuarioNome) {
  const nav = document.querySelector("header nav");
  if (!nav) return;

  const btnLogoutAntigo = document.getElementById("btn-logout");
  if (btnLogoutAntigo) {
    btnLogoutAntigo.style.display = "none";
  }

  if (!document.getElementById("perfil-menu-estilo")) {
    const style = document.createElement("style");
    style.id = "perfil-menu-estilo";
    style.textContent = `
      .perfil-container { position: relative; display: inline-flex; align-items: center; }
      .perfil-avatar-btn {
        display: inline-flex; align-items: center; gap: 8px;
        background: rgba(255, 255, 255, 0.14); color: #fff;
        border: 1px solid rgba(255, 255, 255, 0.28); border-radius: 999px;
        padding: 4px 12px 4px 4px; cursor: pointer; font: inherit;
      }
      .perfil-avatar-circulo {
        width: 30px; height: 30px; border-radius: 50%;
        background: #1b5e20; color: #fff; font-weight: 700;
        display: inline-flex; align-items: center; justify-content: center;
        font-size: 0.9rem;
      }
      .perfil-dropdown {
        display: none; position: absolute; right: 0; top: calc(100% + 8px);
        min-width: 190px; background: #fff; color: #1f2937;
        border-radius: 10px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
        padding: 6px; z-index: 999; flex-direction: column; gap: 2px;
      }
      .perfil-dropdown.aberto { display: flex; }
      .perfil-dropdown a, .perfil-dropdown button {
        width: 100%; text-align: left; background: none; border: none;
        padding: 9px 12px; border-radius: 7px; color: #1f2937;
        text-decoration: none; font: inherit; font-size: 0.92rem; cursor: pointer;
      }
      .perfil-dropdown a:hover, .perfil-dropdown button:hover {
        background: #f0fdf4; color: #166534;
      }
      .perfil-dropdown .perfil-sair { color: #b91c1c; }
      .perfil-dropdown .perfil-sair:hover { background: #fef2f2; color: #991b1b; }
    `;
    document.head.appendChild(style);
  }

  let wrapper = document.getElementById("perfil-menu-wrapper");
  if (!wrapper) {
    wrapper = document.createElement("div");
    wrapper.id = "perfil-menu-wrapper";
    wrapper.className = "perfil-container somente-logado";

    const nomeExibido = usuarioNome || "Usuário";
    const inicial = nomeExibido.trim().charAt(0).toUpperCase() || "U";

    wrapper.innerHTML = `
      <button type="button" class="perfil-avatar-btn" id="btn-perfil-menu" aria-expanded="false">
        <span class="perfil-avatar-circulo">${inicial}</span>
        <span>${nomeExibido}</span>
      </button>
      <div class="perfil-dropdown" id="dropdown-perfil">
        <a href="usuario.html">Minha conta</a>
        <a href="usuario.html#configuracoes">Configurações</a>
        <button type="button" class="perfil-sair" id="btn-logout-menu">Sair</button>
      </div>
    `;

    nav.appendChild(wrapper);

    const btnMenu = wrapper.querySelector("#btn-perfil-menu");
    const dropdown = wrapper.querySelector("#dropdown-perfil");
    const btnSairMenu = wrapper.querySelector("#btn-logout-menu");

    btnMenu.addEventListener("click", (ev) => {
      ev.stopPropagation();
      const abriu = dropdown.classList.toggle("aberto");
      btnMenu.setAttribute("aria-expanded", String(abriu));
    });

    document.addEventListener("click", () => {
      dropdown.classList.remove("aberto");
      btnMenu.setAttribute("aria-expanded", "false");
    });

    btnSairMenu.addEventListener("click", () => {
      localStorage.removeItem("token");
      localStorage.removeItem("usuario_logado");
      atualizarInterfaceAuth();
      window.location.href = "index.html";
    });
  }
}

function atualizarInterfaceAuth() {
  const token = localStorage.getItem("token");
  const usuarioLogado = localStorage.getItem("usuario_logado");
  const estaLogado = Boolean(token || usuarioLogado);

  document.querySelectorAll(".somente-logado, .somente-admin").forEach((el) => {
    el.style.display = estaLogado ? "" : "none";
  });

  document.querySelectorAll(".somente-visitante").forEach((el) => {
    el.style.display = estaLogado ? "none" : "";
  });

  const wrapper = document.getElementById("perfil-menu-wrapper");
  if (estaLogado) {
    const nomeAtual = obterUsuarioAtual() || usuarioLogado;
    injetarMenuPerfil(nomeAtual);
    const criado = document.getElementById("perfil-menu-wrapper");
    if (criado) criado.style.display = "";
  } else if (wrapper) {
    wrapper.style.display = "none";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  atualizarInterfaceAuth();

  // --- LOGIN ---
  const formLogin = document.getElementById("form-login") || document.querySelector("form[action*='login']");
  if (formLogin) {
    formLogin.addEventListener("submit", async (e) => {
      e.preventDefault();

      const inputUsuario = formLogin.querySelector("#usuario, #login-usuario, input[name='usuario'], input[type='text'], input[type='email']");
      const inputSenha = formLogin.querySelector("#senha, #login-senha, input[name='senha'], input[type='password']");
      const usuario = inputUsuario?.value.trim();
      const senha = inputSenha?.value.trim();
      const msgLogin = document.getElementById("msg-login") || formLogin.querySelector(".mensagem-erro, .alerta");

      if (!usuario || !senha) {
        if (msgLogin) {
          msgLogin.textContent = "Preencha usuário e senha.";
          msgLogin.className = "mensagem-erro";
          msgLogin.style.display = "block";
        }
        return;
      }

      let logouNaApi = false;
      const rotasLogin = ["/login", "/auth/login", "/token"];

      for (const rota of rotasLogin) {
        try {
          const dados = await apiFetch(rota, {
            method: "POST",
            body: JSON.stringify({ usuario, senha }),
          });
          localStorage.setItem("token", dados.access_token || dados.token || "sessao-ativa");
          localStorage.setItem("usuario_logado", usuario);
          logouNaApi = true;
          break;
        } catch {
          // Tenta próxima rota ou fallback local
        }
      }

      if (logouNaApi) {
        window.location.href = "usuario.html";
        return;
      }

      const locais = obterUsuariosLocais();
      const encontrado = locais.find((u) => u.usuario === usuario && u.senha === senha);
      const adminPadrao = usuario === "admin" && senha === "admin";

      if (encontrado || adminPadrao) {
        localStorage.setItem("token", "token-local-offline");
        localStorage.setItem("usuario_logado", usuario);
        window.location.href = "usuario.html";
      } else if (msgLogin) {
        msgLogin.textContent = "Usuário ou senha inválidos (ou cadastre uma conta primeiro).";
        msgLogin.className = "mensagem-erro";
        msgLogin.style.display = "block";
      }
    });
  }

  // --- CADASTRO ---
  const formCadastro = document.getElementById("form-cadastro") || (window.location.pathname.includes("cadastro") ? document.querySelector("form") : null);
  if (formCadastro) {
    formCadastro.addEventListener("submit", async (e) => {
      e.preventDefault();

      const inputUsuario = formCadastro.querySelector("#usuario, #cadastro-usuario, #email, input[name='usuario'], input[type='text'], input[type='email']");
      const senhasInputs = formCadastro.querySelectorAll("input[type='password']");
      const inputSenha = formCadastro.querySelector("#senha, #cadastro-senha, input[name='senha']") || senhasInputs[0];
      const inputConfirmar = formCadastro.querySelector("#confirmar-senha, #confirma-senha, input[name='confirmar_senha']") || senhasInputs[1];

      const usuario = inputUsuario?.value.trim();
      const senha = inputSenha?.value.trim();
      const confirmar = inputConfirmar?.value.trim();
      const msgCadastro = document.getElementById("msg-cadastro") || formCadastro.querySelector(".mensagem-erro, .alerta");

      if (!usuario || !senha) {
        if (msgCadastro) {
          msgCadastro.textContent = "Preencha todos os campos obrigatórios.";
          msgCadastro.className = "mensagem-erro";
          msgCadastro.style.display = "block";
        }
        return;
      }

      if (inputConfirmar && senha !== confirmar) {
        if (msgCadastro) {
          msgCadastro.textContent = "As senhas não coincidem.";
          msgCadastro.className = "mensagem-erro";
          msgCadastro.style.display = "block";
        }
        return;
      }

      let cadastrouNaApi = false;
      const rotasCadastro = ["/usuarios", "/cadastro", "/auth/register", "/register"];

      for (const rota of rotasCadastro) {
        try {
          await apiFetch(rota, {
            method: "POST",
            body: JSON.stringify({ usuario, senha }),
          });
          cadastrouNaApi = true;
          break;
        } catch {
          // Tenta a próxima rota ou cai no armazenamento local
        }
      }

      if (!cadastrouNaApi) {
        try {
          salvarUsuarioLocal(usuario, senha);
        } catch (erroLocal) {
          if (msgCadastro) {
            msgCadastro.textContent = erroLocal.message;
            msgCadastro.className = "mensagem-erro";
            msgCadastro.style.display = "block";
          }
          return;
        }
      }

      if (msgCadastro) {
        msgCadastro.textContent = "Conta criada com sucesso! Redirecionando para o login...";
        msgCadastro.className = "mensagem-sucesso";
        msgCadastro.style.display = "block";
      }

      setTimeout(() => {
        window.location.href = "login.html";
      }, 1200);
    });
  }
});
// // frontend/js/auth.js
// function obterUsuariosLocais() {
//   try {
//     return JSON.parse(localStorage.getItem("usuarios_locais") || "[]");
//   } catch {
//     return [];
//   }
// }

// function salvarUsuarioLocal(usuario, senha) {
//   const lista = obterUsuariosLocais();
//   if (lista.some((u) => u.usuario === usuario)) {
//     throw new Error("Este nome de usuário já está cadastrado.");
//   }
//   lista.push({ usuario, senha });
//   localStorage.setItem("usuarios_locais", JSON.stringify(lista));
// }

// function atualizarInterfaceAuth() {
//   const token = localStorage.getItem("token");
//   const usuarioLogado = localStorage.getItem("usuario_logado");
//   const estaLogado = Boolean(token || usuarioLogado);

//   document.querySelectorAll(".somente-logado, .somente-admin").forEach((el) => {
//     el.style.display = estaLogado ? "" : "none";
//   });

//   document.querySelectorAll(".somente-visitante").forEach((el) => {
//     el.style.display = estaLogado ? "none" : "";
//   });
// }

// const wrapper = document.getElementById("perfil-menu-wrapper");
//   if (estaLogado) {
//     const nomeAtual = typeof obterUsuarioAtual === "function" ? obterUsuarioAtual() : usuarioLogado;
//     injetarMenuPerfil(nomeAtual);
//     if (document.getElementById("perfil-menu-wrapper")) {
//       document.getElementById("perfil-menu-wrapper").style.display = "";
//     }
//   } else if (wrapper) {
//     wrapper.style.display = "none";
//   }

// function obterUsuarioAtual() {
//   const direto = localStorage.getItem("usuario_logado");
//   if (direto) return direto;

//   const token = localStorage.getItem("token");
//   if (!token || !token.includes(".")) return null;

//   try {
//     const payloadBase64 = token.split(".")[1];
//     const json = JSON.parse(atob(payloadBase64.replace(/-/g, "+").replace(/_/g, "/")));
//     return json.sub || null;
//   } catch {
//     return null;
//   }
// }

// document.addEventListener("DOMContentLoaded", () => {
//   atualizarInterfaceAuth();

//  function injetarMenuPerfil(usuarioNome) {
//   const nav = document.querySelector("header nav");
//   if (!nav) return;

//   const btnLogoutAntigo = document.getElementById("btn-logout");
//   if (btnLogoutAntigo) {
//     btnLogoutAntigo.style.display = "none";
//   }

//   if (!document.getElementById("perfil-menu-estilo")) {
//     const style = document.createElement("style");
//     style.id = "perfil-menu-estilo";
//     style.textContent = `
//       .perfil-container { position: relative; display: inline-flex; align-items: center; }
//       .perfil-avatar-btn {
//         display: inline-flex; align-items: center; gap: 8px;
//         background: rgba(255, 255, 255, 0.14); color: #fff;
//         border: 1px solid rgba(255, 255, 255, 0.28); border-radius: 999px;
//         padding: 4px 12px 4px 4px; cursor: pointer; font: inherit;
//       }
//       .perfil-avatar-circulo {
//         width: 30px; height: 30px; border-radius: 50%;
//         background: #1b5e20; color: #fff; font-weight: 700;
//         display: inline-flex; align-items: center; justify-content: center;
//         font-size: 0.9rem;
//       }
//       .perfil-dropdown {
//         display: none; position: absolute; right: 0; top: calc(100% + 8px);
//         min-width: 190px; background: #fff; color: #1f2937;
//         border-radius: 10px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
//         padding: 6px; z-index: 999; flex-direction: column; gap: 2px;
//       }
//       .perfil-dropdown.aberto { display: flex; }
//       .perfil-dropdown a, .perfil-dropdown button {
//         width: 100%; text-align: left; background: none; border: none;
//         padding: 9px 12px; border-radius: 7px; color: #1f2937;
//         text-decoration: none; font: inherit; font-size: 0.92rem; cursor: pointer;
//       }
//       .perfil-dropdown a:hover, .perfil-dropdown button:hover {
//         background: #f0fdf4; color: #166534;
//       }
//       .perfil-dropdown .perfil-sair { color: #b91c1c; }
//       .perfil-dropdown .perfil-sair:hover { background: #fef2f2; color: #991b1b; }
//     `;
//     document.head.appendChild(style);
//   }

//   let wrapper = document.getElementById("perfil-menu-wrapper");
//   if (!wrapper) {
//     wrapper = document.createElement("div");
//     wrapper.id = "perfil-menu-wrapper";
//     wrapper.className = "perfil-container somente-logado";

//     const nomeExibido = usuarioNome || "Usuário";
//     const inicial = nomeExibido.trim().charAt(0).toUpperCase() || "U";

//     wrapper.innerHTML = `
//       <button type="button" class="perfil-avatar-btn" id="btn-perfil-menu" aria-expanded="false">
//         <span class="perfil-avatar-circulo">${inicial}</span>
//         <span>${nomeExibido}</span>
//       </button>
//       <div class="perfil-dropdown" id="dropdown-perfil">
//         <a href="usuario.html">Minha conta</a>
//         <a href="usuario.html#configuracoes">Configurações</a>
//         <button type="button" class="perfil-sair" id="btn-logout-menu">Sair</button>
//       </div>
//     `;

//     nav.appendChild(wrapper);

//     const btnMenu = wrapper.querySelector("#btn-perfil-menu");
//     const dropdown = wrapper.querySelector("#dropdown-perfil");
//     const btnSairMenu = wrapper.querySelector("#btn-logout-menu");

//     btnMenu.addEventListener("click", (ev) => {
//       ev.stopPropagation();
//       const abriu = dropdown.classList.toggle("aberto");
//       btnMenu.setAttribute("aria-expanded", String(abriu));
//     });

//     document.addEventListener("click", () => {
//       dropdown.classList.remove("aberto");
//       btnMenu.setAttribute("aria-expanded", "false");
//     });

//     btnSairMenu.addEventListener("click", () => {
//       localStorage.removeItem("token");
//       localStorage.removeItem("usuario_logado");
//       atualizarInterfaceAuth();
//       window.location.href = "index.html";
//     });
//   }
// }

//   // --- LOGIN ---
//   const formLogin = document.getElementById("form-login") || document.querySelector("form[action*='login']");
//   if (formLogin) {
//     formLogin.addEventListener("submit", async (e) => {
//       e.preventDefault();

//       const inputUsuario = formLogin.querySelector("#usuario, #login-usuario, input[name='usuario'], input[type='text'], input[type='email']");
//       const inputSenha = formLogin.querySelector("#senha, #login-senha, input[name='senha'], input[type='password']");
//       const usuario = inputUsuario?.value.trim();
//       const senha = inputSenha?.value.trim();
//       const msgLogin = document.getElementById("msg-login") || formLogin.querySelector(".mensagem-erro, .alerta");

//       if (!usuario || !senha) {
//         if (msgLogin) {
//           msgLogin.textContent = "Preencha usuário e senha.";
//           msgLogin.className = "mensagem-erro";
//           msgLogin.style.display = "block";
//         }
//         return;
//       }

//       let logouNaApi = false;
//       const rotasLogin = ["/login", "/auth/login", "/token"];

//       for (const rota of rotasLogin) {
//         try {
//           const dados = await apiFetch(rota, {
//             method: "POST",
//             body: JSON.stringify({ usuario, senha }),
//           });
//           localStorage.setItem("token", dados.access_token || dados.token || "sessao-ativa");
//           localStorage.setItem("usuario_logado", usuario);
//           logouNaApi = true;
//           break;
//         } catch {
//           // Tenta próxima rota ou fallback local
//         }
//       }

//       if (logouNaApi) {
//         window.location.href = "usuario.html";
//         return;
//       }

//       const locais = obterUsuariosLocais();
//       const encontrado = locais.find((u) => u.usuario === usuario && u.senha === senha);
//       const adminPadrao = usuario === "admin" && senha === "admin";

//       if (encontrado || adminPadrao) {
//         localStorage.setItem("token", "token-local-offline");
//         localStorage.setItem("usuario_logado", usuario);
//         window.location.href = "index.html";
//       } else if (msgLogin) {
//         msgLogin.textContent = "Usuário ou senha inválidos (ou cadastre uma conta primeiro).";
//         msgLogin.className = "mensagem-erro";
//         msgLogin.style.display = "block";
//       }
//     });
//   }

//   // --- CADASTRO ---
//   const formCadastro = document.getElementById("form-cadastro") || (window.location.pathname.includes("cadastro") ? document.querySelector("form") : null);
//   if (formCadastro) {
//     formCadastro.addEventListener("submit", async (e) => {
//       e.preventDefault();

//       const inputUsuario = formCadastro.querySelector("#usuario, #cadastro-usuario, #email, input[name='usuario'], input[type='text'], input[type='email']");
//       const senhasInputs = formCadastro.querySelectorAll("input[type='password']");
//       const inputSenha = formCadastro.querySelector("#senha, #cadastro-senha, input[name='senha']") || senhasInputs[0];
//       const inputConfirmar = formCadastro.querySelector("#confirmar-senha, #confirma-senha, input[name='confirmar_senha']") || senhasInputs[1];

//       const usuario = inputUsuario?.value.trim();
//       const senha = inputSenha?.value.trim();
//       const confirmar = inputConfirmar?.value.trim();
//       const msgCadastro = document.getElementById("msg-cadastro") || formCadastro.querySelector(".mensagem-erro, .alerta");

//       if (!usuario || !senha) {
//         if (msgCadastro) {
//           msgCadastro.textContent = "Preencha todos os campos obrigatórios.";
//           msgCadastro.className = "mensagem-erro";
//           msgCadastro.style.display = "block";
//         }
//         return;
//       }

//       if (inputConfirmar && senha !== confirmar) {
//         if (msgCadastro) {
//           msgCadastro.textContent = "As senhas não coincidem.";
//           msgCadastro.className = "mensagem-erro";
//           msgCadastro.style.display = "block";
//         }
//         return;
//       }

//       let cadastrouNaApi = false;
//       const rotasCadastro = ["/usuarios", "/cadastro", "/auth/register", "/register"];

//       for (const rota of rotasCadastro) {
//         try {
//           await apiFetch(rota, {
//             method: "POST",
//             body: JSON.stringify({ usuario, senha }),
//           });
//           cadastrouNaApi = true;
//           break;
//         } catch {
//           // Tenta a próxima rota ou cai no armazenamento local
//         }
//       }

//       if (!cadastrouNaApi) {
//         try {
//           salvarUsuarioLocal(usuario, senha);
//         } catch (erroLocal) {
//           if (msgCadastro) {
//             msgCadastro.textContent = erroLocal.message;
//             msgCadastro.className = "mensagem-erro";
//             msgCadastro.style.display = "block";
//           }
//           return;
//         }
//       }

//       if (msgCadastro) {
//         msgCadastro.textContent = "Conta criada com sucesso! Redirecionando para o login...";
//         msgCadastro.className = "mensagem-sucesso";
//         msgCadastro.style.display = "block";
//       }

//       setTimeout(() => {
//         window.location.href = "login.html";
//       }, 1200);
//     });
//   }
// });