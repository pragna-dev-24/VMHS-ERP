
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.DEV
  ? "http://127.0.0.1:8000/api/"
  : "https://vmhs-erp.onrender.com/api/",
  headers: {
    "Content-Type": "application/json",
  },
  timeout: 60000,
});

// Attach the saved login token to every API request.
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("vmhs_token");

    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// Handle expired or invalid authentication.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const hadToken = Boolean(localStorage.getItem("vmhs_token"));

      localStorage.removeItem("vmhs_token");

      if (hadToken) {
        window.dispatchEvent(new Event("vmhs-session-expired"));
      }
    }

    return Promise.reject(error);
  }
);

export async function login(username, password) {
  const response = await api.post("login/", {
    username,
    password,
  });

  if (!response.data?.token) {
    throw new Error("Login succeeded but the server did not return a token.");
  }

  localStorage.setItem("vmhs_token", response.data.token);

  return response.data;
}

export function logout() {
  localStorage.removeItem("vmhs_token");
}

export function getErrorMessage(error) {
  if (error.response?.data) {
    const data = error.response.data;

    if (typeof data === "string") {
      return data;
    }

    if (data.detail) {
      return String(data.detail);
    }

    if (data.non_field_errors) {
      return data.non_field_errors.join(" ");
    }

    return Object.entries(data)
      .map(([field, messages]) => {
        const message = Array.isArray(messages)
          ? messages.join(", ")
          : typeof messages === "object"
            ? JSON.stringify(messages)
            : String(messages);

        return `${field.replaceAll("_", " ")}: ${message}`;
      })
      .join(" | ");
  }

  if (error.code === "ECONNABORTED") {
    return "The server took too long to respond. Please try again.";
  }

  if (!error.response) {
    return "Cannot connect to the Django server. Check that the backend is running.";
  }

  return error.message || "Something went wrong. Please try again.";
}

export async function getCurrentUser() {
  const response = await api.get("me/");
  return response.data;
}


export default api;

