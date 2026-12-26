
function login(event) {
  event.preventDefault();

  const username = document.getElementById("username").value.trim();
  const password = document.getElementById("password").value;

  if (username === "admin" && password === "admin123") {
    sessionStorage.setItem("smsLoggedIn", "true");
    document.getElementById("loginError").textContent = "";
    document.getElementById("loginPage").hidden = true;
    document.getElementById("appPage").hidden = false;
    showHome();
    fetchStudents();
  } else {
    document.getElementById("loginError").textContent =
      "Invalid username or password";
  }
}

function showRegisterPage() {
  document.getElementById("loginPage").hidden = true;
  document.getElementById("registerPage").hidden = false;
  document.getElementById("registerMessage").textContent = "";
}

function showLoginPage() {
  document.getElementById("registerPage").hidden = true;
  document.getElementById("loginPage").hidden = false;
}

function register(event) {
  event.preventDefault();
  document.getElementById("registerMessage").textContent =
    "Registration is not connected yet.";
}

function logout() {
  sessionStorage.removeItem("smsLoggedIn");

  document.getElementById("appPage").hidden = true;
  document.getElementById("registerPage").hidden = true;
  document.getElementById("loginPage").hidden = false;

  document.getElementById("username").value = "";
  document.getElementById("password").value = "";
}

window.addEventListener("DOMContentLoaded", function() {
  const loggedIn = sessionStorage.getItem("smsLoggedIn") === "true";
  const footerYear = document.getElementById("footerYear");

  if (footerYear) {
    footerYear.textContent = new Date().getFullYear();
  }

  document.getElementById("loginPage").hidden = loggedIn;
  document.getElementById("appPage").hidden = !loggedIn;

  if (loggedIn) {
    showHome();
    fetchStudents();
  }
});
