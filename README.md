# Wisecow on Kubernetes

**Surendhar S · AccuKnox DevOps Trainee practical assessment**

Wisecow serves a random quotation in a cow-shaped speech bubble. This project packages the [original Bash application](https://github.com/nyrahul/wisecow) in an Ubuntu 24.04 image and runs two replicas on Minikube. NGINX terminates HTTPS. Two Python scripts monitor the Linux host and the application endpoint.

[Build history](https://github.com/surendharsundar793-prog/accuknox-devops-assessment/actions) · [Docker Hub tags](https://hub.docker.com/r/surendharr/wisecow/tags) · [License](LICENSE)

## Request path

```mermaid
flowchart TD
    A["HTTPS client on localhost 8443"] -->|kubectl port-forward| B["NGINX pod on port 443"]
    T["wisecow-tls Secret"] -->|certificate and key| B
    B -->|HTTP| C["wisecow-service on port 80"]
    C --> D["Wisecow pod 1 on port 4499"]
    C --> E["Wisecow pod 2 on port 4499"]
```

Both Services use ClusterIP. Port forwarding through the wisecow-https Service selects an NGINX pod. The client verifies a self-signed localhost certificate. Traffic from NGINX to Wisecow uses HTTP inside the cluster.

## Run on Ubuntu or WSL 2

Start Docker and enable Ubuntu integration if using Docker Desktop. Install Git, Minikube, kubectl, OpenSSL, curl and Python 3. Run commands from the repository root.

```bash
git clone https://github.com/surendharsundar793-prog/accuknox-devops-assessment.git
cd accuknox-devops-assessment
sudo apt update
sudo apt install -y python3-psutil python3-requests
minikube start -p wisecow --driver=docker --cpus=2 --memory=3072
kubectl config use-context wisecow
kubectl get nodes
```

### Optional Docker smoke test

```bash
docker build -t wisecow:local .
docker run --rm -p 127.0.0.1:4499:4499 wisecow:local
```

Visit http://127.0.0.1:4499 and stop the container with Ctrl+C. The Kubernetes manifest starts with the published image `surendharr/wisecow:v1`.

### Create the local TLS Secret

Run once on a fresh checkout. Keep the private key outside version control. Anyone reproducing this demo should generate their own certificate.

```bash
mkdir -p tls
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout tls/tls.key -out tls/tls.crt -subj '/CN=localhost' \
  -addext 'subjectAltName=DNS:localhost,IP:127.0.0.1'
kubectl create secret tls wisecow-tls --cert=tls/tls.crt --key=tls/tls.key
```

### Deploy and test

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/nginx.yaml
kubectl rollout status deployment/wisecow-deployment --timeout=180s
kubectl rollout status deployment/wisecow-nginx --timeout=180s
kubectl get pods,svc
kubectl port-forward svc/wisecow-https 8443:443
```

Keep the port forward running. In another terminal at the repository root, verify the certificate and check for HTTP 200 and a cow in the response.

```bash
curl --max-time 10 --cacert tls/tls.crt -i https://localhost:8443/
python3 scripts/app_health.py
```

## Build and deployment

1. On a push to main or a manual run, [GitHub Actions](.github/workflows/ci-cd.yml) builds the Docker image and publishes both `latest` and a full commit SHA tag to Docker Hub.
2. The [local deployment script](scripts/deploy.sh) checks the most recent main push run every 30 seconds. When it succeeds and the image tag differs, the script updates the deployment and waits up to 180 seconds for the rollout.
3. Minikube pulls the tagged image. The script updates the application image only. Apply manifest changes separately.

The workflow needs repository secrets `DOCKERHUB_USERNAME` and `DOCKERHUB_TOKEN` with push access. For a fork, change the Docker Hub image references in the workflow, deployment manifest and script, and update the script's repository name.

Install GitHub CLI and authenticate in WSL. Start the watcher in a dedicated terminal after the initial deployment.

```bash
gh auth status
./scripts/deploy.sh
```

Keep WSL, Docker, Minikube and the watcher running. GitHub Actions handles the build and push. Deployment runs locally and skips manual workflow runs. If the watcher stops, restart it to pick up the latest successful main push, provided it is still the most recent push run.

### Verify a release

After the build succeeds, allow one polling interval. From an up-to-date checkout of main, compare the commit with the image tags on both pods.

```bash
git rev-parse HEAD
kubectl --context wisecow rollout status deployment/wisecow-deployment --timeout=180s
kubectl --context wisecow get pods -l app=wisecow \
  -o custom-columns='POD:.metadata.name,READY:.status.containerStatuses[0].ready,IMAGE:.spec.containers[0].image'
```

Both pods should be ready and use the full commit SHA. If the image is stale, check the latest push run and watcher output. For a failed rollout, inspect `kubectl describe pods -l app=wisecow` and the pod events.

## Monitoring and test evidence

| Check | How to reproduce | Observed result |
|---|---|---|
| Linux system health | Run `python3 scripts/system_health.py` | Healthy at 1.4% CPU, 20% memory and 0.6% disk usage |
| Memory alert | Temporarily lower MEMORY_THRESHOLD to 1, run the script, then restore 80 | High memory usage alert at 19.9% |
| HTTPS availability | Run `python3 scripts/app_health.py` with port forwarding active | UP, HTTP 200 in approximately 209 ms |
| Connection failure | Stop the port forward and repeat the check | DOWN, connection failed |

The [system monitor](scripts/system_health.py) alerts above 80% CPU, 80% memory, 85% root disk usage or 100 running processes. It returns 0 when healthy and 1 on an alert. Use `watch -n 5 python3 scripts/system_health.py` for repeated checks.

The [application checker](scripts/app_health.py) checks the local HTTPS endpoint with a five-second request timeout. It accepts final 2xx responses and reports HTTP errors, connection failures, timeouts and certificate failures. Stopping the port forward tests loss of endpoint access while the pods can remain healthy. Restart the port forward after testing.

## Stop the demo

Stop the watcher and port forward with Ctrl+C in their respective terminals. Run `minikube stop -p wisecow` to stop the local cluster while retaining its state.

## Screenshots

| Component | Evidence |
|---|---|
| Local application | [Wisecow in the browser](screenshots/application%20op.png) · [Docker containers](screenshots/container%20op.png) |
| Kubernetes | [NGINX rollout](screenshots/k8s.png) · [Running replicas](screenshots/pods.png) |
| Continuous integration | [GitHub Actions runs](screenshots/pipeline%20op.png) |
| System health | [Normal sample](screenshots/systemhealth.png) · [Memory alert](screenshots/highalert.png) |
| HTTPS health check | [HTTP 200](screenshots/application%20up.png) · [Connection failure](screenshots/application%20down.png) |
