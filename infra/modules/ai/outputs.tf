output "ingest_function_arn" {
  value = aws_lambda_function.ingest.arn
}

output "query_function_name" {
  value = aws_lambda_function.query.function_name
}

output "query_function_invoke_arn" {
  value = aws_lambda_function.query.invoke_arn
}

output "lambda_role_arn" {
  value = aws_iam_role.lambda_role.arn
}