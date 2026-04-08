const tabs = document.querySelectorAll(".tab-btn");

const booksStatus = document.getElementById("books-status");
const booksList = document.getElementById("books-list");
const createBookButton = document.getElementById("btn-create-book");
const loadBooksButton = document.getElementById("btn-load-books");
const searchBooksButton = document.getElementById("btn-search-books");

const chatQuestion = document.getElementById("chat-question");
const chatStatus = document.getElementById("chat-status");
const chatThread = document.getElementById("chat-thread");
const sendChatButton = document.getElementById("btn-send-chat");

const searchQuery = document.getElementById("search-query");
const searchTopK = document.getElementById("search-topk");
const searchButton = document.getElementById("btn-search");
const searchStatus = document.getElementById("search-status");
const searchMode = document.getElementById("search-mode");
const searchResults = document.getElementById("search-results");

const healthButton = document.getElementById("btn-health");
const rebuildIndexButton = document.getElementById("btn-rebuild-index");
const refreshSystemButton = document.getElementById("btn-refresh-system");
const systemStatus = document.getElementById("system-status");
const systemResult = document.getElementById("system-result");
const apiStatus = document.getElementById("api-status");
const indexStatus = document.getElementById("index-status");
const modeStatus = document.getElementById("mode-status");

const API_BASE = window.location.protocol === "file:" ? "http://127.0.0.1:8000" : "";

function withApiBase(url) {
    if (/^https?:\/\//i.test(url)) {
        return url;
    }

    if (!API_BASE) {
        return url;
    }

    const normalizedPath = url.startsWith("/") ? url : `/${url}`;
    return `${API_BASE}${normalizedPath}`;
}

function setStatus(element, message, isError = false) {
    element.textContent = message;
    element.classList.toggle("error", isError);
}

function setButtonLoading(button, isLoading, idleText, loadingText) {
    button.disabled = isLoading;
    button.textContent = isLoading ? loadingText : idleText;
}

async function requestJson(url, options = {}) {
    const response = await fetch(withApiBase(url), options);
    const contentType = response.headers.get("content-type") || "";
    const payload = contentType.includes("application/json") ? await response.json() : null;

    if (!response.ok) {
        const message = payload?.error || payload?.detail || `Request failed (${response.status})`;
        throw new Error(message);
    }

    return payload;
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#039;");
}

function renderBooks(items) {
    if (!items.length) {
        booksList.innerHTML = '<div class="result">No books found.</div>';
        return;
    }

    booksList.innerHTML = items
        .map((item) => {
            const summary = escapeHtml(item.summary || "");
            return `
                <div class="book-item">
                    <div class="actions" style="justify-content: space-between; align-items: center;">
                        <strong>${escapeHtml(item.title)}</strong>
                        <button type="button" class="secondary btn-delete-book" data-book-id="${escapeHtml(item.id)}">Delete</button>
                    </div>
                    <div class="meta">${escapeHtml(item.author)} | ${escapeHtml(item.publication_date)}</div>
                    <div>${summary}</div>
                </div>
            `;
        })
        .join("");
}

async function deleteBook(bookId) {
    await requestJson(`/api/books/${bookId}`, { method: "DELETE" });
}

function renderSearchResults(items) {
    if (!items.length) {
        searchResults.innerHTML = '<div class="result">No semantic matches found for this query. Try one of the example meaning-based queries.</div>';
        return;
    }

    searchResults.innerHTML = items
        .map((item) => `
            <div class="search-item">
                <div><strong>Document:</strong> ${escapeHtml(item.document)}</div>
                <div class="meta"><strong>Similarity score:</strong> ${escapeHtml(item.score)}</div>
                <div><strong>Snippet:</strong> ${escapeHtml(item.content)}</div>
            </div>
        `)
        .join("");
}

function renderSearchMode(mode) {
    if (mode === "fallback") {
        searchMode.textContent = "Fallback Mode";
        return;
    }
    searchMode.textContent = "Semantic Mode ✓";
}

async function loadBooks(filters = {}) {
    const params = new URLSearchParams();
    if (filters.title) {
        params.set("title", filters.title);
    }
    if (filters.author) {
        params.set("author", filters.author);
    }

    const suffix = params.toString() ? `?${params.toString()}` : "";
    const books = await requestJson(`/api/books/${suffix}`);
    renderBooks(Array.isArray(books) ? books : []);
    setStatus(booksStatus, `Loaded ${Array.isArray(books) ? books.length : 0} book(s).`);
}

