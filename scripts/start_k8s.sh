#!/usr/bin/env bash
# 배포된 Kubernetes 환경을 켜고 4개 서비스를 PC 포트에 연결한다. 종료: scripts/stop_k8s.sh
set -euo pipefail

PROFILE=ai-monitoring-k8s
LOG_DIR=/tmp/ai-k8s-logs
PID_FILE=$LOG_DIR/port-forward.pids
k() { minikube -p "$PROFILE" kubectl -- --context="$PROFILE" "$@"; }

# 1. 포트 충돌 확인
for port in 18000 18001 19090 13000; do
  if [ -n "$(ss -H -ltn "sport = :$port")" ]; then
    echo "포트 $port 사용 중. 이미 켜져 있다면 그대로 쓰고, 다시 연결하려면 ./scripts/stop_k8s.sh --keep-cluster 를 먼저 실행하세요."
    exit 1
  fi
done

# 2. 클러스터 시작. 새로 만들지 않도록 기존 프로필이 있을 때만 진행한다.
# 표 출력은 이름에 색상 코드가 붙어 검색되지 않으므로 JSON 으로 확인한다.
profiles=$(minikube profile list -o json 2> /dev/null || true)
grep -q "\"Name\":\"$PROFILE\"" <<< "$profiles" || { echo "클러스터가 없습니다. ./scripts/deploy_k8s.sh 를 먼저 실행하세요."; exit 1; }
minikube start -p "$PROFILE"

# 3. 7개 서비스 준비 대기
for svc in postgres redis ai backend worker prometheus grafana; do
  k -n ai-lab rollout status "deployment/$svc" --timeout=900s
done

# 4. 포트포워딩. Pod 가 교체되면 연결이 끊기므로 끊길 때마다 다시 연결한다.
mkdir -p "$LOG_DIR"
: > "$PID_FILE"
forward() {
  setsid bash -c '
    while true; do
      minikube -p "$1" kubectl -- --context="$1" -n ai-lab port-forward "svc/$2" "$3"
      sleep 2
    done' ai-k8s-forward "$PROFILE" "$1" "$2" > "$LOG_DIR/$1.log" 2>&1 < /dev/null &
  echo $! >> "$PID_FILE"
}
forward backend 18000:8000
forward ai 18001:8001
forward prometheus 19090:9090
forward grafana 13000:3000

# 5. 실제 응답 확인
k -n ai-lab get pods
for url in \
  http://localhost:18000/health/ \
  http://localhost:18001/health \
  http://localhost:19090/-/ready \
  http://localhost:13000/api/health
do
  curl -fsS --retry 30 --retry-all-errors --retry-delay 2 --max-time 5 "$url" 2> /dev/null \
    || { echo "응답 없음: $url (로그: $LOG_DIR)"; exit 1; }
  echo
done

echo "Django     http://localhost:18000"
echo "FastAPI    http://localhost:18001/docs"
echo "Prometheus http://localhost:19090/targets"
echo "Grafana    http://localhost:13000"
