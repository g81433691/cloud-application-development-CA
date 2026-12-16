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

# EC2 Instance Connect IP ranges, so SSH works without opening 22 to the world
data "aws_ip_ranges" "ec2_instance_connect" {
  services = ["EC2_INSTANCE_CONNECT"]
  regions  = [var.aws_region]
}

# Latest Ubuntu 26.04 LTS AMI from Canonical
data "aws_ssm_parameter" "ubuntu_ami" {
  name = "/aws/service/canonical/ubuntu/server/26.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_security_group" "server_sg" {
  name        = "packagewarden-allow-http"
  description = "Allow inbound HTTP and SSH traffic"

  ingress {
    description = "Application traffic"
    from_port   = var.app_port
    to_port     = var.app_port
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "SSH traffic (EC2 Instance Connect only)"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = data.aws_ip_ranges.ec2_instance_connect.cidr_blocks
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "server" {
  ami                    = data.aws_ssm_parameter.ubuntu_ami.value
  instance_type          = var.instance_type
  vpc_security_group_ids = [aws_security_group.server_sg.id]

  user_data = templatefile("user_data.tpl", {
    app_port   = var.app_port
    repo_url   = var.repo_url
    git_branch = var.git_branch
  })

  tags = {
    Name = var.instance_name
  }
}

# Elastic IP created by Terraform, not by hand
resource "aws_eip" "server_eip" {
  domain = "vpc"

  tags = {
    Name = var.instance_name
  }
}

resource "aws_eip_association" "eip_assoc" {
  instance_id   = aws_instance.server.id
  allocation_id = aws_eip.server_eip.id
}

output "public_ip" {
  value       = "http://${aws_eip.server_eip.public_ip}:${var.app_port}/ui/"
  description = "The public URL of your front-end"
}

output "docs_url" {
  value       = "http://${aws_eip.server_eip.public_ip}:${var.app_port}/docs"
  description = "Swagger UI"
}
