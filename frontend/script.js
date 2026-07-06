const API_BASE = window.location.origin;
let token = localStorage.getItem('access_token') || '';

function showOutput(title, data, isFriendly = false) {
  const output = document.getElementById('output');

  if (isFriendly) {
    output.innerHTML = `
      <div class="success-box">
        <h3>${title}</h3>
        <p>${data.message}</p>
        <div class="token-chip">${data.badge}</div>
        <p>${data.details}</p>
      </div>
    `;
    return;
  }

  output.innerHTML = `<h3>${title}</h3><pre>${JSON.stringify(data, null, 2)}</pre>`;
}

function setStatus(message, isSuccess = true) {
  const status = document.getElementById('status');
  status.textContent = message;
  status.className = `status ${isSuccess ? 'success' : 'error'}`;
}

function updateTokenUI() {
  const authState = document.getElementById('auth-state');
  const authBadge = document.getElementById('auth-badge');

  if (token) {
    authState.textContent = 'Вы вошли в систему. Можно работать с защищёнными запросами.';
    authBadge.textContent = 'Авторизован';
    authBadge.className = 'badge success';
  } else {
    authState.textContent = 'Вы пока не авторизованы';
    authBadge.textContent = 'Ожидание';
    authBadge.className = 'badge neutral';
  }

  const label = token ? 'Токен сохранён и готов к использованию' : 'Токен не сохранён';
  setStatus(label, Boolean(token));
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  const text = await response.text();
  let data = text;

  try {
    data = text ? JSON.parse(text) : null;
  } catch {
    data = text;
  }

  if (!response.ok) {
    const detail = data?.detail || data?.message || text || 'Ошибка запроса';
    throw new Error(detail);
  }

  return data;
}

async function checkHello() {
  try {
    const data = await requestJson(`${API_BASE}/api/hello`);
    showOutput('GET /api/hello', data);
    setStatus('Успешно получен ответ от API', true);
  } catch (error) {
    showOutput('Ошибка', error.message);
    setStatus(error.message, false);
  }
}

async function registerUser() {
  const form = document.getElementById('register-form');
  const payload = Object.fromEntries(new FormData(form).entries());
  payload.age = Number(payload.age);

  try {
    const data = await requestJson(`${API_BASE}/persons/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    showOutput('POST /persons/', data);
    setStatus('Пользователь создан', true);
  } catch (error) {
    showOutput('Ошибка регистрации', error.message);
    setStatus(error.message, false);
  }
}

async function loginUser() {
  const form = document.getElementById('login-form');
  const formData = new FormData(form);
  const body = new URLSearchParams();
  body.append('username', formData.get('email'));
  body.append('password', formData.get('password'));

  try {
    const data = await requestJson(`${API_BASE}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString()
    });

    token = data.access_token;
    localStorage.setItem('access_token', token);
    updateTokenUI();
    showOutput('Вход выполнен успешно', {
      message: 'Добро пожаловать! Сессия активна, а токен сохранён в браузере для дальнейших запросов.',
      badge: 'Токен сохранён',
      details: 'Теперь можно получить посты или создать новый пост.'
    }, true);
    setStatus('Вход выполнен успешно. Можно работать с защищёнными запросами.', true);
  } catch (error) {
    showOutput('Ошибка входа', error.message);
    setStatus(error.message, false);
  }
}

function clearToken() {
  token = '';
  localStorage.removeItem('access_token');
  updateTokenUI();
  showOutput('Выход', {
    message: 'Сессия завершена. Токен удалён из браузера.',
    badge: 'Не авторизован',
    details: 'Вы можете снова войти в систему.'
  }, true);
}

async function getUserById() {
  const id = document.getElementById('user-id').value;
  try {
    const data = await requestJson(`${API_BASE}/persons/${id}`);
    showOutput(`GET /persons/${id}`, data);
    setStatus('Пользователь получен', true);
  } catch (error) {
    showOutput('Ошибка', error.message);
    setStatus(error.message, false);
  }
}

async function getPosts() {
  if (!token) {
    setStatus('Сначала войдите в систему', false);
    return;
  }

  try {
    const data = await requestJson(`${API_BASE}/posts/`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    showOutput('GET /posts/', data);
    setStatus('Посты загружены', true);
  } catch (error) {
    showOutput('Ошибка постов', error.message);
    setStatus(error.message, false);
  }
}

async function createPost() {
  if (!token) {
    setStatus('Сначала войдите в систему', false);
    return;
  }

  const form = document.getElementById('post-form');
  const payload = Object.fromEntries(new FormData(form).entries());

  try {
    const data = await requestJson(`${API_BASE}/posts/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`
      },
      body: JSON.stringify(payload)
    });
    showOutput('POST /posts/', data);
    setStatus('Пост создан', true);
    form.reset();
  } catch (error) {
    showOutput('Ошибка создания поста', error.message);
    setStatus(error.message, false);
  }
}

window.addEventListener('DOMContentLoaded', updateTokenUI);