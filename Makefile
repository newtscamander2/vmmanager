# Makefile for managing local Django app with Kubernetes and Tilt

# Set default target to help
.DEFAULT_GOAL := help

# Define image name and tag
IMAGE_NAME := your-django-image
IMAGE_TAG := latest

## Show all available make commands and their descriptions
help:
	@echo "Usage: make <target>"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

.PHONY: update-hosts

update-hosts:
	@IP=$$(minikube ip); \
	sudo cp /etc/hosts /etc/hosts.bak; \
	sudo sed -i '/vmmanager\.local/d' /etc/hosts; \
	echo "$$IP vmmanager.local" | sudo tee -a /etc/hosts; \
	echo "Updated /etc/hosts with vmmanager.local -> $$IP"


## Start Minikube with resources and print docker-env command
start-minikube: ## Start Minikube with VirtualBox driver and configured resources
	minikube delete
	minikube start --driver=virtualbox --cpus=4 --memory=8192 --disk-size=30g
	@echo "Now run: eval $$(minikube -p minikube docker-env)"

## Build the local Docker image for Django
build-image: ## Build the Docker image locally inside Minikube's Docker daemon
	@eval $$(minikube -p minikube docker-env) && docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .


## Apply Kubernetes deployments and services
apply-k8s: ## Apply Kubernetes YAML configs for PostgreSQL and Django
	kubectl apply -f kubernetes/postgres/deployment.yaml
	kubectl apply -f kubernetes/postgres/service.yaml
	kubectl apply -f kubernetes/django/deployment.yaml
	kubectl apply -f kubernetes/django/service.yaml
	kubectl apply -f kubernetes/prometheus/configmap.yaml
	kubectl apply -f kubernetes/prometheus/deployment.yaml
	kubectl apply -f kubernetes/prometheus/service.yaml
	kubectl apply -f kubernetes/grafana/deployment.yaml
	kubectl apply -f kubernetes/grafana/service.yaml


## Start the Tilt live development environment
start-tilt: ## Start the Tilt UI and live reload
	tilt up

## Start everything: Minikube, build image, deploy to k8s, and run Tilt
up: start-minikube build-image apply-k8s update-hosts start-tilt ## Spin up full local dev environment

## Shut down everything and clean up
down: ## Delete Minikube and remove local Docker image
	minikube delete
	@echo "Resetting Docker environment to default..."
	unset DOCKER_TLS_VERIFY
	unset DOCKER_HOST
	unset DOCKER_CERT_PATH
	unset MINIKUBE_ACTIVE_DOCKERD
	docker rmi $(IMAGE_NAME):$(IMAGE_TAG) || true

get-django-ip: ## Get the Django IP and port
	minikube service django-service --url

## Just remove the Docker image
clean: ## Remove local Docker image only
	docker rmi $(IMAGE_NAME):$(IMAGE_TAG) || true
