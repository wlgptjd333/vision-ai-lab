#!/usr/bin/env bash
# CI가 보관한 이미지를 내려받아 EC2로 보내고 교체까지 실행한다.
# 사용법: deploy/send.sh            가장 최근에 성공한 CI
#         deploy/send.sh <실행 ID>  지정한 CI
set -euo pipefail
cd "$(dirname "$0")/.."
source "$HOME/.config/ai-lab/target"

RUN_ID="${1:-$(gh run list -R "$REPO" -w ai-ci.yml -b main -s success -L 1 --json databaseId --jq '.[0].databaseId // empty')}"
[ -n "$RUN_ID" ] || { echo "성공한 CI 실행이 없습니다."; exit 1; }
TAG=$(gh api "repos/$REPO/actions/runs/$RUN_ID" --jq '"\(.head_sha)-\(.id)-\(.run_attempt)"')
[[ "$TAG" =~ ^[0-9a-f]{40}-[0-9]+-[0-9]+$ ]] || { echo "태그 형식 오류: $TAG"; exit 1; }

# 1. 내려받기 (이미 받은 버전이면 건너뜀)
D="$HOME/ai-lab-releases/$TAG"
if [ ! -s "$D/tag.txt" ]; then
  mkdir -p "$D"
  gh run download "$RUN_ID" -R "$REPO" -n "ai-$TAG" -D "$D"
fi
[ "$(cat "$D/tag.txt")" = "$TAG" ] || { echo "받은 파일의 버전이 다릅니다."; exit 1; }

# 2. 전송 후 EC2에서 교체. 처음 접속하는 서버는 거부하므로 지문을 먼저 직접 확인해 등록한다.
SSH_OPTS=(-i "$KEY" -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=yes)
ssh "${SSH_OPTS[@]}" "$EC2_USER@$EC2_IP" "mkdir -p ai-lab/$TAG"
scp "${SSH_OPTS[@]}" "$D/image.tar.gz" "$D/ai.env" "$D/tag.txt" ci/probe.py deploy/update.sh \
  "$EC2_USER@$EC2_IP:ai-lab/$TAG/"
ssh "${SSH_OPTS[@]}" "$EC2_USER@$EC2_IP" "bash ai-lab/$TAG/update.sh $TAG"
