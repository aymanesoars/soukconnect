const API = "/api/v1";
const CART_STORAGE_KEY = "soukconnect-panier-id";
const productGrid = document.querySelector("#product-grid");
const categoryFilter = document.querySelector("#category-filter");
const categoryChips = document.querySelector("#category-chips");
const catalogueStatus = document.querySelector("#catalogue-status");
const resultCount = document.querySelector("#result-count");
const emptyState = document.querySelector("#empty-state");
const cartDialog = document.querySelector("#cart-dialog");
const assistantDialog = document.querySelector("#assistant-dialog");
let panierId = sessionStorage.getItem(CART_STORAGE_KEY);
let toastTimer;
let searchTimer;

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

const illustrations = {
  ARG: "/assets/huile-argan.svg",
  POT: "/assets/poterie.svg",
  TAP: "/assets/tapis.svg",
  CUI: "/assets/cuir.svg",
  ATL: "/assets/atelier.svg",
};

function createElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function formatDh(centimes) {
  const montant = new Intl.NumberFormat("fr-MA", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(centimes / 100);
  return `${montant} DH`;
}

async function api(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });
  if (!response.ok) {
    let detail = `Erreur ${response.status}`;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // Some HTTP errors can have no JSON body.
    }
    throw new ApiError(detail, response.status);
  }
  return response.status === 204 ? null : response.json();
}

function showToast(message, isError = false) {
  const toast = document.querySelector("#toast");
  toast.textContent = message;
  toast.classList.toggle("is-error", isError);
  toast.classList.add("is-visible");
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toast.classList.remove("is-visible"), 3200);
}

function imageFor(product) {
  const prefix = product.sku.slice(0, 3);
  return illustrations[prefix] || "/assets/atelier.svg";
}

function flattenCategories(node) {
  return (node.enfants || []).flatMap((child) => [
    { nom: child.nom, nombre: child.nombre_produits },
    ...flattenCategories(child),
  ]);
}

function renderCategories(categories) {
  categoryFilter.replaceChildren(new Option("Toutes les catégories", ""));
  categoryChips.replaceChildren();

  const allChip = createElement("button", "category-chip is-active", "Tout voir");
  allChip.type = "button";
  allChip.dataset.category = "";
  categoryChips.append(allChip);

  for (const category of categories) {
    const option = new Option(`${category.nom} · ${category.nombre}`, category.nom);
    categoryFilter.add(option);

    const chip = createElement("button", "category-chip", category.nom);
    chip.type = "button";
    chip.dataset.category = category.nom;
    categoryChips.append(chip);
  }
}

function productCard(product) {
  const card = createElement("article", "product-card");
  const art = createElement("div", "product-art");
  const image = createElement("img");
  image.src = imageFor(product);
  image.alt = product.nom;
  image.loading = "lazy";
  image.width = 480;
  image.height = 520;
  art.append(image);

  const tag = createElement("span", "product-tag", "Catalogue démo");
  art.append(tag);

  const content = createElement("div", "product-content");
  content.append(createElement("p", "product-category", product.categorie || "Création artisanale"));
  content.append(createElement("h3", "product-name", product.nom));
  content.append(createElement("p", "product-maker", product.cooperative || "Coopérative partenaire"));

  const bottom = createElement("div", "product-bottom");
  const priceBlock = createElement("div");
  priceBlock.append(createElement("strong", "product-price", formatDh(product.prix)));
  const stockLabel =
    product.stock === null
      ? "Création numérique"
      : product.stock === 0
        ? "Épuisé"
        : `${product.stock} en stock`;
  priceBlock.append(createElement("small", "product-stock", stockLabel));
  bottom.append(priceBlock);

  const addButton = createElement("button", "add-to-cart");
  addButton.type = "button";
  addButton.disabled = product.stock === 0;
  addButton.setAttribute("aria-label", `Ajouter ${product.nom} au panier`);
  const cartIcon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  cartIcon.setAttribute("viewBox", "0 0 24 24");
  cartIcon.setAttribute("aria-hidden", "true");
  const cartPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
  cartPath.setAttribute("d", "M3 4h2l2.2 11.1a2 2 0 0 0 2 1.6h8.5a2 2 0 0 0 1.9-1.4L22 9H7");
  cartIcon.append(cartPath);
  addButton.append(cartIcon, document.createTextNode("Ajouter"));
  addButton.addEventListener("click", () => addToCart(product.sku));
  bottom.append(addButton);

  content.append(bottom);
  card.append(art, content);
  return card;
}

