// Login / register switcher on the combined auth page.
(function () {
  var card = document.getElementById("auth-card");
  if (!card) return;

  var formLogin = document.getElementById("form-login");
  var formRegister = document.getElementById("form-register");
  var tabLogin = document.getElementById("tab-login");
  var tabRegister = document.getElementById("tab-register");

  function show(mode) {
    var login = mode === "login";
    formLogin.hidden = !login;
    formRegister.hidden = login;
    tabLogin.classList.toggle("btn-dark", login);
    tabLogin.classList.toggle("btn-outline-dark", !login);
    tabRegister.classList.toggle("btn-dark", !login);
    tabRegister.classList.toggle("btn-outline-dark", login);
    history.replaceState(null, "", login ? "/login" : "/register");
  }

  tabLogin.addEventListener("click", function () { show("login"); });
  tabRegister.addEventListener("click", function () { show("register"); });
  document.getElementById("go-register").addEventListener("click", function (e) {
    e.preventDefault();
    show("register");
  });
  document.getElementById("go-login").addEventListener("click", function (e) {
    e.preventDefault();
    show("login");
  });
})();
