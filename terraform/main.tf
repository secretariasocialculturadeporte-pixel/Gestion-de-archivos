# terraform/main.tf

# Configuración del proveedor de AWS y el estado remoto de Terraform
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Configura el estado remoto. Esto es CRÍTICO para el trabajo en equipo.
  # El 'terraform.tfstate' se guardará en un bucket S3, no localmente.
  # (Se necesita crear el bucket S3 y la tabla DynamoDB para el lock de estado previamente).
  # backend "s3" {
  #   bucket         = "my-terraform-state-bucket-docflow"
  #   key            = "global/s3/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "terraform_locks"
  # }
}

provider "aws" {
  region = var.aws_region
}

locals {
  tags = {
    Project     = var.project_name
    Environment = var.environment
  }
}

# ===============================================================
# 1. Redes (VPC, Subnets, Internet Gateway, NAT Gateway)
# ===============================================================

module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  version = "5.5.1"

  name = "${var.project_name}-vpc-${var.environment}"
  cidr = var.vpc_cidr

  azs             = slice(data.aws_availability_zones.available.names, 0, 2)
  private_subnets = var.private_subnets_cidr
  public_subnets  = var.public_subnets_cidr

  enable_nat_gateway = true
  single_nat_gateway = true # Para ahorrar costos en staging/dev

  tags = local.tags
}

# Data source para obtener las zonas de disponibilidad de la región
data "aws_availability_zones" "available" {}


# ===============================================================
# 2. Seguridad (Grupos de Seguridad)
# ===============================================================

module "security_groups" {
  source = "terraform-aws-modules/security-group/aws"
  version = "5.1.0"

  project_name = var.project_name
  vpc_id = module.vpc.vpc_id

  # Grupo de seguridad para el balanceador de carga (ALB), abierto al mundo en 80/443
  ingress_with_self = [
    { rule = "all-all" },
  ]
  # ... (Configuración de SGs para base de datos, cache y aplicación)
  # Por ejemplo, el SG de la BD solo permite tráfico desde el SG de la aplicación

  tags = local.tags
}

# ===============================================================
# 3. Base de Datos (RDS - PostgreSQL)
# ===============================================================

resource "aws_db_instance" "docflow_db" {
  identifier           = "${var.project_name}-db-${var.environment}"
  engine               = "postgres"
  engine_version       = "15.4"
  instance_class       = var.db_instance_class
  allocated_storage    = 20
  storage_type         = "gp2"

  db_name              = "${var.project_name}_${var.environment}"
  username             = var.db_username
  password             = var.db_password

  # Coloca la BD en las subredes privadas
  db_subnet_group_name = aws_db_subnet_group.default.name
  vpc_security_group_ids = [module.security_groups.security_group_ids["db"]]

  skip_final_snapshot = true # En producción, debería ser false
  tags                 = local.tags
}

resource "aws_db_subnet_group" "default" {
  name       = "${var.project_name}-db-subnet-group-${var.environment}"
  subnet_ids = module.vpc.private_subnets
  tags       = local.tags
}

# ===============================================================
# 4. Cache (ElastiCache - Redis)
# ===============================================================

resource "aws_elasticache_cluster" "redis" {
    # ... (Similar a RDS, se configura para estar en subredes privadas)
}

# ===============================================================
# 5. Almacenamiento (S3)
# ===============================================================

resource "aws_s3_bucket" "document_storage" {
  bucket = "${var.project_name}-documents-${var.environment}-${data.aws_caller_identity.current.account_id}"

  # Previene la eliminación accidental
  lifecycle {
    prevent_destroy = true
  }

  # Bloquea todo el acceso público
# ... (configuraciones de aws_s3_bucket_public_access_block)

  tags = local.tags
}

data "aws_caller_identity" "current" {}


# ===============================================================
# 6. Contenedores (ECS - Fargate)
# ===============================================================
# Esto es conceptual, la implementación real es más detallada.

# a. Clúster de ECS
resource "aws_ecs_cluster" "main" {
  name = "${var.project_name}-cluster-${var.environment}"
  tags = local.tags
}

# b. Repositorios ECR (donde viven las imágenes Docker)
resource "aws_ecr_repository" "backend" {
  name = "${var.project_name}-backend"
  tags = local.tags
}
resource "aws_ecr_repository" "frontend" {
  name = "${var.project_name}-frontend"
  tags = local.tags
}

# c. Balanceador de Carga (ALB)
# ... (definición del ALB, Target Groups y Listeners)

# d. Definiciones de Tareas de ECS (Task Definitions)
# Aquí se definiría cómo corren los contenedores, qué imagen usan, CPU, memoria,
# y las variables de entorno (incluyendo las credenciales de la BD obtenidas de forma segura).
# ...

# e. Servicios de ECS (ECS Services)
# Conectan las definiciones de tareas con el balanceador de carga y
# aseguran que un número deseado de contenedores esté siempre corriendo.
# ...
