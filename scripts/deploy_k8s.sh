#!/usr/bin/env bash
# 최초 배포용. 클러스터 생성 → 이미지 전달 → YAML 검사 → 순서대로 적용한다.
# 이미 배포한 뒤 다시 켤 때는 scripts/start_k8s.sh 를 쓴다.
# 실행 전: Docker Desktop 실행, minikube 설치, RAM 8GiB 이상 여유
set -euo pipefail
cd "$(dirname "$0")/.."

PROFILE=ai-monitoring-k8s
k() { minikube -p "$PROFILE" kubectl -- --context="$PROFILE" "$@"; }
rollout() { k -n ai-lab rollout status "deployment/$1" --timeout="$2"; }

command -v minikube > /dev/null || { echo "minikube 가 없습니다. https://minikube.sigs.k8s.io/docs/start 를 보고 먼저 설치하세요."; exit 1; }
docker info > /dev/null 2>&1 || { echo "Docker 가 꺼져 있습니다. Docker Desktop 을 먼저 실행하세요."; exit 1; }

# Compose 와 동시에 켜면 자원이 부족하고 알림이 중복된다. 자동으로 끄지는 않는다.
if [ -n "$(docker compose ps -q --status running)" ]; then
  echo "Compose 서비스가 실행 중입니다. 검사 작업이 끝났는지 확인하고 'docker compose stop' 후 다시 실행하세요."
  exit 1
fi

echo "== 1. 이미지 확인 =="
for image in ai-monitoring-lab-ai:latest ai-monitoring-lab-backend:1.2; do
  docker image inspect "$image" > /dev/null 2>&1 || { echo "$image 이미지가 없습니다. 'docker compose build' 를 먼저 실행하세요."; exit 1; }
done
docker tag ai-monitoring-lab-ai:latest ai-monitoring-lab-ai:k8s-monitoring

echo "== 2. 클러스터 시작 =="
minikube start -p "$PROFILE" --driver=docker --container-runtime=containerd --cpus=4 --memory=8192

echo "== 3. 이미지 전달 =="
minikube -p "$PROFILE" image load --daemon ai-monitoring-lab-ai:k8s-monitoring
minikube -p "$PROFILE" image load --daemon ai-monitoring-lab-backend:1.2

echo "== YAML 검사 (실제로 만들지 않음) =="
for f in k8s-monitoring/*.yaml; do
  k create --dry-run=client --validate=strict -f "$f" > /dev/null || { echo "YAML 오류: $f"; exit 1; }
done
echo "$(ls k8s-monitoring/*.yaml | wc -l)개 파일 통과"

echo "== 4. 관리 영역 · 설정 · 저장공간 =="
k apply -f k8s-monitoring/00-namespace.yaml
k apply -f k8s-monitoring/01-config.yaml
k apply -f k8s-monitoring/02-storage.yaml

echo "== 5. PostgreSQL · Redis =="
k apply -f k8s-monitoring/03-postgres.yaml
k apply -f k8s-monitoring/04-redis.yaml
rollout postgres 300s
rollout redis 300s

echo "== 6. FastAPI (최초 실행은 모델을 내려받아 오래 걸림) =="
k apply -f k8s-monitoring/05-ai.yaml
rollout ai 900s

echo "== 7. DB 테이블 생성 =="
# 완료된 Job은 이미지를 바꿀 수 없어 지우고 다시 만든다. DB 데이터는 그대로다.
k -n ai-lab delete job migrate --ignore-not-found
k apply -f k8s-monitoring/06-migrate.yaml
k -n ai-lab wait --for=condition=complete job/migrate --timeout=300s

echo "== 8. Django · Worker =="
k apply -f k8s-monitoring/07-backend.yaml
rollout backend 300s
k apply -f k8s-monitoring/08-worker.yaml
rollout worker 300s

echo "== 9. Prometheus · Grafana =="
k apply -f k8s-monitoring/09-prometheus.yaml
k apply -f k8s-monitoring/10-grafana.yaml
rollout prometheus 300s
rollout grafana 300s

# 11-hpa.yaml 은 HPA 실험 때만 적용한다.
echo "== 결과 =="
k -n ai-lab get deployments,jobs,pvc
echo "배포 완료. 접속 연결: ./scripts/start_k8s.sh"
