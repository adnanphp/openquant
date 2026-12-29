terraform {
  required_providers {
    kind = {
      source  = "tehcyx/kind"
      version = "~> 0.7"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.35"
    }
  }
}

provider "kind" {}

resource "kind_cluster" "openquant" {
  name           = "openquant"
  wait_for_ready = true
  node_image     = "kindest/node:v1.32.0"

  kind_config {
    kind        = "Cluster"
    api_version = "kind.x-k8s.io/v1alpha4"
    node {
      role = "control-plane"
    }
    node {
      role = "worker"
    }
  }
}

provider "kubernetes" {
  host                   = kind_cluster.openquant.endpoint
  client_certificate     = kind_cluster.openquant.client_certificate
  client_key             = kind_cluster.openquant.client_key
  cluster_ca_certificate = kind_cluster.openquant.cluster_ca_certificate
}

resource "kubernetes_namespace" "openquant" {
  metadata {
    name = "openquant"
  }
}

resource "kubernetes_secret" "openquant_secrets" {
  metadata {
    name      = "openquant-secrets"
    namespace = kubernetes_namespace.openquant.metadata[0].name
  }
  type = "Opaque"
  data = {
    postgres-password = var.postgres_password
    jwt-secret = var.jwt_secret
    groq-api-key      = var.groq_api_key
  }
}

variable "groq_api_key" {
  type      = string
  sensitive = true
  default   = ""
}
