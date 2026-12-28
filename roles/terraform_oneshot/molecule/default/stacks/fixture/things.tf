# Each thing is a file, so the tests can see that Terraform really ran.
resource "terraform_data" "thing" {
  for_each = var.things

  input = {
    label  = each.value.label
    weight = each.value.weight
    owner  = var.owner
    note   = trimspace(file("${path.module}/notes/note.txt"))
  }

  provisioner "local-exec" {
    command = "printf '%s by %s' \"$LABEL\" \"$OWNER\" > \"$TARGET\""
    environment = {
      LABEL  = each.value.label
      OWNER  = var.owner
      TARGET = "${var.folder}/${each.key}.txt"
    }
  }
}

resource "terraform_data" "holder" {
  input = var.secret
}

# Made after the things. When asked, its last step fails, which leaves the things made and this one half-made.
resource "terraform_data" "late" {
  depends_on = [terraform_data.thing]

  input = "late"

  provisioner "local-exec" {
    command = var.fail_late ? "echo 'Asked to fail after the things were made.' >&2; exit 1" : "true"
  }
}
