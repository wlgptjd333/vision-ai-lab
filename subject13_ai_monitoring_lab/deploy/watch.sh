#!/usr/bin/env bash
# main의 새 CI가 성공하면 EC2에 배포한다. 켜 둔 동안만 동작한다. 종료: Ctrl+C
# 공개 저장소에 이 PC를 실행 장비로 등록하지 않으려고, PC가 결과를 확인하는 방식을 쓴다.
set -euo pipefail
cd "$(dirname "$0")/.."
source "$HOME/.config/ai-lab/target"
INTERVAL="${INTERVAL:-30}"

# event=push: 다른 사람이 보낸 PR의 실행 결과는 배포 대상에서 제외한다.
latest() {
  gh api "repos/$REPO/actions/workflows/ai-ci.yml/runs?branch=main&event=push&per_page=1" \
    --jq '.workflow_runs[0] // empty | "\(.id) \(.run_attempt) \(.status) \(.conclusion)"'
}

read -r id attempt _ <<< "$(latest)" || true
seen="${id:-}-${attempt:-}"
echo "감시 시작: $REPO (마지막 실행 $seen). 다음 push부터 배포합니다."
while sleep "$INTERVAL"; do
  line=$(latest) || { echo "$(date +%T) GitHub 조회 실패, 다시 시도"; continue; }
  read -r id attempt status conclusion <<< "$line" || true
  [ -n "${id:-}" ] && [ "$id-$attempt" != "$seen" ] && [ "$status" = completed ] || continue
  seen="$id-$attempt"
  if [ "$conclusion" != success ]; then
    echo "$(date +%T) CI $id $conclusion: 배포하지 않음"
  elif bash deploy/send.sh "$id"; then
    echo "$(date +%T) CI $id 배포 완료"
  else
    echo "$(date +%T) CI $id 배포 실패"
  fi
done
