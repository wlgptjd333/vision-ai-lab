#!/usr/bin/env bash
# 로컬 Kubernetes가 사용할 AI 서버를 바꾼다. 추론 주소와 지표 수집 주소를 함께 바꾼다.
#   deploy/use_ai.sh tunnel   EC2까지 SSH 터널을 연다 (켜 둔 상태로 유지)
#   deploy/use_ai.sh ec2      EC2의 AI 사용
#   deploy/use_ai.sh local    클러스터 안의 AI로 복귀
set -euo pipefail
cd "$(dirname "$0")/.."
PORT=18002
# Pod에서 이 PC로 들어오는 주소 (Docker Desktop 제공)
REMOTE=host.docker.internal:$PORT
PROM=k8s-monitoring/09-prometheus.yaml
k() { minikube -p ai-monitoring-k8s kubectl -- --context=ai-monitoring-k8s -n ai-lab "$@"; }

restart_prometheus() {
  k rollout restart deployment/prometheus
  k rollout status deployment/prometheus --timeout=120s
}

case "${1:-}" in
  tunnel)
    source "$HOME/.config/ai-lab/target"
    exec ssh -N -i "$KEY" -o IdentitiesOnly=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 \
      -o StrictHostKeyChecking=yes -L "127.0.0.1:$PORT:127.0.0.1:8001" "$EC2_USER@$EC2_IP"
    ;;
  ec2)
    # 연결되지 않은 주소로 바꾸지 않도록 먼저 검사한다.
    python3 ci/probe.py "$PORT" --wait-seconds 5
    k set env deployment/worker "AI_SERVICE_URL=http://$REMOTE"
    k rollout status deployment/worker --timeout=120s
    python3 - "$PROM" "$REMOTE" <<'PY' | k apply -f -
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
pattern = r'dns_sd_configs:\n +- names: \["ai-metrics\.[^\n]+\n +type: A\n +port: 8001\n +refresh_interval: 5s'
text, count = re.subn(pattern, f'static_configs:\n          - targets: ["{sys.argv[2]}"]', text)
if count != 1:
    sys.exit("ai 수집 설정을 찾지 못했습니다.")
print(text)
PY
    restart_prometheus
    ;;
  local)
    k set env deployment/worker AI_SERVICE_URL-
    k rollout status deployment/worker --timeout=120s
    k apply -f "$PROM"
    restart_prometheus
    ;;
  *)
    sed -n '2,5p' "$0"; exit 1
    ;;
esac
