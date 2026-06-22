terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

module "storage" {
  source = "./modules/storage"

  project_name = var.project_name
  environment  = var.environment
}

module "ai" {
  source = "./modules/ai"

  project_name        = var.project_name
  environment         = var.environment
  aws_region          = var.aws_region
  bucket_name         = module.storage.bucket_name
  bucket_arn          = module.storage.bucket_arn
  dynamodb_table_name = module.storage.dynamodb_table_name
  dynamodb_table_arn  = module.storage.dynamodb_table_arn
}

module "api" {
  source = "./modules/api"

  project_name              = var.project_name
  environment               = var.environment
  query_function_name       = module.ai.query_function_name
  query_function_invoke_arn = module.ai.query_function_invoke_arn
}