output "labels" {
  description = "The label of each thing."
  value       = { for key, thing in terraform_data.thing : key => thing.output.label }
}

output "secret" {
  description = "The secret, to test that a sensitive output stays hidden."
  value       = terraform_data.holder.output
  sensitive   = true
}
