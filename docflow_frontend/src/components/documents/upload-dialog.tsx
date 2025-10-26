// src/components/documents/upload-dialog.tsx
"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useDropzone } from "react-dropzone";
import apiClient from "@/lib/axios";

// --- Importaciones de Componentes de UI y helpers ---
import {
    Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter, DialogDescription, DialogClose
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useToast } from "@/components/ui/use-toast";
import { Spinner } from "@/components/ui/spinner";
import { UploadCloud, X } from "lucide-react";


// 1. Esquema de validación del formulario con Zod
const formSchema = z.object({
  title: z.string().min(3, "El título debe tener al menos 3 caracteres."),
  validity_year: z.coerce.number().min(2020, "El año debe ser 2020 o posterior."),
  process: z.string().uuid("Debes seleccionar un proceso."),
  document_type: z.string().uuid("Debes seleccionar un tipo de documento."),
  file: z.instanceof(File, { message: "Debes adjuntar un archivo." }),
});

// Tipos de datos para los catálogos que obtenemos de la API
type CatalogItem = { id: string; name: string };

interface UploadDialogProps {
  isOpen: boolean;
  onClose: () => void;
  // Pasamos el <Button> de la página como children para que sea el disparador.
  children: React.ReactNode;
}


export function UploadDialog({ isOpen, onClose, children }: UploadDialogProps) {
    const { toast } = useToast();
    const queryClient = useQueryClient();

    const [selectedProcessType, setSelectedProcessType] = useState<string | null>(null);

    const form = useForm<z.infer<typeof formSchema>>({
        resolver: zodResolver(formSchema),
    });

    // 2. Data fetching para los catálogos usando useQuery
    const { data: processTypes } = useQuery<CatalogItem[]>({
        queryKey: ['processTypes'],
        queryFn: async () => (await apiClient.get('/process-types/')).data,
    });

    const { data: processes } = useQuery<CatalogItem[]>({
        queryKey: ['processes', selectedProcessType],
        queryFn: async () => {
            if (!selectedProcessType) return [];
            const params = new URLSearchParams({ process_type_id: selectedProcessType });
            return (await apiClient.get(`/processes/?${params}`)).data;
        },
        enabled: !!selectedProcessType, // Solo ejecuta esta query si se ha seleccionado un tipo de proceso
    });

    const { data: documentTypes } = useQuery<CatalogItem[]>({
        queryKey: ['documentTypes'],
        queryFn: async () => (await apiClient.get('/document-types/')).data,
    });


    // 3. Mutación para manejar la subida del documento
    const { mutate, isPending } = useMutation({
      mutationFn: async (values: z.infer<typeof formSchema>) => {
        const formData = new FormData();
        formData.append("title", values.title);
        formData.append("validity_year", values.validity_year.toString());
        formData.append("process_id", values.process);
        formData.append("document_type_id", values.document_type);
        formData.append("file", values.file);

        return apiClient.post('/documents/', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
      },
      onSuccess: () => {
        toast({ title: "Éxito", description: "El documento se está procesando en segundo plano." });
        queryClient.invalidateQueries({ queryKey: ['documents'] }); // Invalida y re-fetch los datos de la tabla
        handleClose();
      },
      onError: (error) => {
        toast({ title: "Error", description: error.message || "No se pudo subir el documento.", variant: 'destructive' });
      },
    });

    function onSubmit(values: z.infer<typeof formSchema>) {
        mutate(values);
    }

    function handleClose() {
        form.reset();
        onClose();
    }

    const { getRootProps, getInputProps, acceptedFiles, isDragActive } = useDropzone({
      onDrop: (files) => form.setValue("file", files[0], { shouldValidate: true }),
      multiple: false,
    });

    const file = acceptedFiles[0];

    return (
        <Dialog open={isOpen} onOpenChange={handleClose}>
            {children}
            <DialogContent className="sm:max-w-[525px]">
                <DialogHeader>
                    <DialogTitle>Subir Nuevo Documento</DialogTitle>
                    <DialogDescription>
                        Complete los detalles y adjunte el archivo. El código del documento se generará automáticamente.
                    </DialogDescription>
                </DialogHeader>

                <Form {...form}>
                    <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
                        {/* Título y Año */}
                        <div className="grid grid-cols-2 gap-4">
                          <FormField name="title" control={form.control} render={({ field }) => (
                            <FormItem>
                              <FormLabel>Título</FormLabel>
                              <FormControl>
                                <Input placeholder="Título del documento" {...field} />
                              </FormControl>
                              <FormMessage />
                            </FormItem>
                          )} />
                          <FormField name="validity_year" control={form.control} render={({ field }) => (
                            <FormItem>
                              <FormLabel>Año de Validez</FormLabel>
                              <FormControl>
                                <Input type="number" placeholder="2024" {...field} />
                              </FormControl>
                              <FormMessage />
                            </FormItem>
                          )} />
                        </div>

                        {/* Dropdowns Anidados para Categorización */}
                        <Select onValueChange={(value) => setSelectedProcessType(value)}>
                          <SelectTrigger>
                            <SelectValue placeholder="Seleccione un Tipo de Proceso" />
                          </SelectTrigger>
                          <SelectContent>
                            {processTypes?.map(pt => <SelectItem key={pt.id} value={pt.id}>{pt.name}</SelectItem>)}
                          </SelectContent>
                        </Select>

                        <FormField name="process" control={form.control} render={({ field }) => (
                            <FormItem>
                                <FormLabel>Proceso</FormLabel>
                                <Select onValueChange={field.onChange} value={field.value} disabled={!selectedProcessType}>
                                  <SelectTrigger>
                                    <SelectValue placeholder="Seleccione un Proceso" />
                                  </SelectTrigger>
                                  <SelectContent>
                                    {processes?.map(p => <SelectItem key={p.id} value={p.id}>{p.name}</SelectItem>)}
                                  </SelectContent>
                                </Select>
                                <FormMessage />
                            </FormItem>
                        )} />

                        {/* Dropdown para Tipo de Documento */}
                        <FormField name="document_type" control={form.control} render={({ field }) => (
                            <FormItem>
                                <FormLabel>Tipo de Documento</FormLabel>
                                <Select onValueChange={field.onChange} value={field.value}>
                                  <SelectTrigger>
                                    <SelectValue placeholder="Seleccione un Tipo de Documento" />
                                  </SelectTrigger>
                                  <SelectContent>
                                    {documentTypes?.map(dt => <SelectItem key={dt.id} value={dt.id}>{dt.name}</SelectItem>)}
                                  </SelectContent>
                                </Select>
                                <FormMessage />
                            </FormItem>
                        )} />

                        {/* Zona de Dropzone para el archivo */}
                        <FormField
                            name="file"
                            control={form.control}
                            render={() => (
                                <FormItem>
                                    <FormLabel>Archivo</FormLabel>
                                    <div {...getRootProps()} className={`p-8 border-2 border-dashed rounded-md text-center cursor-pointer ${isDragActive ? 'border-primary' : ''}`}>
                                        <input {...getInputProps()} />
                                        <UploadCloud className="mx-auto h-8 w-8 text-muted-foreground"/>
                                        {isDragActive ? (
                                            <p>Suelta el archivo aquí...</p>
                                        ) : (
                                            <p>Arrastra y suelta un archivo aquí, o haz clic para seleccionar</p>
                                        )}
                                    </div>
                                    {file && (
                                      <div className="flex items-center justify-between mt-2 p-2 bg-muted rounded-md text-sm">
                                          <span>{file.name}</span>
                                          <Button variant="ghost" size="icon" onClick={() => form.resetField("file")}><X className="h-4 w-4"/></Button>
                                      </div>
                                    )}
                                    <FormMessage />
                                </FormItem>
                            )}
                        />

                        {/* Botones del Footer */}
                        <DialogFooter>
                            <DialogClose asChild><Button type="button" variant="outline">Cancelar</Button></DialogClose>
                            <Button type="submit" disabled={isPending}>
                                {isPending && <Spinner className="mr-2 h-4 w-4"/>}
                                Subir y Procesar
                            </Button>
                        </DialogFooter>
                    </form>
                </Form>
            </DialogContent>
        </Dialog>
    );
}
