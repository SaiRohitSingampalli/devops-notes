terraform {
  required_version = ">= 1.6.0, < 2.0.0"
}

variable "service_name" {
  type    = string
  default = "field-guide"
  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,30}$", var.service_name))
    error_message = "Use 3-31 lowercase letters, digits or hyphens, starting with a letter."
  }
}

resource "terraform_data" "service" {
  input = {
    name  = var.service_name
    owner = "learning-team"
  }
}

output "service" {
  value = terraform_data.service.output
}
