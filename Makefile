# Project Configuration
PROJECT_NAME := vmmanager
IMAGE_NAME := your-django-image
IMAGE_TAG := latest

.PHONY: help build-image docker-env start-minikube apply-k8s reset-k8s rebuild

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

docker-env: ## Set up Docker to build directly inside Minikube's Docker daemon
	@eval $$(minikube -p minikube docker-env)

build-image: docker-env ## Build Docker image inside Minikube Docker
	docker build -t $(IMAGE_NAME):$(IMAGE_TAG) .

start-minikube: ## Start Minikube VM with custom resources
	minikube stop || true
	minikube start --driver=virtualbox --cpus=7 --memory=16000 --disk-size=30g
	minikube config set addons ingress true

reset-k8s:
	-files=$$(find kubernetes/ -name '*.yaml' -o -name '*.yml'); \
	if [ -n "$$files" ]; then \
	  for file in $$files; do \
	    kubectl delete --ignore-not-found=true -f $$file; \
	  done; \
	else \
	  echo "No Kubernetes YAML files found to delete."; \
	fi



rebuild: reset-k8s build-image apply-k8s ## Clean all and re-apply resources

apply-k8s: ## Apply all Kubernetes resources and jobs
	kubectl apply -f kubernetes/postgres/deployment.yaml
	kubectl apply -f kubernetes/postgres/service.yaml
	echo "Waiting for PostgreSQL to be ready..."
	kubectl wait --for=condition=ready pod -l app=postgres --timeout=10s

	kubectl apply -f kubernetes/django/migration.yaml
	echo "Waiting for Django migrations job to complete..."
	kubectl wait --for=condition=complete job/django-migrations --timeout=10s
	echo "Migration job logs:"
	kubectl logs job/django-migrations || true
	echo "Cleaning up migration job..."
	kubectl delete job django-migrations || true

	kubectl apply -f kubernetes/django/createsuperuser.yaml
	echo "Waiting for Django superuser job to complete..."
	kubectl wait --for=condition=complete job/django-create-superuser --timeout=20s || true
	kubectl logs job/django-create-superuser || true
	echo "Cleaning up superuser job..."
	kubectl delete job django-create-superuser || true

	kubectl apply -f kubernetes/django/deployment.yaml
	kubectl apply -f kubernetes/django/service.yaml
	kubectl apply -f kubernetes/prometheus/configmap.yaml
	kubectl apply -f kubernetes/prometheus/deployment.yaml
	kubectl apply -f kubernetes/prometheus/service.yaml
	kubectl apply -f kubernetes/prometheus/prometheus-targets-pvc.yaml
	kubectl apply -f kubernetes/grafana/deployment.yaml
	kubectl apply -f kubernetes/grafana/service.yaml

up: ## Spin up the entire project
	make start-minikube build-image apply-k8s

update-ansible-hostname: ### Update the Ansible hostname
	@sudo sed -i '/ansible-awx.vmmanager.local/d' /etc/hosts
	@echo "$$(minikube ip) ansible-awx.vmmanager.local" | sudo tee -a /etc/hosts

get-ansible-secret: ### Retrieve Ansible AWX username and password
	echo "Username: admin"
	echo "Password: "
	kubectl get secret awx-demo-admin-password -n awx -o jsonpath='{.data.password}' | base64 --decode