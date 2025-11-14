import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";
let refreshInProgress = false;

if (!API_BASE) {
  console.warn("VITE_API_BASE_URL n'est pas défini, utilisation de la valeur par défaut:", API_BASE);
}

const api = axios.create({
  baseURL: API_BASE,
});

function getTokens() {
  const data = localStorage.getItem("agrico_tokens");
  return data ? JSON.parse(data) : null;
}

function setTokens(tokens) {
  localStorage.setItem("agrico_tokens", JSON.stringify(tokens));
}

api.interceptors.request.use((config) => {
  const tokens = getTokens();
  if (tokens?.access_token) {
    config.headers.Authorization = `Bearer ${tokens.access_token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      const tokens = getTokens();
      if (!tokens?.refresh_token || refreshInProgress) {
        return Promise.reject(error);
      }
      refreshInProgress = true;
      try {
        const { data } = await axios.post(`${API_BASE}/auth/refresh`, {
          refresh_token: tokens.refresh_token,
        });
        setTokens(data);
        original.headers.Authorization = `Bearer ${data.access_token}`;
        original._retry = true;
        refreshInProgress = false;
        return api(original);
      } catch (refreshError) {
        refreshInProgress = false;
        localStorage.removeItem("agrico_tokens");
      }
    }
    return Promise.reject(error);
  }
);

export { api, getTokens, setTokens };
