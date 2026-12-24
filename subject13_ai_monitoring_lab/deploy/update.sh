#!/usr/bin/env bash
# EC2에서 실행한다. 새 이미지로 교체하고 추론 검사에 실패하면 이전 컨테이너로 되돌린다.
# 처음 배포할 때도 같은 스크립트를 쓴다. 교체하는 동안 AI 서버는 잠시 멈춘다.
set -euo pipefail
TAG="${1:?배포할 태그를 입력하세요}"
[[ "$TAG" =~ ^[0-9a-f]{40}-[0-9]+-[0-9]+$ ]] || { echo "태그 형식 오류"; exit 1; }
NAME=ai-lab-ai
OLD=ai-lab-ai-previous
d() { sudo -n docker "$@"; }
exists() { d container inspect "$1" > /dev/null 2>&1; }

cd "$HOME/ai-lab"
exec 9> update.lock
flock -n 9 || { echo "다른 배포가 진행 중입니다."; exit 1; }
cd "$TAG"
[ "$(cat tag.txt)" = "$TAG" ] || { echo "받은 파일의 버전이 다릅니다."; exit 1; }
d load -i image.tar.gz

# 1. 지금 컨테이너를 되돌리기용으로 남긴다. 그 전 버전은 이미지까지 지워 디스크를 비운다.
if exists "$NAME"; then
  if exists "$OLD"; then
    old_image=$(d container inspect -f '{{.Config.Image}}' "$OLD")
    d rm -f "$OLD"
    d rmi "$old_image" || true   # 다른 컨테이너가 쓰고 있으면 남긴다
  fi
  d stop "$NAME"
  d rename "$NAME" "$OLD"
fi

# 2. 실행 후 추론 검사. 8001은 서버 안에서만 열고, 밖에서는 SSH 터널로 접속한다.
if d run -d --name "$NAME" --restart unless-stopped \
    --env-file ai.env -v ai-lab-cache:/tmp/huggingface \
    --log-opt max-size=5m --log-opt max-file=2 \
    -p 127.0.0.1:8001:8001 "ai-lab-ai:$TAG" \
  && python3 probe.py 8001
then
  echo "$TAG" > "$HOME/ai-lab/current"
  rm -f image.tar.gz
  echo "배포 성공: $TAG"
else
  echo "배포 실패: $TAG"
  d logs --tail 30 "$NAME" || true
  d rm -f "$NAME" || true
  if exists "$OLD"; then
    d rename "$OLD" "$NAME"
    d start "$NAME"
    python3 probe.py 8001 && echo "이전 버전으로 복구했습니다."
  fi
  exit 1
fi
