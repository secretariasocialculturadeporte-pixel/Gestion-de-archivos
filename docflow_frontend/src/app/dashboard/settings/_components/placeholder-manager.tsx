// src/app/dashboard/settings/_components/placeholder-manager.tsx
"use client";

import { Button } from "@/components/ui/button";

interface PlaceholderCatalogManagerProps {
    catalogName: string;
}

/**
* Un componente placeholder que simula la UI para gestionar un catálogo.
* En la implementación real, esto incluiría una tabla de datos,
* un diálogo para crear/editar entradas, y lógica de 'useQuery' y 'useMutation'.
*/
export function PlaceholderCatalogManager({ catalogName }: PlaceholderCatalogManagerProps) {
    return (
        <div className="space-y-4">
            <div className="flex justify-end">
                <Button>Añadir Nuevo {catalogName}</Button>
            </div>
            <div className="border rounded-lg p-8 text-center text-muted-foreground">
                <p>Tabla de datos para gestionar: <strong>{catalogName}</strong></p>
                <p className="text-sm mt-2">(Implementación con Tanstack Table y API CRUD aquí)</p>
            </div>
        </div>
    );
}
