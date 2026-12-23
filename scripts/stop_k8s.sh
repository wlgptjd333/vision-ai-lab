#!/usr/bin/env bash
# 포트포워딩을 끊고 클러스터를 정지한다. 데이터와 배포 설정은 유지된다 (minikube delete 아님).
# --keep-cluster: 포트포워딩만 끊는다.
set -euo pipefail

PROFILE=ai-monitoring-k8s
PID_FILE=/tmp/ai-k8s-logs/port-forward.pids

if [ -f "$PID_FILE" ]; then
  while read -r pid; do
    # 재부팅 뒤 같은 번호를 쓰는 다른 프로그램을 끄지 않도록 이름을 확인한다.
    if tr '\0' ' ' 2> /dev/null < "/proc/$pid/cmdline" | grep -q ai-k8s-forward; then
      kill -- "-$pid" || true
    fi
  done < "$PID_FILE"
  rm -f "$PID_FILE"
fi
echo "포트포워딩 종료"

[ "${1:-}" = "--keep-cluster" ] && exit 0
minikube stop -p "$PROFILE"
minikube status -p "$PROFILE" || true   # 정지 상태면 0 이 아닌 값을 돌려준다
