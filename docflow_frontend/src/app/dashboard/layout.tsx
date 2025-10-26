// src/app/dashboard/layout.tsx
"use client"; // Este layout es interactivo, por lo que necesita ser un Client Component.

import { ReactNode, useEffect } from 'react';
import { useRouter } from 'next/navigation'; // Ojo: import de 'next/navigation' en App Router
import Link from 'next/link';
import { usePathname } from 'next/navigation';

// --- Iconos y Componentes de UI ---
import { FileText, Settings, LogOut, Bell, Building2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

// --- Lógica de Autenticación ---
import { useAuth } from '@/context/AuthContext';
import { Spinner } from '@/components/ui/spinner'; // Un componente de spinner genérico

// ==========================================================
// Componente: Header (Cabecera)
// ==========================================================
function DashboardHeader() {
    const { user, logout } = useAuth();

    // Mostramos un esqueleto mientras se carga la info del usuario
    if (!user) {
        return (
            <header className="flex h-16 items-center justify-end border-b bg-background px-4">
                <div className="h-8 w-8 rounded-full bg-muted animate-pulse" />
            </header>
        );
    }

    return (
        <header className="flex h-16 items-center justify-between border-b bg-background px-4 md:px-6">
            {/* Nombre de la compañía del usuario */}
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
                <Building2 className="h-5 w-5" />
                <span className="font-semibold">{user.company?.name || 'Compañía No Asignada'}</span>
            </div>

            <div className="flex items-center gap-4">
                <Button variant="ghost" size="icon">
                    <Bell className="h-5 w-5" />
                    <span className="sr-only">Toggle notifications</span>
                </Button>

                <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="rounded-full">
                            {/* Placeholder de Avatar */}
                            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground">
                                {user.username.charAt(0).toUpperCase()}
                            </div>
                        </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                        <DropdownMenuLabel>Mi Cuenta</DropdownMenuLabel>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem>Perfil</DropdownMenuItem>
                        <DropdownMenuItem asChild>
                            <Link href="/dashboard/settings">Configuración</Link>
                        </DropdownMenuItem>
                        <DropdownMenuSeparator />
                        <DropdownMenuItem onClick={logout}>
                            <LogOut className="mr-2 h-4 w-4"/>
                            Cerrar Sesión
                        </DropdownMenuItem>
                    </DropdownMenuContent>
                </DropdownMenu>
            </div>
        </header>
    );
}

// ==========================================================
// Componente: Sidebar (Barra de Navegación Lateral)
// ==========================================================
function DashboardSidebar() {
    const pathname = usePathname();
    const navItems = [
        { href: '/dashboard/documents', icon: FileText, label: 'Documentos' },
        { href: '/dashboard/settings', icon: Settings, label: 'Configuración' },
    ];

    return (
        <aside className="hidden border-r bg-muted/40 md:block">
            <div className="flex h-full max-h-screen flex-col gap-2">
                <div className="flex h-16 items-center border-b px-6">
                    <Link href="/dashboard/documents" className="flex items-center gap-2 font-semibold">
                        {/* Aquí iría el logo */}
                        <span className="">DocFlow</span>
                    </Link>
                </div>
                <div className="flex-1">
                    <nav className="grid items-start px-4 text-sm font-medium">
                        {navItems.map(item => (
                            <Link
                                key={item.href}
                                href={item.href}
                                className={`flex items-center gap-3 rounded-lg px-3 py-2 transition-all hover:text-primary ${
                                    pathname.startsWith(item.href) ? 'bg-muted text-primary' : 'text-muted-foreground'
                                }`}
                            >
                                <item.icon className="h-4 w-4" />
                                {item.label}
                            </Link>
                        ))}
                    </nav>
                </div>
            </div>
        </aside>
    );
}

// ==========================================================
// Componente Principal: DashboardLayout
// ==========================================================
export default function DashboardLayout({ children }: { children: ReactNode }) {
    const { isAuthenticated, user } = useAuth();
    const router = useRouter();

    // Efecto para proteger la ruta. Se ejecuta en el cliente.
    useEffect(() => {
        // Si el estado de autenticación ya está cargado y no es válido, redirigir al login.
        if (isAuthenticated === false) {
            router.replace('/login');
        }
    }, [isAuthenticated, router]);

    // Muestra un estado de carga global mientras el AuthContext se hidrata
    // desde localStorage. Esto previene un "flash" de la página de login.
    if (!isAuthenticated || !user) {
        return (
            <div className="flex h-screen items-center justify-center">
                <Spinner size="large" />
            </div>
        );
    }

    // Una vez autenticado, renderiza la plantilla principal de la aplicación.
    return (
        <div className="grid min-h-screen w-full md:grid-cols-[220px_1fr] lg:grid-cols-[280px_1fr]">
            <DashboardSidebar />
            <div className="flex flex-col">
                <DashboardHeader />
                <main className="flex flex-1 flex-col gap-4 p-4 md:gap-8 md:p-8 bg-muted/40">
                    {children}
                </main>
            </div>
        </div>
    );
}
