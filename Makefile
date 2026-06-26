.PHONY: help dev-up dev-down dev-logs test migrate-create migrate-up k8s-setup k8s-clean

help:
	@echo "FinFlow Developer Makefile"
	@echo "--------------------------"
	@echo "dev-up          - Start local development services (docker-compose)"
	@echo "dev-down        - Stop local development services and clean volumes"
	@echo "dev-logs        - Stream logs for all services"
	@echo "test            - Run pytest suite inside auth container"
	@echo "migrate-create  - Generate a new Alembic migration. Usage: make migrate-create msg=\"description\""
	@echo "migrate-up      - Run Alembic migrations to head"
	@echo "k8s-setup       - Spin up Kind cluster, load docker images, deploy Traefik and FinFlow manifests"
	@echo "k8s-clean       - Tear down Kind cluster"

dev-up:
	docker compose up -d --build

dev-down:
	docker compose down -v

dev-logs:
	docker compose logs -f

test:
	docker compose run --rm auth pytest app

migrate-create:
	docker compose run --rm auth alembic revision --autogenerate -m "$(msg)"

migrate-up:
	docker compose run --rm auth alembic upgrade head

k8s-setup:
	@echo "Creating Kind Kubernetes cluster..."
	kind create cluster --name finflow-cluster --config=k8s/envs/dev/kind-config.yaml || echo "Cluster may already exist"
	@echo "Building Auth Service docker image..."
	docker build -t finflow-auth:latest ./services/auth
	@echo "Loading image into Kind..."
	kind load docker-image finflow-auth:latest --name finflow-cluster
	@echo "Installing Traefik Helm Chart..."
	kubectl create namespace finflow-observability || true
	kubectl create namespace finflow-dev || true
	helm repo add traefik https://traefik.github.io/charts || true
	helm repo update
	helm install traefik traefik/traefik -n finflow-dev --set="ports.web.nodePort=30080" --set="service.type=NodePort" || echo "Traefik helm chart already installed"
	@echo "Deploying applications via Kustomize..."
	kubectl apply -k k8s/envs/dev/

k8s-clean:
	kind delete cluster --name finflow-cluster
