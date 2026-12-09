#!/usr/bin/env bash
set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/common.sh"

need docker
load_lab_config

info "Trạng thái OpenZiti"
compose ps
info "Backend health trong Docker network"
container_id="$(compose ps -q "${ZITI_COMPOSE_SERVICE}")"
network_name="$(docker inspect "${container_id}" --format '{{range $name, $_ := .NetworkSettings.Networks}}{{$name}}{{"\n"}}{{end}}' | head -n1)"
docker run --rm --network "${network_name}" curlimages/curl:latest --fail --silent --show-error --head http://zt-demo-web:80/

info "Xác minh backend không publish port"
published="$(docker port zt-demo-web)"
[[ -z "${published}" ]] || die "FAIL: backend đang publish port: ${published}"
bindings="$(docker inspect zt-demo-web --format '{{json .HostConfig.PortBindings}}')"
printf 'PortBindings=%s\n' "${bindings}"

info "Policy advisor"
advisor="$(ziti policy-advisor services portal-zt -q)"
printf '%s\n' "${advisor}"

advisor_line() {
  awk -v name="$1" 'index($0, ": " name " (") { print }' <<<"${advisor}"
}

alice_line="$(advisor_line alice-lab)"
[[ "${alice_line}" =~ ^OKAY[[:space:]]*: ]] \
  && grep -Eq 'Dial:[[:space:]]+Y([[:space:]]|$)' <<<"${alice_line}" \
  || die "Alice chưa có Dial và đường đi qua router online tới portal-zt."

host_line="$(advisor_line "${ZITI_ROUTER_NAME}")"
[[ "${host_line}" =~ ^OKAY[[:space:]]*: ]] \
  && grep -Eq 'Bind:[[:space:]]+Y([[:space:]]|$)' <<<"${host_line}" \
  || die "Identity host chưa có Bind và đường đi qua router online tới portal-zt."

entity_exists identities bob-lab || die "Chưa có identity bob-lab."
bob_line="$(advisor_line bob-lab)"
if grep -Eq 'Dial:[[:space:]]+Y([[:space:]]|$)' <<<"${bob_line}"; then
  die "Bob đang có Dial tới portal-zt; không đúng kịch bản deny."
fi

info "Kiểm tra listener host (TCP/80 và 8080 phải không có listener do lab tạo)"
if command -v ss >/dev/null 2>&1; then ss -lntp | grep -E ':(80|8080)\b' || true; fi
info "Server-side checks hoàn tất; allow/deny vẫn cần kiểm thử từ client."

