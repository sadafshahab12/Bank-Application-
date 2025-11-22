document.addEventListener("DOMContentLoaded", () => {
  const authSection = document.getElementById("auth-section");
  const dashboardSection = document.getElementById("dashboard-section");
  const responseSection = document.getElementById("response-section");

  const authForm = document.getElementById("auth-form");
  const depositForm = document.getElementById("deposit-form");
  const transferForm = document.getElementById("transfer-form");
  const logoutButton = document.getElementById("logout-button");

  let loggedInUser = null;

  // Login
  authForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("name").value;
    const pin = document.getElementById("pin").value;

    const response = await fetch("http://127.0.0.1:8000/authenticate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, pin_number: pin }),
    });

    const data = await response.json();
    responseSection.textContent = data.message || data.detail;

    if (response.ok) {
      loggedInUser = name;
      authSection.style.display = "none";
      dashboardSection.style.display = "block";
      document.getElementById(
        "welcome-message"
      ).textContent = `Welcome, ${name}!`;
      updateBalance(name);
    }
  });

  // Logout
  logoutButton.addEventListener("click", () => {
    loggedInUser = null;
    authSection.style.display = "block";
    dashboardSection.style.display = "none";
    responseSection.textContent = "";
  });

  // Deposit
  depositForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const amount = parseFloat(document.getElementById("deposit-amount").value);

    const response = await fetch("http://127.0.0.1:8000/deposit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ account_name: loggedInUser, amount }),
    });

    const data = await response.json();
    responseSection.textContent = data.message || data.detail;

    if (response.ok) {
      updateBalance(loggedInUser);
    }
  });

  // Transfer
  transferForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const recipientName = document.getElementById("recipient-name").value;
    const amount = parseFloat(document.getElementById("transfer-amount").value);

    const response = await fetch("http://127.0.0.1:8000/bank-transfer", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        sender_name: loggedInUser,
        recipient_name: recipientName,
        amount,
      }),
    });

    const data = await response.json();
    responseSection.textContent = data.message || data.detail;

    if (response.ok) {
      updateBalance(loggedInUser);
    }
  });

  // Update balance
  async function updateBalance(name) {
    const response = await fetch(`http://127.0.0.1:8000/balance/${name}`);
    const data = await response.json();
    if (response.ok) {
      document.getElementById(
        "balance"
      ).textContent = `$${data.current_balance}`;
    }
  }
});
