// src/app/dashboard/settings/page.tsx
"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { PlaceholderCatalogManager } from "./_components/placeholder-manager"; // Componente de ejemplo


/**
* Página principal de Configuración.
*
* Permite a los administradores de la compañía gestionar los catálogos
* que se usan para la codificación de documentos.
*/
export default function SettingsPage() {

    return (
        <div className="mx-auto grid w-full max-w-6xl gap-2">
            <h1 className="text-3xl font-semibold">Configuración de la Compañía</h1>

            <Tabs defaultValue="process-types" className="mt-4">
                <TabsList className="grid w-full grid-cols-3">
                    <TabsTrigger value="process-types">Tipos de Proceso</TabsTrigger>
                    <TabsTrigger value="processes">Procesos</TabsTrigger>
                    <TabsTrigger value="document-types">Tipos de Documento</TabsTrigger>
                </TabsList>

                {/* Pestaña para gestionar Tipos de Proceso */}
                <TabsContent value="process-types">
                    <Card>
                        <CardHeader>
                            <CardTitle>Gestionar Tipos de Proceso</CardTitle>
                            <CardDescription>
                                Define las categorías de alto nivel para tus procesos (ej. Estratégicos, Misionales, Apoyo).
                            </CardDescription>
                        </CardHeader>
                        <CardContent>
                            {/* Aquí iría el componente real para gestionar este catálogo */}
                            <PlaceholderCatalogManager catalogName="Tipo de Proceso" />
                        </CardContent>
                    </Card>
                </TabsContent>

                {/* Pestaña para gestionar Procesos */}
                <TabsContent value="processes">
                    <Card>
                        <CardHeader>
                            <CardTitle>Gestionar Procesos</CardTitle>
                            <CardDescription>
                                Define los procesos de negocio específicos de tu compañía (ej. Gestión de Calidad).
                            </CardDescription>
                        </CardHeader>
                        <CardContent>
                            <PlaceholderCatalogManager catalogName="Proceso" />
                        </CardContent>
                    </Card>
                </TabsContent>

                {/* Pestaña para gestionar Tipos de Documento */}
                <TabsContent value="document-types">
                    <Card>
                        <CardHeader>
                            <CardTitle>Gestionar Tipos de Documento</CardTitle>
                            <CardDescription>
                                Define los tipos de documentos que utilizas (ej. Manual, Formato, Procedimiento).
                            </CardDescription>
                        </CardHeader>
                        <CardContent>
                            <PlaceholderCatalogManager catalogName="Tipo de Documento" />
                        </CardContent>
                    </Card>
                </TabsContent>

            </Tabs>
        </div>
    );
}
