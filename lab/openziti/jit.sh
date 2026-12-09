#!/usr/bin/env bash
set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/scripts/common.sh"

need docker
load_lab_config

case "${1:-}" in
  setup)
    container_id="$(compose ps -q "${ZITI_COMPOSE_SERVICE}")"
    [[ -n "${container_id}" ]] || die "Chạy demo.sh để dựng lab gốc trước."
    network_name="$(docker inspect "${container_id}" --format '{{range $name, $_ := .NetworkSettings.Networks}}{{println $name}}{{end}}' | head -n1)"
    [[ -n "${network_name}" ]] || die "Không tìm thấy Docker network."
    entity_exists identities alice-lab || die "Thiếu alice-lab. Chạy demo.sh trước."
    entity_exists service-policies portal-bind || die "Thiếu portal-bind. Chạy demo.sh trước."

    ops=zt-demo-ops
    if ! docker container inspect "${ops}" >/dev/null 2>&1; then
      docker run -d --name "${ops}" --network "${network_name}" --restart unless-stopped \
        --mount "type=bind,src=${LAB_DIR}/jit/ops.html,dst=/usr/share/nginx/html/index.html,readonly" \
        nginx:alpine >/dev/null
    fi
    [[ -z "$(docker port "${ops}")" ]] || die "Ops Console đang publish cổng."
    docker run --rm --network "${network_name}" curlimages/curl:latest --fail --silent --show-error \
      --retry 5 --retry-connrefused "http://${ops}/" | awk '/data-service="ops-zt"/ { found=1 } END { exit !found }' \
      || die "Không thấy trang Ops Console trong Docker network."

    if ! entity_exists configs ops-host; then
      ziti create config ops-host host.v1 '{"protocol":"tcp","address":"zt-demo-ops","port":80}'
    fi
    if ! entity_exists configs ops-intercept; then
      ziti create config ops-intercept intercept.v1 \
        '{"protocols":["tcp"],"addresses":["ops.ziti.internal"],"portRanges":[{"low":80,"high":80}]}'
    fi
    if ! entity_exists services ops-zt; then
      ziti create service ops-zt --configs ops-intercept,ops-host
    fi
    if ! entity_exists service-policies ops-bind; then
      ziti create service-policy ops-bind Bind --service-roles '@ops-zt' --identity-roles '#demo-host'
    fi
    info "Ops Console đã cấu hình. Chạy bash lab/openziti/jit.sh serve để mở dashboard."
    ;;
  serve|revoke)
    need python3
    export ZITI_COMPOSE_SERVICE
    exec python3 -B "${LAB_DIR}/jit/dashboard.py" "$1"
    ;;
  *)
    die "Cách dùng: $0 setup|serve|revoke"
    ;;
esac
