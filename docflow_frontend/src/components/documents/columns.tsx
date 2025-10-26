// src/components/documents/columns.tsx
"use client";

import { ColumnDef } from "@tanstack/react-table";
import { MoreHorizontal, ArrowUpDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuLabel,
    DropdownMenuSeparator,
    DropdownMenuTrigger
} from "@/components/ui/dropdown-menu";
import { Badge } from "@/components/ui/badge";
import Link from "next/link";


// Define el tipo de dato que esperamos para cada fila
// Esto debe coincidir con el DocumentListSerializer de Django
export type DocumentData = {
    id: string; // UUID del Document "contenedor"
    document_code: string;
    latest_version: {
        title: string;
        version_number: number;
        uploaded_at: string; // Formato ISO 8601 (ej. "2024-03-22T10:00:00Z")
    } | null;
    process_name: string;
}

export const columns: ColumnDef<DocumentData>[] = [
    {
        accessorKey: "document_code",
        header: ({ column }) => {
            return (
                <Button
                    variant="ghost"
                    onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
                >
                    Código
                    <ArrowUpDown className="ml-2 h-4 w-4" />
                </Button>
            );
        },
        cell: ({ row }) => (
            <div className="font-medium text-primary">
                {/* En el futuro, este puede ser un <Link> a la página de detalle */}
                {row.getValue("document_code")}
            </div>
        )
    },
    {
        // Esta es una columna personalizada, no mapea directamente a un campo
        id: "title",
        header: "Título del Documento",
        cell: ({ row }) => {
            const document = row.original;
            return document.latest_version?.title || <span className="text-muted-foreground">Sin título</span>;
        }
    },
    {
        accessorKey: "process_name",
        header: "Proceso",
    },
    {
        // Otra columna personalizada para la versión
        id: "version",
        header: "Versión",
        cell: ({ row }) => {
            const document = row.original;
            if (!document.latest_version) return null;

            return <Badge variant="secondary">v{document.latest_version.version_number}</Badge>
        }
    },
    {
        id: "last_updated",
        header: ({ column }) => {
            return (
                <Button
                    variant="ghost"
                    onClick={() => column.toggleSorting(column.getIsSorted() === "asc")}
                >
                    Última Actualización
                    <ArrowUpDown className="ml-2 h-4 w-4" />
                </Button>
            );
        },
        // Definimos una función de ordenamiento personalizada
        sortingFn: (rowA, rowB, columnId) => {
            const dateA = new Date(rowA.original.latest_version?.uploaded_at || 0);
            const dateB = new Date(rowB.original.latest_version?.uploaded_at || 0);
            return dateA.getTime() - dateB.getTime();
        },
        cell: ({ row }) => {
            const uploadedAt = row.original.latest_version?.uploaded_at;
            if (!uploadedAt) return <span className="text-muted-foreground">-</span>;

            // Formateamos la fecha a un formato legible
            const date = new Date(uploadedAt);
            return <span>{date.toLocaleDateString("es-ES", { year: 'numeric', month: 'long', day: 'numeric' })}</span>;
        },
    },
    {
        // La columna de acciones es puramente un componente de UI
        id: "actions",
        cell: ({ row }) => {
            const documentId = row.original.id;

            return (
                <div className="text-right">
                    <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                            <Button variant="ghost" className="h-8 w-8 p-0">
                                <span className="sr-only">Abrir menú</span>
                                <MoreHorizontal className="h-4 w-4" />
                            </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                            <DropdownMenuLabel>Acciones</DropdownMenuLabel>
                            <DropdownMenuItem
                                onClick={() => navigator.clipboard.writeText(row.original.document_code)}
                            >
                                Copiar Código
                            </DropdownMenuItem>
                            <DropdownMenuSeparator />
                            {/* Futuras Acciones */}
                            {/* <DropdownMenuItem>Ver Detalles</DropdownMenuItem> */}
                            {/* <DropdownMenuItem>Subir Nueva Versión</DropdownMenuItem> */}
                            <DropdownMenuItem>Descargar Última Versión</DropdownMenuItem>
                            <DropdownMenuItem className="text-red-500">Eliminar</DropdownMenuItem>
                        </DropdownMenuContent>
                    </DropdownMenu>
                </div>
            )
        },
    },
];