async function loadProducts() {
  const params = new URLSearchParams();
  const query = document.querySelector("#search-input").value.trim();
  const category = categoryFilter.value;
  const min = document.querySelector("#price-min").value;
  const max = document.querySelector("#price-max").value;

  if (query) params.set("q", query);
  if (category) params.set("categorie", category);
  if (min !== "") params.set("prixMin", String(Math.round(Number(min) * 100)));
  if (max !== "") params.set("prixMax", String(Math.round(Number(max) * 100)));

  catalogueStatus.textContent = "";
  resultCount.textContent = "Chargement…";
  try {
    const suffix = params.size ? `?${params}` : "";
    const products = await api(`/produits${suffix}`);
    productGrid.replaceChildren(...products.map(productCard));
    resultCount.textContent = `${products.length} pièce${products.length === 1 ? "" : "s"}`;
    emptyState.hidden = products.length > 0;
  } catch (error) {
    productGrid.replaceChildren();
    resultCount.textContent = "";
    catalogueStatus.textContent = error.message;
    emptyState.hidden = true;
  }
}

async function ensureCart() {
  if (panierId) {
    try {
      return await api(`/paniers/${encodeURIComponent(panierId)}`);
    } catch (error) {
      if (!(error instanceof ApiError) || error.status !== 404) throw error;
      sessionStorage.removeItem(CART_STORAGE_KEY);
      panierId = null;
    }
  }
  const cart = await api("/paniers", { method: "POST", body: JSON.stringify({}) });
  panierId = cart.id;
  sessionStorage.setItem(CART_STORAGE_KEY, panierId);
  return cart;
}

function updateCartBadge(cart) {
  const count = cart.nombre_articles;
  document.querySelector("#cart-count").textContent = String(count);
  document.querySelector("#cart-count-mobile").textContent = String(count);
  document.querySelector("#dialog-cart-count").textContent = `(${count})`;
  document.querySelector("#cart-subtotal").textContent = formatDh(cart.sous_total);
}

function renderCart(cart) {
  const items = document.querySelector("#cart-items");
  items.replaceChildren();
  for (const line of cart.lignes) {
    const item = createElement("li", "cart-item");
    const image = createElement("img");
    image.src = imageFor(line);
    image.alt = "";
    image.width = 58;
    image.height = 58;
    const info = createElement("div");
    info.append(createElement("p", "cart-item-title", line.nom));
    info.append(
      createElement("p", "cart-item-meta", `${line.quantite} × ${formatDh(line.prix)}`),
    );
    const remove = createElement("button", "remove-line", "Retirer");
    remove.type = "button";
    remove.addEventListener("click", () => removeFromCart(line.sku));
    item.append(image, info, remove);
    items.append(item);
  }

  const hasItems = cart.lignes.length > 0;
  document.querySelector("#cart-empty").hidden = hasItems;
  document.querySelector("#cart-summary").hidden = !hasItems;
  document.querySelector("#cart-status").textContent = hasItems
    ? "Vos pièces sont dans ce panier."
    : "Votre panier est prêt.";
  updateCartBadge(cart);
}

async function refreshCart() {
  const cart = await ensureCart();
  renderCart(cart);
  return cart;
}

async function addToCart(sku) {
  try {
    const cart = await ensureCart();
    const updated = await api(`/paniers/${encodeURIComponent(cart.id)}/lignes`, {
      method: "POST",
      body: JSON.stringify({ sku, quantite: 1 }),
    });
    renderCart(updated);
    showToast("La pièce a rejoint votre panier.");
  } catch (error) {
    showToast(error.message, true);
  }
}

async function removeFromCart(sku) {
  try {
    const cart = await api(`/paniers/${encodeURIComponent(panierId)}/lignes/${encodeURIComponent(sku)}`, {
      method: "DELETE",
    });
    renderCart(cart);
  } catch (error) {
    showToast(error.message, true);
  }
}

function openCart() {
  refreshCart()
    .then(() => cartDialog.showModal())
    .catch((error) => showToast(error.message, true));
}

function appendMessage(text, isUser = false) {
  const message = createElement("p", `chat-message${isUser ? " is-user" : ""}`, text);
  document.querySelector("#chat-log").append(message);
  message.scrollIntoView({ block: "nearest", behavior: "smooth" });
  return message;
}

