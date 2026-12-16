variable "aws_region" {
  description = "Primary AWS region"
  type        = string
  default     = "us-east-1"
}

variable "instance_name" {
  description = "Value of the EC2 instance's Name tag"
  type        = string
  default     = "packagewarden"
}

variable "instance_type" {
  description = "The EC2 instance's type"
  type        = string
  default     = "t2.micro"
}

variable "app_port" {
  description = "The HTTP binding port"
  type        = number
  default     = 8000
}

variable "repo_url" {
  description = "Public GitHub repo to clone onto the instance"
  type        = string
  default     = "https://github.com/g81433691/cloud-application-development-CA.git"
}

variable "git_branch" {
  description = "Branch to deploy"
  type        = string
  default     = "main"
}