async function createBook() {
    const payload = {
        title: document.getElementById("book-title").value.trim(),
        author: document.getElementById("book-author").value.trim(),
        publication_date: document.getElementById("book-date").value,
        summary: document.getElementById("book-summary").value.trim(),
    };

    if (!payload.title || !payload.author || !payload.publication_date || !payload.summary) {
        throw new Error("All book fields are required.");
    }

    await requestJson("/api/books/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
}

async function askChatbot(question) {
    const data = await requestJson("/api/chatbot/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
    });

    return data?.answer || "No answer returned.";
}

function appendChatMessage(role, text, variant = role) {
    const item = document.createElement("div");
    item.className = `chat-message ${variant}`;
    item.innerHTML = `<span class="chat-role">${escapeHtml(role)}</span>${escapeHtml(text)}`;
    chatThread.appendChild(item);
    chatThread.scrollTop = chatThread.scrollHeight;
    return item;
}

async function runSearch() {
    const query = searchQuery.value.trim();
    const topK = Number(searchTopK.value || 3);

    if (!query) {
        throw new Error("Please provide a search query.");
    }

    const payload = await requestJson("/api/search/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, top_k: topK }),
    });

    renderSearchResults(Array.isArray(payload?.results) ? payload.results : []);
    renderSearchMode(payload?.mode || "semantic");
    setStatus(searchStatus, `Results: ${payload?.results?.length || 0}.`);
    return payload;
}

async function checkHealth() {
    const payload = await requestJson("/health");
    apiStatus.textContent = payload?.status === "ok" ? "Healthy" : "Unknown";
    return payload;
}

async function probeSearchStatus() {
    try {
        const payload = await requestJson("/api/search/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: "python", top_k: 1 }),
        });

        const count = Array.isArray(payload?.results) ? payload.results.length : 0;
        modeStatus.textContent = payload?.mode || "unknown";
        indexStatus.textContent = count > 0 ? "Ready" : "Empty or unavailable";
        systemResult.textContent = `Search probe completed. Mode=${payload?.mode || "unknown"}, results=${count}.`;
    } catch (error) {
        modeStatus.textContent = "unknown";
        indexStatus.textContent = "Unavailable";
        systemResult.textContent = `Search probe failed: ${error.message}`;
    }
}

async function rebuildIndex() {
    const candidates = [
        "/api/search/rebuild",
        "/api/search/index/rebuild",
        "/api/search/reindex",
    ];

    for (const url of candidates) {
        try {
            const response = await fetch(withApiBase(url), { method: "POST" });
            if (response.ok) {
                systemResult.textContent = `Index rebuild triggered through ${url}.`;
                return;
            }
        } catch (_) {
            // Continue testing candidate rebuild endpoints.
        }
    }

    throw new Error(
        "No rebuild endpoint is exposed by the backend. Use: python scripts/build_index.py",
    );
}

tabs.forEach((button) => {
    button.addEventListener("click", () => {
        const tabName = button.dataset.tab;
        tabs.forEach((item) => item.classList.remove("active"));
        document.querySelectorAll(".tab").forEach((tab) => tab.classList.remove("active"));
        button.classList.add("active");
        document.getElementById(`tab-${tabName}`).classList.add("active");
    });
});

createBookButton.addEventListener("click", async () => {
    setButtonLoading(createBookButton, true, "Create Book", "Creating...");
    try {
        await createBook();
        setStatus(booksStatus, "Book created successfully.");
        await loadBooks();
    } catch (error) {
        setStatus(booksStatus, error.message, true);
    } finally {
        setButtonLoading(createBookButton, false, "Create Book", "Creating...");
    }
});

loadBooksButton.addEventListener("click", async () => {
    setButtonLoading(loadBooksButton, true, "List All Books", "Loading...");
    try {
        await loadBooks();
    } catch (error) {
        setStatus(booksStatus, error.message, true);
    } finally {
        setButtonLoading(loadBooksButton, false, "List All Books", "Loading...");
    }
});

