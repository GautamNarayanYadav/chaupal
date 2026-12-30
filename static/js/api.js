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

// Post card: no inline comment box here. Tapping the comment icon (or
// "View all comments") opens the post page, where comments live.
function postHtml(post, extraClass = "", showCommentsLink = true) {
  const img = post.image ? `<img class="post-img" src="${post.image}" alt="Post photo">` : "";
  const textClass = post.image ? "" : " text-post";
  const commentsLink = showCommentsLink && post.comments_count
    ? `<a class="view-comments" href="/post/${post.id}/">View all ${post.comments_count} comments</a>`
    : "";
  return `<article class="card ${extraClass}${textClass}">
    <div class="post-head">${avatarHtml(post.author)}
      <div><a href="/profile/${post.author.username}/"><b>${esc(post.author.username)}</b></a>
      <div class="muted">${new Date(post.created_at).toLocaleString()}</div></div>
    </div>
    ${img}
    <div class="actions">
      <button onclick="toggleLike(${post.id}, this)" aria-label="Like">${post.is_liked ? "❤️" : "🤍"}</button>
      <a href="/post/${post.id}/" aria-label="Comments">💬${post.comments_count ? ` <span class="comment-count">${post.comments_count}</span>` : ""}</a>
      <button onclick="sharePost(${post.id})" aria-label="Share">↗️</button>
      <button class="save-btn" onclick="toggleSave(${post.id}, this)" aria-label="Save">${post.is_saved ? "🔖" : "🏷️"}</button>
    </div>
    <div class="likes-count" data-likes="${post.id}">${post.likes_count} likes</div>
    ${post.caption ? `<p class="caption"><b>${esc(post.author.username)}</b> ${esc(post.caption)}</p>` : ""}
    ${commentsLink}
  </article>`;
}

// Pagination: the API returns a "next" URL. Turn it back into a path
// our api() helper can call for the next page.
function nextPagePath(next) {
  if (!next) return null;
  const url = new URL(next, location.origin);
  return url.pathname.replace(/^\/api/, "") + url.search;
}

// Instagram-style infinite scroll: a sentinel div sits after the list.
// When scrolling brings it near the screen, the next page loads on its
// own. loadNext() must return true while more pages are left.
function infiniteScroll(sentinelId, loadNext) {
  const sentinel = document.getElementById(sentinelId);
  let loading = false;
  async function check() {
    if (loading || !sentinel) return;
    loading = true;
    try {
      let more = true;
      while (more && sentinel.getBoundingClientRect().top < innerHeight + 400) {
        more = await loadNext();
      }
    } finally {
      loading = false;
    }
  }
  new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) check();
  }, {rootMargin: "400px"}).observe(sentinel);
  sentinel.onclick = check; // tap to retry if a page failed to load
  return {check};
}

// Sentinel look: spinner while more pages exist, end note after the last.
function setScrollState(sentinelId, hasNext, hasItems) {
  const sentinel = document.getElementById(sentinelId);
  if (!sentinel) return;
  if (hasNext) {
    sentinel.innerHTML = '<div class="spinner" aria-label="Loading more"></div>';
  } else if (hasItems) {
    sentinel.innerHTML = '<p class="muted scroll-end">You are all caught up ✓</p>';
  } else {
    sentinel.innerHTML = "";
  }
}

async function toggleLike(id, btn) {
  const data = await api(`/posts/${id}/like/`, { method: "POST" });
  btn.textContent = data.liked ? "❤️" : "🤍";
  const likes = document.querySelector(`[data-likes="${id}"]`);
  if (likes) likes.textContent = data.likes_count + " likes";
}

async function sharePost(id) {
  const url = location.origin + "/post/" + id + "/";
  if (navigator.share) {
    try { await navigator.share({ url }); } catch (e) {}
  } else if (navigator.clipboard) {
    await navigator.clipboard.writeText(url);
    alert("Post link copied.");
  }
}

async function toggleSave(id, btn) {
  const data = await api(`/posts/${id}/save/`, { method: "POST" });
  btn.textContent = data.saved ? "🔖" : "🏷️";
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
