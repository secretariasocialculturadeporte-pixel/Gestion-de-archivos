// src/hooks/use-api-mutations.ts
"use client";

import { useToast } from "@/components/ui/use-toast";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { AxiosPromise, AxiosError } from "axios";

// Definimos los tipos para las opciones que el hook aceptará
interface ApiMutationOptions<TData, TVariables> {
    // La función que ejecuta la llamada a la API. Debe devolver una promesade Axios.
    mutationFn: (variables: TVariables) => AxiosPromise<TData>;

    // Las query keys a invalidar para que los datos se recarguen en otras partes de la UI
    queryKeyToInvalidate: (string | number)[];

    // Mensajes de éxito y error personalizados
    successMessage?: string;
    errorMessage?: string;
}

/**
* Un hook genérico y reutilizable para manejar mutaciones de API con TanStack Query.
* Abstrae el manejo de 'onSuccess', 'onError' y las notificaciones toast.
*
* @returns La mutación de TanStack Query lista para ser usada, incluyendo estados como `mutate` e `isPending`.
*/
export function useApiMutation<TData = unknown, TVariables = void>({
    mutationFn,
    queryKeyToInvalidate,
    successMessage = "Operación completada con éxito.",
    errorMessage = "Ocurrió un error al procesar su solicitud."
}: ApiMutationOptions<TData, TVariables>) {

    const { toast } = useToast();
    const queryClient = useQueryClient();

    return useMutation<TData, AxiosError<{ detail?: string }>, TVariables>({
        // La función de mutación que se pasará a useMutation
        mutationFn,

        // Lo que ocurre al tener éxito
        onSuccess: () => {
            // Invalida la query especificada. TanStack Query automáticamente re-hará fetch
            // de los datos de esa query, manteniendo la UI actualizada.
            queryClient.invalidateQueries({ queryKey: queryKeyToInvalidate });

            // Muestra una notificación de éxito
            toast({
                title: "Éxito",
                description: successMessage,
            });
        },

        // Lo que ocurre en caso de error
        onError: (error) => {
            // Intenta obtener un mensaje de error detallado de la respuesta de la API de Django
            const detail = error.response?.data?.detail;

            // Muestra una notificación de error destructiva
            toast({
                title: "Error",
                description: detail || errorMessage,
                variant: "destructive",
            });
        }
    });
}

// ===============================================
// Ejemplo de uso en un componente (no es parte del archivo, solo para ilustrar)
// ===============================================

// function SomeComponent() {
//   const { mutate: deleteDocument, isPending } = useApiMutation({
//       mutationFn: (documentId: string) => apiClient.delete(`/documents/${documentId}/`),
//       queryKeyToInvalidate: ['documents'],
//       successMessage: 'El documento ha sido eliminado.',
//       errorMessage: 'No se pudo eliminar el documento.'
//   })

//   return <Button onClick={() => deleteDocument("some-uuid")} disabled={isPending}>Delete</Button>
// }
