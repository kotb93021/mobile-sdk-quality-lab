(() => {
  const TOKENS = {
    editor: "training-editor-token",
    reader: "training-reader-token",
    none: null,
  };

  const stateEl = document.getElementById("catalog-state");
  const statusEl = document.getElementById("status-message");
  const validationEl = document.getElementById("validation-message");
  const listEl = document.getElementById("story-list");
  const emptyEl = document.getElementById("empty-message");
  const recoverEl = document.getElementById("recover-button");
  const roleEl = document.getElementById("role-select");
  const storyIdEl = document.getElementById("story-id");
  const expiresEl = document.getElementById("expires-at");

  function setState(name) {
    stateEl.textContent = `Catalog state: ${name}`;
    stateEl.dataset.state = name;
    stateEl.dataset.testid = "catalog-state";
  }

  function showStatus(text, { recover = false } = {}) {
    if (!text) {
      statusEl.hidden = true;
      statusEl.textContent = "";
      recoverEl.hidden = true;
      return;
    }
    statusEl.hidden = false;
    statusEl.textContent = text;
    recoverEl.hidden = !recover;
  }

  function showValidation(text) {
    if (!text) {
      validationEl.hidden = true;
      validationEl.textContent = "";
      return;
    }
    validationEl.hidden = false;
    validationEl.textContent = text;
  }

  function token() {
    return TOKENS[roleEl.value];
  }

  function parseExpires(raw) {
    const trimmed = raw.trim();
    if (trimmed === "") {
      return { ok: true, value: null };
    }
    if (!/^-?\d+$/.test(trimmed)) {
      return { ok: false, message: "Expiration must be an integer or empty for null." };
    }
    return { ok: true, value: Number(trimmed) };
  }

  async function api(method, path, body) {
    const headers = {};
    const auth = token();
    if (auth) {
      headers.Authorization = `Bearer ${auth}`;
    }
    let payload;
    if (body !== undefined) {
      headers["Content-Type"] = "application/json";
      payload = JSON.stringify(body);
    }
    const response = await fetch(path, { method, headers, body: payload });
    const raw = await response.text();
    let data = null;
    if (raw) {
      try {
        data = JSON.parse(raw);
      } catch (_error) {
        data = raw;
      }
    }
    return { status: response.status, data, ok: response.ok };
  }

  function renderStories(stories) {
    listEl.innerHTML = "";
    if (!stories.length) {
      emptyEl.hidden = false;
      setState("Empty");
      return;
    }
    emptyEl.hidden = true;
    setState("Content");
    for (const story of stories) {
      const item = document.createElement("li");
      item.dataset.testid = `story-row-${story.id}`;
      const idSpan = document.createElement("span");
      idSpan.dataset.testid = "story-id-value";
      idSpan.textContent = String(story.id);
      const expiresSpan = document.createElement("span");
      expiresSpan.dataset.testid = "story-expires-value";
      expiresSpan.textContent =
        story.expiresAtMillis === null ? "null" : String(story.expiresAtMillis);
      item.append(idSpan, expiresSpan);
      listEl.appendChild(item);
    }
  }

  /** Maps API failure outcomes to the Error catalog UI state. */
  function mapFailureToState(_status, message) {
    setState("Error");
    showStatus(message || "Request failed.", { recover: true });
    emptyEl.hidden = true;
  }

  // Ignore stale responses when a newer loadCatalog started (role change / reload).
  let catalogLoadGeneration = 0;

  async function loadCatalog() {
    const generation = ++catalogLoadGeneration;
    showValidation("");
    showStatus("");
    setState("Loading");
    listEl.innerHTML = "";
    emptyEl.hidden = true;
    try {
      const result = await api("GET", "/v1/stories");
      if (generation !== catalogLoadGeneration) {
        return result;
      }
      if (result.status === 401 || result.status === 403) {
        mapFailureToState(result.status, result.data?.error?.message || "Unauthorized.");
        return result;
      }
      if (!result.ok) {
        mapFailureToState(
          result.status,
          result.data?.error?.message || `HTTP ${result.status}`,
        );
        return result;
      }
      const stories = result.data.stories || [];
      renderStories(stories);
      return result;
    } catch (error) {
      if (generation !== catalogLoadGeneration) {
        return { status: 0, data: null, ok: false };
      }
      mapFailureToState(0, error?.message || "Network failure.");
      return { status: 0, data: null, ok: false };
    }
  }

  async function onCreate(event) {
    event.preventDefault();
    showValidation("");
    const storyId = storyIdEl.value.trim();
    if (!storyId) {
      showValidation("Story ID is required.");
      return;
    }
    const expires = parseExpires(expiresEl.value);
    if (!expires.ok) {
      showValidation(expires.message);
      return;
    }
    const result = await api("POST", "/v1/stories", {
      id: storyId,
      expiresAtMillis: expires.value,
    });
    if (!result.ok) {
      showValidation(result.data?.error?.message || `Create failed (${result.status}).`);
      if (result.status >= 500) {
        mapFailureToState(result.status, result.data?.error?.message || "Server error.");
      }
      return;
    }
    await loadCatalog();
  }

  async function onUpdate() {
    showValidation("");
    const storyId = storyIdEl.value.trim();
    if (!storyId) {
      showValidation("Story ID is required.");
      return;
    }
    const expires = parseExpires(expiresEl.value);
    if (!expires.ok) {
      showValidation(expires.message);
      return;
    }
    const result = await api("PATCH", `/v1/stories/${encodeURIComponent(storyId)}`, {
      expiresAtMillis: expires.value,
    });
    if (!result.ok) {
      showValidation(result.data?.error?.message || `Update failed (${result.status}).`);
      return;
    }
    await loadCatalog();
  }

  async function onDelete() {
    showValidation("");
    const storyId = storyIdEl.value.trim();
    if (!storyId) {
      showValidation("Story ID is required.");
      return;
    }
    const result = await api("DELETE", `/v1/stories/${encodeURIComponent(storyId)}`);
    if (!result.ok) {
      showValidation(result.data?.error?.message || `Delete failed (${result.status}).`);
      return;
    }
    await loadCatalog();
  }

  document.getElementById("reload-button").addEventListener("click", () => {
    loadCatalog();
  });
  recoverEl.addEventListener("click", () => {
    loadCatalog();
  });
  document.getElementById("story-form").addEventListener("submit", onCreate);
  document.getElementById("update-button").addEventListener("click", onUpdate);
  document.getElementById("delete-button").addEventListener("click", onDelete);
  roleEl.addEventListener("change", () => {
    loadCatalog();
  });

  loadCatalog();
})();
