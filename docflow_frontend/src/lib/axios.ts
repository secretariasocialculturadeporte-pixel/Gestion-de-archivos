// src/lib/axios.ts

import axios from 'axios';
import { useAuth } from '@/context/AuthContext'; // Importar hook directamente no funciona en un módulo plain, esto es conceptual.

// Variable de entorno para la URL de la API
const baseURL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';

const apiClient = axios.create({
    baseURL: `${baseURL}/api/v1/`,
    headers: {
        'Content-Type': 'application/json'
    }
});

// --- 1. Interceptor de Petición ---
apiClient.interceptors.request.use(
    (config) => {
        // Obtenemos los tokens directamente de localStorage para no depender del estado de React
        const storedTokens = typeof window !== 'undefined' ? localStorage.getItem('docflow_auth_tokens') : null;
        if (storedTokens) {
            const tokens = JSON.parse(storedTokens);
            if (tokens?.access) {
                config.headers.Authorization = `Bearer ${tokens.access}`;
            }
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// --- 2. Interceptor de Respuesta (La Magia) ---
apiClient.interceptors.response.use(
    (response) => {
        // Cualquier código de estado dentro del rango de 2xx causa que esta función se active
        return response;
    },
    async (error) => {
        const originalRequest = error.config;

        // Comprueba si el error es un 401 y si no hemos reintentado ya esta petición.
        if (error.response?.status === 401 && !originalRequest._retry) {
            originalRequest._retry = true;

            try {
                // Obtenemos el refresh token de localStorage
                const storedTokens = localStorage.getItem('docflow_auth_tokens');
                if (!storedTokens) {
                    // Si no hay tokens, hacemos "logout" forzado.
                    window.location.href = '/login';
                    return Promise.reject(error);
                }
                const { refresh } = JSON.parse(storedTokens);

                // Hacemos la petición para obtener un nuevo token de acceso
                const response = await axios.post(`${baseURL}/api/token/refresh/`, { refresh });

                const { access } = response.data;
                const newTokens = { access, refresh }; // Asumimos que el refresh token no rota por simplicidad

                // Actualizamos los tokens en localStorage
                localStorage.setItem('docflow_auth_tokens', JSON.stringify(newTokens));

                // Actualizamos el header de la petición original y la reintentamos
                apiClient.defaults.headers.common['Authorization'] = `Bearer ${access}`;
                originalRequest.headers['Authorization'] = `Bearer ${access}`;

                return apiClient(originalRequest);

            } catch (refreshError) {
                // Si el refresh token falla (ej. también expiró), se limpia el estado y se redirige
                console.error("Unable to refresh token:", refreshError);
                localStorage.removeItem('docflow_auth_tokens');
                localStorage.removeItem('docflow_user_info');

                if (typeof window !== 'undefined') {
                    window.location.href = '/login';
                }

                return Promise.reject(refreshError);
            }
        }

        // Para cualquier otro error, simplemente lo propagamos
        return Promise.reject(error);
    }
);

export default apiClient;
