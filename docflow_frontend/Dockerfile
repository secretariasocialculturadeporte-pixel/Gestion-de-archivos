# docflow_frontend/Dockerfile

# --- ETAPA 1: Dependencias ---
# Esta etapa se enfoca en instalar las dependencias de node.
# Como estas cambian con menos frecuencia, esta capa se cachea eficientemente.
FROM node:20-alpine AS deps
WORKDIR /app

# Copia solo los archivos de manifiesto para instalar dependencias.
# Esto previene que se reinstalen dependencias en cada cambio de código.
COPY package.json package-lock.json ./
RUN npm ci # 'ci' es más rápido y estricto que 'install', ideal para CI/CD

# --- ETAPA 2: Builder ---
# Esta etapa construye la aplicación de producción de Next.js.
FROM node:20-alpine AS builder
WORKDIR /app
# Copia las dependencias instaladas de la etapa anterior.
COPY --from=deps /app/node_modules ./node_modules
# Copia todo el código fuente de la aplicación.
COPY . .

# Variables de entorno que pueden ser necesarias durante la construcción.
# Si tu app necesita acceder a APIs en el momento del build, las necesitarás aquí.
# ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}

# Ejecuta el comando de construcción de Next.js, que optimiza el código.
RUN npm run build

# --- ETAPA 3: Runner ---
# Esta es la etapa final, que crea la imagen de producción, ligera y optimizada.
FROM node:20-alpine AS runner
WORKDIR /app

# Creamos un usuario no-root y un grupo para correr la aplicación.
# Una práctica de seguridad esencial.
ENV NODE_ENV production
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs

# La magia de 'output: standalone': Next.js compila el build en una
# carpeta `.next/standalone` que contiene solo lo estrictamente necesario.
# Copiamos esa salida optimizada.
COPY --from=builder /app/.next/standalone ./

# Next.js a veces necesita archivos estáticos en `public`, los copiamos también.
COPY --from=builder /app/public ./public

# Copiamos la caché de imágenes optimizadas (si se usan).
COPY --from=builder /app/.next/static ./.next/static

# Asignamos la propiedad de los archivos al usuario no-root.
RUN chown -R nextjs:nodejs /app

# Cambiamos al usuario no-root.
USER nextjs

# Exponemos el puerto en el que Next.js corre por defecto.
EXPOSE 3000

# El comando final para iniciar el servidor de producción de Next.js.
# `server.js` es el servidor optimizado que Next.js crea en modo standalone.
CMD ["node", "server.js"]
