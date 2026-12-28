variable "folder" {
  description = "Folder that the things are written to. It stands in for a real service."
  type        = string
}

variable "things" {
  description = "Things to make, keyed by a short name."
  type = map(object({
    label  = string
    weight = optional(number, 1)
  }))
}

variable "owner" {
  description = "Who the things belong to. The tests give this to every stack, as an account ID would be."
  type        = string
  default     = "nobody"
}

variable "secret" {
  description = "A secret that must never reach Ansible's output."
  type        = string
  sensitive   = true
}

variable "fail_late" {
  description = "Fail after the things are made, to test what a half-finished run reports."
  type        = bool
  default     = false
}
