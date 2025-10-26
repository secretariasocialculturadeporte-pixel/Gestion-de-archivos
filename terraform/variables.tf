# terraform/variables.tf

variable "project_name" {
  description = "El nombre del proyecto, usado como prefijo para los recursos."
  type        = string
  default     = "docflow"
}

variable "environment" {
  description = "El entorno de despliegue (e.g., 'staging', 'prod')."
  type        = string
  default     = "staging"
}

variable "aws_region" {
  description = "La región de AWS donde se desplegarán los recursos."
  type        = string
  default     = "us-east-1"
}

# --- VPC & Networking ---

variable "vpc_cidr" {
  description = "El bloque CIDR para la VPC."
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnets_cidr" {
  description = "Lista de bloques CIDR para las subredes públicas."
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "private_subnets_cidr" {
  description = "Lista de bloques CIDR para las subredes privadas."
  type        = list(string)
  default     = ["10.0.3.0/24", "10.0.4.0/24"]
}

# --- Base de Datos (RDS) ---

variable "db_instance_class" {
  description = "El tipo de instancia para la base de datos RDS."
  type        = string
  default     = "db.t3.micro"
}

variable "db_username" {
  description = "El nombre de usuario para la base de datos."
  type        = string
  sensitive   = true # Evita que se muestre en los logs
}

variable "db_password" {
  description = "La contraseña para la base de datos."
  type        = string
  sensitive   = true
}

# --- Cache (ElastiCache - Redis) ---

variable "cache_node_type" {
  description = "El tipo de nodo para el cluster de ElastiCache Redis."
  type        = string
  default     = "cache.t2.micro"
}

# --- ECS & Application ---

variable "backend_cpu" {
  description = "Unidades de CPU para el contenedor del backend."
  type        = number
  default     = 256
}

variable "backend_memory" {
  description = "Memoria (en MiB) para el contenedor del backend."
  type        = number
  default     = 512
}

variable "frontend_cpu" {
  description = "Unidades de CPU para el contenedor del frontend."
  type        = number
  default     = 256
}

variable "frontend_memory" {
  description = "Memoria (en MiB) para el contenedor del frontend."
  type        = number
  default     = 512
}
