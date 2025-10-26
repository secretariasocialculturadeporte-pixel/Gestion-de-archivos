// src/context/AuthContext.tsx
"use client";

import { createContext, useContext, useState, useEffect, ReactNode, useCallback } from 'react';

// ==========================================================
// Tipos
// ==========================================================
interface Company {
    id: string; // uuid
    name: string;
    code: string;
}

interface User {
    id: string; // uuid
    username: string;
    email: string;
    company: Company | null;
    role: 'ADMIN' | 'EDITOR' | 'VIEWER';
}

interface AuthTokens {
    access: string;
    refresh: string;
}

// `isAuthenticated` puede ser true, false, o null (mientras carga).
// `isLoading` maneja el estado de carga inicial.
interface AuthContextType {
    user: User | null;
    tokens: AuthTokens | null;
    login: (newTokens: AuthTokens, newUser: User) => void;
    logout: () => void;
    isAuthenticated: boolean | null;
    isLoading: boolean;
}


// ==========================================================
// Contexto
// ==========================================================
const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Nombre de las claves para localStorage
const AUTH_TOKENS_KEY = 'docflow_auth_tokens';
const USER_INFO_KEY = 'docflow_user_info';

/**
* Proveedor que envuelve la aplicación y gestiona el estado de autenticación.
*/
export function AuthProvider({ children }: { children: ReactNode }) {
    const [user, setUser] = useState<User | null>(null);
    const [tokens, setTokens] = useState<AuthTokens | null>(null);
    const [isLoading, setIsLoading] = useState(true);

    // Efecto de carga inicial para hidratar el estado desde localStorage.
    useEffect(() => {
        try {
            const storedTokens = localStorage.getItem(AUTH_TOKENS_KEY);
            const storedUser = localStorage.getItem(USER_INFO_KEY);

            if (storedTokens && storedUser) {
                setTokens(JSON.parse(storedTokens));
                setUser(JSON.parse(storedUser));
            }
        } catch (error) {
            // Si hay un error de parseo (datos corruptos), limpiamos el estado.
            console.error("Failed to load auth state from localStorage:", error);
            localStorage.removeItem(AUTH_TOKENS_KEY);
            localStorage.removeItem(USER_INFO_KEY);
        } finally {
            // Ya sea que se cargaron los datos o no, la carga inicial ha terminado.
            setIsLoading(false);
        }
    }, []);

    const login = useCallback((newTokens: AuthTokens, newUser: User) => {
        setTokens(newTokens);
        setUser(newUser);
        // Guardar el estado en localStorage de forma segura
        localStorage.setItem(AUTH_TOKENS_KEY, JSON.stringify(newTokens));
        localStorage.setItem(USER_INFO_KEY, JSON.stringify(newUser));
    }, []);

    const logout = useCallback(() => {
        setTokens(null);
        setUser(null);
        // Limpiar localStorage y redirigir
        localStorage.removeItem(AUTH_TOKENS_KEY);
        localStorage.removeItem(USER_INFO_KEY);
        // La redirección puede ser manejada por un hook o componente que use este contexto.
        // Forzar un reload puede ayudar a limpiar el estado de toda la app.
        window.location.href = '/login';
    }, []);

    // El estado de autenticación es `null` durante la carga inicial.
    // Esto es crucial para los componentes de redirección, para que esperen a
    // que el estado se resuelva antes de decidir si redirigen o no.
    const isAuthenticated = isLoading ? null : !!tokens;

    const value = { user, tokens, login, logout, isAuthenticated, isLoading };

    return (
        <AuthContext.Provider value={value}>
            {children}
        </AuthContext.Provider>
    );
}

/**
* Hook personalizado para consumir el AuthContext de forma segura y fácil.
*/
export function useAuth() {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
}
