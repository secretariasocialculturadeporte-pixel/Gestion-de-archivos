// src/app/page.tsx
"use client";

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/context/AuthContext';
import { Spinner } from '@/components/ui/spinner';

/**
* Página Raíz - Actúa como un router inteligente.
*
* Su única responsabilidad es redirigir al usuario al lugar correcto
* basándose en su estado de autenticación. Muestra un estado de carga
* mientras determina el estado.
*/
export default function HomePage() {
  const { isAuthenticated } = useAuth();
  const router = useRouter();

  useEffect(() => {
   // El estado de `isAuthenticated` puede ser:
    // null: Aún no se ha determinado (cargando desde localStorage).
    // true: El usuario está logueado.
    // false: El usuario no está logueado.
    if (isAuthenticated === true) {
      router.replace('/dashboard/documents');
    } else if (isAuthenticated === false) {
      router.replace('/login');
    }
    // Si es null, no hace nada y espera a que el contexto se actualice.
  }, [isAuthenticated, router]);

  // Muestra un spinner a pantalla completa mientras se decide a dónde redirigir.
  return (
    <div className="flex h-screen w-full items-center justify-center">
      <Spinner size="large" />
    </div>
  );
}
