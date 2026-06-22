output "bucket_name" {
  value = aws_s3_bucket.documents.bucket
}

output "bucket_arn" {
  value = aws_s3_bucket.documents.arn
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.conversations.name
}

output "dynamodb_table_arn" {
  value = aws_dynamodb_table.conversations.arn
}