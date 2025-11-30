function loaderAnimation() {
  var loader = document.querySelector("#loader");
  setTimeout(function () {
    loader.style.top = "-100%";
    // Start stats animation after loader completes
    setTimeout(initStatsAnimation, 300);
    // Check authentication and update UI
    setTimeout(updateAuthUI, 500);
  }, 4200);
}

loaderAnimation();

// Update UI based on authentication status
function updateAuthUI() {
  const token = localStorage.getItem("token");
  const userStr = localStorage.getItem("user");

  if (token && userStr) {
    const user = JSON.parse(userStr);

    // Update Get Started button in nav
    const getStarted = document.getElementById("getStarted");
    if (getStarted) {
      // Create credits and user info display
      const navRight = document.querySelector(".navRight .links");
      if (navRight) {
        // Add credits display before Get Started button
        const creditsSpan = document.createElement("span");
        creditsSpan.style.cssText = `
          background: linear-gradient(135deg, #6C5CE7 0%, #A29BFE 100%);
          color: white;
          padding: 8px 16px;
          border-radius: 20px;
          font-size: 14px;
          font-weight: 600;
          margin-right: 15px;
          display: inline-block;
          font-family: Gilroy;
        `;
        creditsSpan.innerHTML = `<i class="ri-coin-line"></i> ${user.credits} Credits`;

        const userName = document.createElement("span");
        userName.style.cssText = `
          color: #333;
          margin-right: 15px;
          font-size: 14px;
          font-family: Gilroy;
        `;
        userName.textContent = user.name;

        getStarted.parentNode.insertBefore(creditsSpan, getStarted);
        getStarted.parentNode.insertBefore(userName, getStarted);

        // Change Get Started to Dashboard
        getStarted.textContent = "Dashboard";
        getStarted.href = "dashboard.html";
        getStarted.onclick = null;
      }
    }

    // Update hero Get Started button
    const heroBtn = document.querySelector(".btn-hero");
    if (heroBtn) {
      heroBtn.href = "dashboard.html";
      heroBtn.textContent = "Go to Dashboard";
    }
  }
}

// Counter animation for stat values
function animateCounter(element, target, duration = 4000) {
  const suffix = target.includes("+") ? "+" : "";
  const numericValue = parseFloat(target.replace(/[^0-9.]/g, ""));
  const unit = target.replace(/[0-9.+]/g, "");

  let startTime = null;

  function updateCounter(currentTime) {
    if (!startTime) startTime = currentTime;
    const elapsed = currentTime - startTime;
    const progress = Math.min(elapsed / duration, 1);

    // Easing function for smooth animation
    const easeOutQuart = 1 - Math.pow(1 - progress, 4);
    const currentValue = numericValue * easeOutQuart;

    // Format based on magnitude
    let displayValue;
    if (unit === "M" || unit === "B") {
      displayValue = currentValue.toFixed(1);
    } else {
      displayValue = Math.floor(currentValue);
    }

    element.textContent = displayValue + unit + suffix;

    if (progress < 1) {
      requestAnimationFrame(updateCounter);
    }
  }

  requestAnimationFrame(updateCounter);
}

// Intersection Observer for stat animations
function initStatsAnimation() {
  const statValues = document.querySelectorAll(".stat-value");

  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (
          entry.isIntersecting &&
          !entry.target.classList.contains("animated")
        ) {
          entry.target.classList.add("animated");
          const targetValue = entry.target.getAttribute("data-target");
          animateCounter(entry.target, targetValue);
        }
      });
    },
    {
      threshold: 0.5,
    }
  );

  statValues.forEach((stat) => {
    // Store original value and set to 0
    stat.setAttribute("data-target", stat.textContent);
    const suffix = stat.textContent.includes("+") ? "+" : "";
    const unit = stat.textContent.replace(/[0-9.+]/g, "");
    stat.textContent = "0" + unit + suffix;
    observer.observe(stat);
  });
}

document.addEventListener("DOMContentLoaded", function () {
  // Stats animation will be triggered after loader completes

  const processSteps = document.querySelectorAll(".process-step");
  const signupContent = document.getElementById("signupContent");

  const stepContent = {
    account: {
      title: "Create a account",
      subtitle:
        "Create your personal account by providing basic information such as name, email, and password to get started.",
      image: "public/Images/login.png",
      alt: "Create Account",
    },
    assessment: {
      title: "Assessment",
      subtitle:
        "Share the post data i.e Image and Caption that you want to get analyzed for mental health assessment.",
      image: "public/Images/senddata.jpg",
      alt: "Assessment Process",
    },
    consultation: {
      title: "Get Results",
      subtitle:
        "After analysis, receive a detailed report on the mental health status derived from your post, along with recommended next steps.",
      image: "public/Images/sendpdf.png",
      alt: "Consultation Session",
    },
  };

  // Set first step as active
  if (processSteps.length > 0) {
    processSteps[0].classList.add("active");
  }

  processSteps.forEach((step) => {
    step.addEventListener("click", function () {
      // Remove active class from all steps
      processSteps.forEach((s) => s.classList.remove("active"));

      // Add active class to clicked step
      this.classList.add("active");

      // Get step data
      const stepType = this.getAttribute("data-step");
      const content = stepContent[stepType];

      // Update signup card content
      signupContent.innerHTML = `
        <h3 class="signup-title">${content.title}</h3>
        <p class="signup-subtitle">${content.subtitle}</p>
        <div class="step-image-container">
          <img src="${content.image}" alt="${content.alt}" class="step-image" />
        </div>
      `;
    });
  });

  // FAQ Accordion functionality
  const faqItems = document.querySelectorAll(".faq-item");

  faqItems.forEach((item) => {
    const question = item.querySelector(".faq-question");

    question.addEventListener("click", () => {
      // Close other items
      faqItems.forEach((otherItem) => {
        if (otherItem !== item && otherItem.classList.contains("active")) {
          otherItem.classList.remove("active");
        }
      });

      // Toggle current item
      item.classList.toggle("active");
    });
  });
});
