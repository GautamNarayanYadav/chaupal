// Small helper: every page calls the API through this.
const API = "/api";

function token() {
  return localStorage.getItem("access");
}

async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token()) headers["Authorization"] = "Bearer " + token();
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(options.body);
  }
  const res = await fetch(API + path, { ...options, headers });
  if (res.status === 401 && path !== "/auth/login/") {
    location.href = "/login/";
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw data;
  return data;
}

function esc(text) {
  const div = document.createElement("div");
  div.textContent = text || "";
  return div.innerHTML;
}

function avatarHtml(user) {
  if (user.avatar) return `<div class="avatar"><img src="${user.avatar}"></div>`;
  const letter = (user.username || "?")[0].toUpperCase();
  return `<div class="avatar">${letter}</div>`;
}

function postHtml(post, extraClass = "") {
  const img = post.image ? `<img class="post-img" src="${post.image}" alt="Post photo">` : "";
  const textClass = post.image ? "" : " text-post";
  return `<article class="card ${extraClass}${textClass}">
    <div class="post-head">${avatarHtml(post.author)}
      <div><a href="/profile/${post.author.username}/"><b>${esc(post.author.username)}</b></a>
      <div class="muted">${new Date(post.created_at).toLocaleString()}</div></div>
    </div>
    ${img}${post.caption ? `<p class="caption"><b>${esc(post.author.username)}</b> ${esc(post.caption)}</p>` : ""}
    <div class="actions">
      <button onclick="toggleLike(${post.id}, this)">${post.is_liked ? "❤️" : "🤍"} ${post.likes_count}</button>
      <a href="/post/${post.id}/">💬 ${post.comments_count}</a>
      <button onclick="toggleSave(${post.id}, this)">${post.is_saved ? "🔖 Saved" : "🔖 Save"}</button>
    </div>
  </article>`;
}

async function toggleLike(id, btn) {
  const data = await api(`/posts/${id}/like/`, { method: "POST" });
  btn.textContent = (data.liked ? "❤️ " : "🤍 ") + data.likes_count;
}

async function toggleSave(id, btn) {
  const data = await api(`/posts/${id}/save/`, { method: "POST" });
  btn.textContent = data.saved ? "🔖 Saved" : "🔖 Save";
}

function applyTheme() {
  if (localStorage.getItem("theme") === "dark") document.body.classList.add("dark");
}

function toggleTheme() {
  const dark = document.body.classList.toggle("dark");
  localStorage.setItem("theme", dark ? "dark" : "light");
}

function logout() {
  localStorage.removeItem("access");
  localStorage.removeItem("refresh");
  location.href = "/login/";
}

applyTheme();
