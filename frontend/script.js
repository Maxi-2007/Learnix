
// =====================================
// LEARNIX AUTHENTICATION SYSTEM
// =====================================
const API_BASE_URL = "https://learnix-api.onrender.com";
const loginTab = document.getElementById("loginTab");
const registerTab = document.getElementById("registerTab");

const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");

// =====================================
// SWITCH BETWEEN LOGIN AND REGISTER
// =====================================

loginTab.addEventListener("click", function () {
    loginForm.hidden = false;
    registerForm.hidden = true;

    loginTab.classList.add("active");
    registerTab.classList.remove("active");
});

registerTab.addEventListener("click", function () {
    registerForm.hidden = false;
    loginForm.hidden = true;

    registerTab.classList.add("active");
    loginTab.classList.remove("active");
});

// =====================================
// USER REGISTRATION
// =====================================

registerForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const full_name = document.getElementById("full_name").value.trim();
    const email = document.getElementById("register_email").value.trim();
    const password = document.getElementById("register_password").value;
    const confirm_password = document.getElementById("confirm_password").value;

    const message = document.getElementById("message");
    const button = document.getElementById("registerButton");

    if (password !== confirm_password) {
        message.textContent = "Passwords do not match!";
        message.style.color = "red";
        return;
    }

    button.disabled = true;
    button.textContent = "Creating account...";
    message.textContent = "";

    try {
        const response = await fetch("http://127.0.0.1:5000/register", {
            method: "POST",
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                full_name: full_name,
                email: email,
                password: password
            })
        });

        const result = await response.json();

        message.textContent = result.message;
        message.style.color = response.ok ? "green" : "red";

        if (response.ok) {
            registerForm.reset();

            // Switch to login after successful registration
            loginForm.hidden = false;
            registerForm.hidden = true;

            loginTab.classList.add("active");
            registerTab.classList.remove("active");

            document.getElementById("login_email").value = email;
        }

    } catch (error) {
        message.textContent = "Unable to connect to Learnix server.";
        message.style.color = "red";
        console.error("Registration error:", error);

    } finally {
        button.disabled = false;
        button.textContent = "Create Account";
    }
});

// =====================================
// USER LOGIN
// =====================================

loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const email = document.getElementById("login_email").value.trim();
    const password = document.getElementById("login_password").value;

    const message = document.getElementById("loginMessage");
    const button = document.getElementById("loginButton");

    button.disabled = true;
    button.textContent = "Logging in...";
    message.textContent = "";

    try {
        const response = await fetch("http://127.0.0.1:5000/login", {
            method: "POST",
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

        const result = await response.json();

        if (response.ok) {
            message.textContent = "Welcome back, " + result.user.full_name + "!";
            message.style.color = "green";

            console.log("Logged-in user:", result.user);

            loginForm.reset();

        } else {
            message.textContent = result.message || "Login failed.";
            message.style.color = "red";
        }

    } catch (error) {
        message.textContent = "Unable to connect to Learnix server.";
        message.style.color = "red";
        console.error("Login error:", error);

    } finally {
        button.disabled = false;
        button.textContent = "Login";
    }
});
