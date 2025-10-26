// src/app/layout.tsx
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';

// --- Estilos Globales ---
import './globals.css';

// --- Componentes Globales de UI ---
import { Toaster } from "@/components/ui/toaster"; // Para notificaciones
import { ThemeProvider } from "@/components/theme-provider"; // Para tema claro/oscuro (opcional pero profesional)

// --- Proveedores de Estado Global ---
import { AuthProvider } from '@/context/AuthContext';
import { QueryProvider } from '@/lib/query-provider'; // Wrapper para TanStack Query

const inter = Inter({ subsets: ['latin'] });

// Metadatos para SEO y Pestaña del Navegador
export const metadata: Metadata = {
  title: 'DocFlow - Gestión Documental Inteligente',
  description: 'Organice, asegure y potencie sus documentos.',
};


/**
* El Layout Raíz envuelve cada página de la aplicación.
*
* Responsabilidades:
* 1. Definir los tags `<html>` y `<body>`.
* 2. Cargar la fuente y los estilos globales.
* 3. Inyectar todos los proveedores de contexto globales (Autenticación, Query Client, Tema, etc.).
* 4. Renderizar el componente global de Toaster para notificaciones.
*/
export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="es" suppressHydrationWarning>
      <body className={inter.className}>
        <ThemeProvider
          attribute="class"
          defaultTheme="system"
          enableSystem
        >
          {/* AuthProvider necesita envolver a QueryProvider si QueryProvider depende de la auth */}
          <AuthProvider>
            <QueryProvider>
                {children}
                <Toaster />
            </QueryProvider>
          </AuthProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}

// Nota: QueryProvider y ThemeProvider son componentes wrapper.
// QueryProvider encapsula el QueryClientProvider de TanStack Query.
// ThemeProvider es un estándar si se usa 'next-themes'.
