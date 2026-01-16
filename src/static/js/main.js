const burger = document.querySelector(".nav-burger");
const navList = document.querySelector("[data-nav]");

if (burger && navList) {
  burger.addEventListener("click", () => {
    const isOpen = navList.classList.toggle("open");
    burger.setAttribute("aria-expanded", String(isOpen));
  });

  // dropdown mobile : click pour ouvrir
  document.querySelectorAll(".has-dropdown > .nav-link").forEach((link) => {
    link.addEventListener("click", (e) => {
      if (window.matchMedia("(max-width: 920px)").matches) {
        e.preventDefault();
        link.parentElement.classList.toggle("open");
      }
    });
  });
}

// Chatbot: only appears when clicking the icon
const chatbot = document.querySelector(".chatbot");
if (chatbot) {
  const fab = chatbot.querySelector(".chatbot-fab");
  const panel = chatbot.querySelector(".chatbot-panel");
  const closeBtn = chatbot.querySelector(".chatbot-close");
  const form = chatbot.querySelector(".chatbot-form");
  const input = chatbot.querySelector(".chatbot-input");
  const messages = chatbot.querySelector(".chatbot-messages");

  const openPanel = () => {
    panel.classList.add("open");
    panel.setAttribute("aria-hidden", "false");
    fab.setAttribute("aria-expanded", "true");
    setTimeout(() => input?.focus(), 0);
  };

  const closePanel = () => {
    panel.classList.remove("open");
    panel.setAttribute("aria-hidden", "true");
    fab.setAttribute("aria-expanded", "false");
  };

  fab.addEventListener("click", () => {
    panel.classList.contains("open") ? closePanel() : openPanel();
  });

  closeBtn.addEventListener("click", closePanel);

  // Escape to close
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && panel.classList.contains("open")) closePanel();
  });

  // Demo chat (remplace par ton API IA plus tard)
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;

    const u = document.createElement("div");
    u.className = "chatbot-bubble user";
    u.textContent = text;
    messages.appendChild(u);

    input.value = "";
    messages.scrollTop = messages.scrollHeight;

    setTimeout(() => {
      const b = document.createElement("div");
      b.className = "chatbot-bubble bot";
      b.textContent = "OK ✅ (réponse mock). Je peux être connecté à une IA ensuite.";
      messages.appendChild(b);
      messages.scrollTop = messages.scrollHeight;
    }, 400);
  });
}

