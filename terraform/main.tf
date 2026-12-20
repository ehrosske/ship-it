terraform {
  required_providers {
    multipass = {
      source  = "todoroff/multipass"
      version = "~> 1.0"
    }
  }
}

provider "multipass" {}

resource "multipass_instance" "shipit" {
  name   = "shipit"
  image  = "24.04"
  cpus   = 2
  memory = "2G"
  disk   = "20G"
}

output "ipv4" {
  value = multipass_instance.shipit.ipv4
}