// src/app/dashboard/documents/page.tsx
"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";

// Importación de nuestro cliente de API robusto
import apiClient from "@/lib/axios";

// Importación de componentes de UI
import { Button } from "@/components/ui/button";
import { PlusCircle } from "lucide-react";

// Importación de los componentes especializados de la aplicación
import { columns } from "@/components/documents/columns";
import { DocumentsDataTable } from "@/components/documents/data-table";
import { UploadDialog } from "@/components/documents/upload-dialog";
import { DataTableSkeleton } from "@/components/documents/data-table-skeleton"; // Un componente de esqueleto
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Terminal } from "lucide-react";


// Definimos el tipo de datos que esperamos de la API
// Esto nos da autocompletado y seguridad de tipos.
// Debería coincidir con el DocumentListSerializer de Django.
interface DocumentData {
    id: string;
    document_code: string;
    latest_version: {
        title: string;
        version_number: number;
        uploaded_at: string;
    } | null;
    process_name: string;
}

/**
* Página principal de la gestión documental.
*
* Esta página es responsable de:
* 1. Obtener la lista de documentos de la compañía usando TanStack Query.
* 2. Manejar los estados de carga (loading) y error.
* 3. Renderizar la tabla de documentos con los datos obtenidos.
* 4. Controlar la visibilidad del modal para subir nuevos documentos.
*/
export default function DocumentsPage() {
    // Estado para controlar si el diálogo de subida está abierto o cerrado.
    const [isUploadDialogOpen, setIsUploadDialogOpen] = useState(false);

    // Función para obtener los documentos desde nuestra API.
    // TanStack Query manejará el cacheo, los reintentos y la actualización en segundo plano.
    const fetchDocuments = async (): Promise<DocumentData[]> => {
        const { data } = await apiClient.get('/documents/');
        return data;
    };

    // El hook useQuery de TanStack Query es el corazón de nuestro data fetching.
    const {
        data: documents,
        isLoading,
        isError,
        error // Contiene el objeto de error si la petición falla
    } = useQuery<DocumentData[], Error>({
        // La 'queryKey' es única para esta petición. Si otra parte de la app la usa,
        // compartirán los datos cacheados. También se usa para invalidar y re-hacer fetch.
        queryKey: ['documents'],
        queryFn: fetchDocuments,
    });

    // --- Renderizado Condicional ---

    // 1. Estado de Carga (Loading)
    if (isLoading) {
        // Mostramos un 'esqueleto' de la tabla para una mejor UX.
        // Esto le da al usuario una idea de cómo se verá la página una vez cargada.
        return (
            <div className="container mx-auto py-10">
                <div className="flex justify-between items-center mb-6">
                    <h1 className="text-3xl font-bold tracking-tight">Gestión Documental</h1>
                </div>
                <DataTableSkeleton />
            </div>
        );
    }

    // 2. Estado de Error
    if (isError) {
        // Mostramos un mensaje de error claro y descriptivo.
        return (
            <div className="container mx-auto py-10">
                    <Alert variant="destructive">
                        <Terminal className="h-4 w-4" />
                        <AlertTitle>Error al Cargar los Documentos</AlertTitle>
                        <AlertDescription>
                            No se pudo establecer conexión con el servidor. Por favor, intente de nuevo más tarde.
                            <p className="mt-2 text-xs">Detalles: {error?.message || "Error desconocido"}</p>
                        </AlertDescription>
                </Alert>
            </div>
        )
    }

    // 3. Estado Exitoso (pero posiblemente sin datos)
    // El 'documents' ya estará disponible aquí. Si la petición fue exitosa, no será 'undefined'.
    return (
        <div className="container mx-auto py-10">
            {/* Encabezado y Botón de Acción Principal */}
            <div className="flex justify-between items-center mb-6">
                <h1 className="text-3xl font-bold tracking-tight">Gestión Documental</h1>

                <UploadDialog
                    isOpen={isUploadDialogOpen}
                    onClose={() => setIsUploadDialogOpen(false)}
                >
                    <Button onClick={() => setIsUploadDialogOpen(true)}>
                        <PlusCircle className="mr-2 h-4 w-4" />
                        Subir Nuevo Documento
                    </Button>
                </UploadDialog>
            </div>

            {/* Renderizado de la tabla con los datos obtenidos */}
            {/* Si no hay documentos, el propio componente de la tabla mostrará un mensaje de 'No results' */}
            <DocumentsDataTable columns={columns} data={documents || []} />
        </div>
    );
}
