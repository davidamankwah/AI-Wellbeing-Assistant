
import axios from "axios";

// Connect React to the local FastAPI backend
const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
});

// Attach the JWT token to authenticated requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export default api;