async function askAssistant(question) {
  appendMessage(question, true);
  const submit = document.querySelector("#assistant-form button");
  submit.disabled = true;
  try {
    const answer = await api("/assistant/questions", {
      method: "POST",
      body: JSON.stringify({ question }),
    });
    appendMessage(answer.reponse);
    if (answer.sources.length) {
      const sources = createElement("p", "chat-sources", `Source : ${answer.sources.join(", ")}`);
      document.querySelector("#chat-log").append(sources);
    }
  } catch (error) {
    appendMessage(`Je n'ai pas pu obtenir la réponse : ${error.message}`);
  } finally {
    submit.disabled = false;
  }
}

function bindEvents() {
  document.querySelector("#search-form").addEventListener("submit", (event) => {
    event.preventDefault();
    loadProducts();
    document.querySelector("#catalogue").scrollIntoView({ behavior: "smooth" });
  });

  document.querySelector("#search-input").addEventListener("input", () => {
    window.clearTimeout(searchTimer);
    searchTimer = window.setTimeout(loadProducts, 260);
  });

  categoryFilter.addEventListener("change", () => {
    for (const chip of categoryChips.querySelectorAll(".category-chip")) {
      chip.classList.toggle("is-active", chip.dataset.category === categoryFilter.value);
    }
    loadProducts();
  });

  categoryChips.addEventListener("click", (event) => {
    const chip = event.target.closest(".category-chip");
    if (!chip) return;
    categoryFilter.value = chip.dataset.category;
    for (const candidate of categoryChips.querySelectorAll(".category-chip")) {
      candidate.classList.toggle("is-active", candidate === chip);
    }
    loadProducts();
  });

  document.querySelector("#filter-form").addEventListener("submit", (event) => {
    event.preventDefault();
    loadProducts();
  });
  document.querySelector("#price-min").addEventListener("change", loadProducts);
  document.querySelector("#price-max").addEventListener("change", loadProducts);
  document.querySelector("#reset-filters").addEventListener("click", () => {
    window.setTimeout(() => {
      categoryFilter.value = "";
      document.querySelector("#search-input").value = "";
      for (const chip of categoryChips.querySelectorAll(".category-chip")) {
        chip.classList.toggle("is-active", chip.dataset.category === "");
      }
      loadProducts();
    }, 0);
  });

  for (const id of ["open-cart", "open-cart-mobile", "open-cart-bottom"]) {
    document.querySelector(`#${id}`).addEventListener("click", openCart);
  }
  document.querySelector("#close-cart").addEventListener("click", () => cartDialog.close());
  document.querySelector("#continue-shopping").addEventListener("click", () => cartDialog.close());

  document.querySelector("#payment-method").addEventListener("change", (event) => {
    document.querySelector("#card-field").hidden = event.target.value !== "carte";
    document.querySelector("#mobile-field").hidden = event.target.value !== "mobile";
  });

  document.querySelector("#checkout-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = document.querySelector("#checkout-button");
    button.disabled = true;
    try {
      const cart = await ensureCart();
      const moyen = document.querySelector("#payment-method").value;
      const body = { panier_id: cart.id, moyen };
      if (moyen === "carte") body.numero_carte = document.querySelector("#card-number").value.trim();
      if (moyen === "mobile") body.telephone = document.querySelector("#mobile-number").value.trim();
      const commande = await api("/commandes", {
        method: "POST",
        body: JSON.stringify(body),
      });
      await refreshCart();
      cartDialog.close();
      showToast(`Commande ${commande.numero} confirmée · ${formatDh(commande.total)}.`);
    } catch (error) {
      showToast(error.message, true);
      try {
        renderCart(await refreshCart());
      } catch {
        document.querySelector("#cart-status").textContent =
          "Impossible de recharger le panier. Réessayez.";
      }
    } finally {
      button.disabled = false;
    }
  });

  document.querySelector("#open-assistant").addEventListener("click", () => assistantDialog.showModal());
  document.querySelector("#open-assistant-bottom").addEventListener("click", () =>
    assistantDialog.showModal(),
  );
  document.querySelector("#close-assistant").addEventListener("click", () =>
    assistantDialog.close(),
  );
  document.querySelector("#assistant-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = document.querySelector("#assistant-question");
    const question = input.value.trim();
    if (question.length < 3) return;
    input.value = "";
    await askAssistant(question);
  });
}

async function start() {
  bindEvents();
  try {
    const categories = await api("/categories");
    renderCategories(flattenCategories(categories));
    await loadProducts();
    await refreshCart();
  } catch (error) {
    resultCount.textContent = "";
    catalogueStatus.textContent = `L'API est indisponible : ${error.message}`;
  }
}

start();
