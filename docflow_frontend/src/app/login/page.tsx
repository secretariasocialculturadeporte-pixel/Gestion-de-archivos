// src/app/login/page.tsx
"use client";

import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import { useRouter } from 'next/navigation';
import { useState } from 'react';

// --- Importaciones de API y Contexto ---
import { useAuth } from '@/context/AuthContext';
import apiClient from '@/lib/axios';
import axios from 'axios'; // Se usa axios directamente para el token, ya que el interceptor aún no tiene un token válido.

// --- Importaciones de Componentes de UI ---
import { Button } from "@/components/ui/button";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { useToast } from "@/components/ui/use-toast";
import { Spinner } from '@/components/ui/spinner';

// 1. Definimos el esquema de validación con Zod.
const formSchema = z.object({
  username: z.string().min(1, { message: "El nombre de usuario es requerido." }),
  password: z.string().min(1, { message: "La contraseña es requerida." }),
});

type LoginFormValues = z.infer<typeof formSchema>;


/**
* Página de Login.
*
* Responsabilidades:
* 1. Mostrar un formulario de inicio de sesión.
* 2. Validar los datos de entrada en el cliente.
* 3. Enviar las credenciales a la API para obtener tokens JWT.
* 4. Al tener éxito, obtener la información del usuario.
* 5. Guardar el estado de autenticación en el contexto global.
* 6. Redirigir al dashboard.
* 7. Mostrar feedback claro de carga y error.
*/
export default function LoginPage() {
    const router = useRouter();
    const { login } = useAuth();
    const { toast } = useToast();
    const [isLoading, setIsLoading] = useState(false);

    // 2. Inicializamos el formulario con react-hook-form y el resolver de Zod.
    const form = useForm<LoginFormValues>({
        resolver: zodResolver(formSchema),
        defaultValues: {
            username: "",
            password: "",
        },
    });

    // 3. Función que se ejecuta al enviar el formulario.
    const onSubmit = async (values: LoginFormValues) => {
        setIsLoading(true);
        try {
            // Paso 1: Obtener los tokens.
            const tokenResponse = await axios.post(
                `${process.env.NEXT_PUBLIC_API_URL}/api/token/`,
                values
            );
            const tokens = tokenResponse.data;

            // Si el login fue exitoso, `tokens` contendrá access y refresh.

            // Paso 2: Obtener la información del usuario usando el nuevo token de acceso.
            // A partir de aquí, usamos nuestro `apiClient` con interceptores.
            const userResponse = await apiClient.get('/auth/me/', {
                headers: {
                    Authorization: `Bearer ${tokens.access}`
                }
            });

            // Paso 3: Llamar a la función de login del contexto para guardar todo globalmente.
            login(tokens, userResponse.data);

            // Notificación de éxito
            toast({
                title: "Inicio de sesión exitoso",
                description: `¡Bienvenido, ${userResponse.data.username}!`,
            });

            // Paso 4: Redirigir al dashboard.
            router.replace('/dashboard/documents');

        } catch (error) {
            // Manejo de errores
            let errorMessage = "Ocurrió un error inesperado.";
            if (axios.isAxiosError(error)) {
                if (error.response?.status === 401) {
                    errorMessage = "Credenciales inválidas. Por favor, verifique su usuario y contraseña.";
                } else {
                    errorMessage = error.response?.data?.detail || "No se pudo conectar al servidor.";
                }
            }
            toast({
                title: "Error en el inicio de sesión",
                description: errorMessage,
                variant: "destructive",
            });
        } finally {
            setIsLoading(false);
        }
    };

    // Renderizado del componente
    return (
      <div className="flex min-h-screen items-center justify-center bg-background px-4">
        <div className="w-full max-w-md space-y-8">
            <div className="text-center">
                <h1 className="text-3xl font-bold">DocFlow</h1>
                <p className="text-muted-foreground">Inicie sesión para acceder a su panel.</p>
            </div>
            <Form {...form}>
                <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-6">
                    <FormField
                        control={form.control}
                        name="username"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Nombre de Usuario</FormLabel>
                                <FormControl>
                                    <Input placeholder="su-usuario" {...field} />
                                </FormControl>
                                <FormMessage />
                            </FormItem>
                        )}
                    />
                    <FormField
                        control={form.control}
                        name="password"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Contraseña</FormLabel>
                                <FormControl>
                                    <Input type="password" placeholder="••••••••" {...field} />
                                </FormControl>
                                <FormMessage />
                            </FormItem>
                        )}
                    />
                    <Button type="submit" className="w-full" disabled={isLoading}>
                        {isLoading && <Spinner className="mr-2 h-4 w-4" />}
                        {isLoading ? 'Iniciando sesión...' : 'Iniciar Sesión'}
                    </Button>
                </form>
            </Form>
        </div>
      </div>
    );
}
