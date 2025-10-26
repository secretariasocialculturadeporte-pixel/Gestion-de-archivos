# terraform/outputs.tf

output "vpc_id" {
  description = "El ID de la VPC creada."
  value       = module.vpc.vpc_id
}

output "database_endpoint" {
  description = "El endpoint de la base de datos RDS."
  value       = aws_db_instance.docflow_db.endpoint
  sensitive   = true # Marca esta salida como sensible
}

output "s3_bucket_name" {
  description = "El nombre del bucket S3 para el almacenamiento de documentos."
  value       = aws_s3_bucket.document_storage.bucket
}

output "ecr_backend_url" {
  description = "La URL del repositorio ECR para la imagen del backend."
  value       = aws_ecr_repository.backend.repository_url
}

output "ecr_frontend_url" {
  description = "La URL del repositorio ECR para la imagen del frontend."
  value       = aws_ecr_repository.frontend.repository_url
}

# Este es el output más importante para el usuario final.
output "application_load_balancer_dns" {
  description = "El DNS público del Balanceador de Carga de la Aplicación (la URL de la app)."
  # El valor vendría de la definición del recurso aws_lb
  # value = aws_lb.main.dns_name
  value = "To be implemented"
}
