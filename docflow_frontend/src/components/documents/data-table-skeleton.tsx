// Componente de UI para el estado de carga
import { Skeleton } from "@/components/ui/skeleton";

export function DataTableSkeleton() {
    return (
        <div>
            <div className="flex items-center py-4">
                <Skeleton className="h-8 w-64" />
            </div>
            <div className="rounded-md border">
                <div className="p-4 space-y-3">
                    <Skeleton className="h-8 w-full" />
                    <Skeleton className="h-8 w-full" />
                    <Skeleton className="h-8 w-full" />
                </div>
            </div>
        </div>
    );
}
