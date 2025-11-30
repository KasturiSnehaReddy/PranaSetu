// Authentication utilities
const API_BASE_URL = "http://localhost:5000/api";

// Check if user is authenticated
export function isAuthenticated() {
  const token = localStorage.getItem("token");
  return !!token;
}

// Get current user
export function getCurrentUser() {
  const userStr = localStorage.getItem("user");
  return userStr ? JSON.parse(userStr) : null;
}

// Get auth token
export function getToken() {
  return localStorage.getItem("token");
}

// Logout user
export function logout() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  localStorage.removeItem("rememberMe");
  window.location.href = "login.html";
}

// API call with authentication
export async function authenticatedFetch(endpoint, options = {}) {
  const token = getToken();

  if (!token) {
    throw new Error("Not authenticated");
  }

  const defaultOptions = {
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
  };

  const mergedOptions = {
    ...defaultOptions,
    ...options,
    headers: {
      ...defaultOptions.headers,
      ...options.headers,
    },
  };

  const response = await fetch(`${API_BASE_URL}${endpoint}`, mergedOptions);
  const data = await response.json();

  // If token is invalid, logout
  if (!data.success && response.status === 401) {
    logout();
  }

  return data;
}

// Get user credits
export async function getUserCredits() {
  try {
    const data = await authenticatedFetch("/user/credits");
    return data.success ? data.data.credits : 0;
  } catch (error) {
    console.error("Error fetching credits:", error);
    return 0;
  }
}

// Use a credit
export async function useCredit(action = "analysis", details = "") {
  try {
    const data = await authenticatedFetch("/user/use-credit", {
      method: "POST",
      body: JSON.stringify({ action, details }),
    });

    if (data.success) {
      // Update local user data
      const user = getCurrentUser();
      if (user) {
        user.credits = data.data.remainingCredits;
        localStorage.setItem("user", JSON.stringify(user));
      }
    }

    return data;
  } catch (error) {
    console.error("Error using credit:", error);
    return { success: false, message: "Error using credit" };
  }
}

// Get usage history
export async function getUsageHistory() {
  try {
    const data = await authenticatedFetch("/user/usage-history");
    return data.success ? data.data.usageHistory : [];
  } catch (error) {
    console.error("Error fetching usage history:", error);
    return [];
  }
}

// Update user profile display on homepage
export function updateUserDisplay() {
  if (!isAuthenticated()) {
    return;
  }

  const user = getCurrentUser();
  if (!user) {
    return;
  }

  // Update navigation with user info
  const navRight = document.querySelector(".navRight");
  if (navRight) {
    const linksDiv = navRight.querySelector(".links");
    if (linksDiv) {
      // Add user credits display
      const creditsDisplay = document.createElement("div");
      creditsDisplay.className = "user-credits";
      creditsDisplay.innerHTML = `
        <span style="
          background: linear-gradient(135deg, #6C5CE7 0%, #A29BFE 100%);
          color: white;
          padding: 8px 16px;
          border-radius: 20px;
          font-size: 14px;
          font-weight: 600;
          margin-right: 15px;
          display: inline-block;
        ">
          <i class="ri-coin-line"></i> ${user.credits} Credits
        </span>
        <span style="
          color: #333;
          margin-right: 15px;
          font-size: 14px;
        ">
          ${user.name}
        </span>
      `;

      // Replace Get Started with Logout
      const getStarted = linksDiv.querySelector("#getStarted");
      if (getStarted) {
        getStarted.textContent = "Logout";
        getStarted.href = "#";
        getStarted.onclick = (e) => {
          e.preventDefault();
          if (confirm("Are you sure you want to logout?")) {
            logout();
          }
        };

        // Insert credits display before logout button
        getStarted.parentNode.insertBefore(creditsDisplay, getStarted);
      }
    }
  }
}
