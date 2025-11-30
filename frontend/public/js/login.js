// API Configuration
const API_BASE_URL = "http://localhost:5000/api";

// Utility function to show messages
function showMessage(message, type = "info") {
  // Create toast notification
  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  toast.style.cssText = `
    position: fixed;
    top: 20px;
    right: 20px;
    padding: 16px 24px;
    background: ${
      type === "error" ? "#ff4444" : type === "success" ? "#00C851" : "#6C5CE7"
    };
    color: white;
    border-radius: 8px;
    font-family: 'Inter', sans-serif;
    font-size: 14px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    z-index: 10000;
    animation: slideIn 0.3s ease;
  `;

  document.body.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = "slideOut 0.3s ease";
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

// Add CSS animations
const style = document.createElement("style");
style.textContent = `
  @keyframes slideIn {
    from { transform: translateX(400px); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
  }
  @keyframes slideOut {
    from { transform: translateX(0); opacity: 1; }
    to { transform: translateX(400px); opacity: 0; }
  }
`;
document.head.appendChild(style);

document.addEventListener("DOMContentLoaded", function () {
  // Password toggle functionality for all password fields
  const toggleButtons = document.querySelectorAll(".toggle-password");

  toggleButtons.forEach((toggleButton) => {
    toggleButton.addEventListener("click", function () {
      const passwordField = this.closest(".password-field");
      const passwordInput = passwordField.querySelector("input");

      const type =
        passwordInput.getAttribute("type") === "password" ? "text" : "password";
      passwordInput.setAttribute("type", type);

      // Toggle icon
      if (type === "text") {
        this.classList.remove("ri-eye-line");
        this.classList.add("ri-eye-off-line");
      } else {
        this.classList.remove("ri-eye-off-line");
        this.classList.add("ri-eye-line");
      }
    });
  });

  // Login form submission
  const loginForm = document.getElementById("loginForm");
  if (loginForm) {
    loginForm.addEventListener("submit", async function (e) {
      e.preventDefault();

      const email = document.getElementById("login-email").value.trim();
      const password = document.getElementById("login-password").value;
      const rememberMe = document.getElementById("remember-me").checked;
      const submitBtn = loginForm.querySelector('button[type="submit"]');

      // Validation
      if (!email || !password) {
        showMessage("Please fill in all fields", "error");
        return;
      }

      // Disable button and show loading
      submitBtn.disabled = true;
      submitBtn.textContent = "Logging in...";

      try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ email, password }),
        });

        const data = await response.json();

        if (data.success) {
          // Store token and user data
          localStorage.setItem("token", data.data.token);
          localStorage.setItem("user", JSON.stringify(data.data.user));

          if (rememberMe) {
            localStorage.setItem("rememberMe", "true");
          }

          showMessage(
            `Welcome back, ${data.data.user.name}! You have ${data.data.user.credits} credits.`,
            "success"
          );

          // Redirect to dashboard page after short delay
          setTimeout(() => {
            window.location.href = "dashboard.html";
          }, 1500);
        } else {
          showMessage(data.message || "Login failed", "error");
          submitBtn.disabled = false;
          submitBtn.textContent = "Login";
        }
      } catch (error) {
        console.error("Login error:", error);
        showMessage(
          "Connection error. Please make sure the server is running.",
          "error"
        );
        submitBtn.disabled = false;
        submitBtn.textContent = "Login";
      }
    });
  }

  // Signup form submission
  const signupForm = document.getElementById("signupForm");
  if (signupForm) {
    signupForm.addEventListener("submit", async function (e) {
      e.preventDefault();

      const name = document.getElementById("signup-name").value.trim();
      const email = document.getElementById("signup-email").value.trim();
      const password = document.getElementById("signup-password").value;
      const confirmPassword = document.getElementById("confirm-password").value;
      const agreeTerms = document.getElementById("agree-terms").checked;
      const submitBtn = signupForm.querySelector('button[type="submit"]');

      // Validation
      if (!name || !email || !password || !confirmPassword) {
        showMessage("Please fill in all fields", "error");
        return;
      }

      if (password !== confirmPassword) {
        showMessage("Passwords do not match", "error");
        return;
      }

      if (!agreeTerms) {
        showMessage("Please agree to Terms & Conditions", "error");
        return;
      }

      if (password.length < 8) {
        showMessage("Password must be at least 8 characters long", "error");
        return;
      }

      // Disable button and show loading
      submitBtn.disabled = true;
      submitBtn.textContent = "Creating account...";

      try {
        const response = await fetch(`${API_BASE_URL}/auth/signup`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ name, email, password }),
        });

        const data = await response.json();

        if (data.success) {
          showMessage(
            `Account created! You received 4 free credits. Redirecting to login...`,
            "success"
          );

          // Redirect to login after short delay
          setTimeout(() => {
            window.location.href = "login.html";
          }, 2000);
        } else {
          if (data.errors && data.errors.length > 0) {
            showMessage(data.errors[0].msg, "error");
          } else {
            showMessage(data.message || "Signup failed", "error");
          }
          submitBtn.disabled = false;
          submitBtn.textContent = "Sign up";
        }
      } catch (error) {
        console.error("Signup error:", error);
        showMessage(
          "Connection error. Please make sure the server is running.",
          "error"
        );
        submitBtn.disabled = false;
        submitBtn.textContent = "Sign up";
      }
    });
  }

  // Check if user is already logged in
  const token = localStorage.getItem("token");
  if (
    token &&
    (window.location.pathname.includes("login.html") ||
      window.location.pathname.includes("signup.html"))
  ) {
    // Verify token is still valid
    fetch(`${API_BASE_URL}/auth/verify`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then((res) => res.json())
      .then((data) => {
        if (data.success) {
          showMessage("You are already logged in. Redirecting...", "info");
          setTimeout(() => {
            window.location.href = "index.html";
          }, 1500);
        }
      })
      .catch((err) => console.log("Token verification failed:", err));
  }
});