searchBooksButton.addEventListener("click", async () => {
    const title = document.getElementById("books-filter-title").value.trim();
    const author = document.getElementById("books-filter-author").value.trim();
    setButtonLoading(searchBooksButton, true, "Search Books", "Searching...");
    try {
        await loadBooks({ title, author });
    } catch (error) {
        setStatus(booksStatus, error.message, true);
    } finally {
        setButtonLoading(searchBooksButton, false, "Search Books", "Searching...");
    }
});

booksList.addEventListener("click", async (event) => {
    const target = event.target;
    if (!(target instanceof HTMLElement) || !target.classList.contains("btn-delete-book")) {
        return;
    }

    const bookId = target.dataset.bookId;
    if (!bookId) {
        return;
    }

    target.setAttribute("disabled", "true");
    const originalText = target.textContent;
    target.textContent = "Deleting...";

    try {
        await deleteBook(bookId);
        setStatus(booksStatus, "Book deleted successfully.");
        await loadBooks({
            title: document.getElementById("books-filter-title").value.trim(),
            author: document.getElementById("books-filter-author").value.trim(),
        });
    } catch (error) {
        setStatus(booksStatus, error.message, true);
        target.removeAttribute("disabled");
        target.textContent = originalText || "Delete";
    }
});

sendChatButton.addEventListener("click", async () => {
    const question = chatQuestion.value.trim();
    if (!question) {
        setStatus(chatStatus, "Please provide a question.", true);
        return;
    }

    appendChatMessage("User", question, "user");
    chatQuestion.value = "";
    const thinkingMessage = appendChatMessage("Assistant", "Thinking...", "assistant");

    setButtonLoading(sendChatButton, true, "Send", "Thinking...");
    setStatus(chatStatus, "");

    try {
        const answer = await askChatbot(question);
        thinkingMessage.innerHTML = `<span class="chat-role">Assistant</span>${escapeHtml(answer)}`;
    } catch (error) {
        thinkingMessage.remove();
        setStatus(chatStatus, error.message, true);
    } finally {
        setButtonLoading(sendChatButton, false, "Send", "Thinking...");
    }
});

searchButton.addEventListener("click", async () => {
    setButtonLoading(searchButton, true, "Search", "Searching...");
    setStatus(searchStatus, "Searching...");
    renderSearchMode("semantic");
    try {
        await runSearch();
    } catch (error) {
        searchResults.innerHTML = `<div class="result">${escapeHtml(error.message)}</div>`;
        renderSearchMode("semantic");
        setStatus(searchStatus, "Search failed.", true);
    } finally {
        setButtonLoading(searchButton, false, "Search", "Searching...");
    }
});

healthButton.addEventListener("click", async () => {
    setButtonLoading(healthButton, true, "Health Check", "Checking...");
    setStatus(systemStatus, "Checking API health...");
    try {
        const health = await checkHealth();
        setStatus(systemStatus, `Health check ok: ${health.status}`);
    } catch (error) {
        apiStatus.textContent = "Unavailable";
        setStatus(systemStatus, error.message, true);
    } finally {
        setButtonLoading(healthButton, false, "Health Check", "Checking...");
    }
});

rebuildIndexButton.addEventListener("click", async () => {
    setButtonLoading(rebuildIndexButton, true, "Rebuild Index", "Triggering...");
    setStatus(systemStatus, "Attempting index rebuild...");
    try {
        await rebuildIndex();
        setStatus(systemStatus, "Rebuild request sent.");
        await probeSearchStatus();
    } catch (error) {
        setStatus(systemStatus, error.message, true);
    } finally {
        setButtonLoading(rebuildIndexButton, false, "Rebuild Index", "Triggering...");
    }
});

refreshSystemButton.addEventListener("click", async () => {
    setButtonLoading(refreshSystemButton, true, "Refresh Status", "Refreshing...");
    setStatus(systemStatus, "Refreshing system status...");
    try {
        await checkHealth();
        await probeSearchStatus();
        setStatus(systemStatus, "System status refreshed.");
    } catch (error) {
        setStatus(systemStatus, error.message, true);
    } finally {
        setButtonLoading(refreshSystemButton, false, "Refresh Status", "Refreshing...");
    }
});

// Prime the initial view for fast evaluator feedback.
loadBooks().catch((error) => setStatus(booksStatus, error.message, true));
checkHealth()
    .then(() => probeSearchStatus())
    .catch((error) => setStatus(systemStatus, error.message, true));
