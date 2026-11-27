#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
JEV_VERSION="${JEV_VERSION:-}"
ASSET="${JEV_ASSET:-jev-linux-x86_64.zip}"

if [[ -z "${JEV_VERSION}" || "${JEV_VERSION}" == "tbd" ]]; then
  echo "defina JEV_VERSION com a versão fixada em setup/VERSIONS.md" >&2
  exit 2
fi

if [[ -x "${ROOT}/bin/jev" && "${JEV_FORCE:-0}" != "1" ]]; then
  echo "Jev já instalado em ${ROOT}/bin/jev (use JEV_FORCE=1 para reinstalar)"
  exit 0
fi

mkdir -p "${ROOT}/bin" "${ROOT}/model"
TMP="$(mktemp -d)"
trap 'rm -rf "${TMP}"' EXIT

URL="https://github.com/feder-cr/jev/releases/download/${JEV_VERSION}/${ASSET}"
echo "baixando ${URL}"
curl --fail --location --output "${TMP}/${ASSET}" "${URL}"

EXPECTED="$(awk -v asset="${ASSET}" '$2 == asset {print $1}' "${ROOT}/setup/checksums.txt" || true)"
if [[ -n "${EXPECTED}" ]]; then
  ACTUAL="$(sha256sum "${TMP}/${ASSET}" | awk '{print $1}')"
  if [[ "${ACTUAL}" != "${EXPECTED}" ]]; then
    echo "checksum não confere para ${ASSET}" >&2
    exit 3
  fi
else
  echo "aviso: ${ASSET} sem checksum em setup/checksums.txt" >&2
fi

unzip -o "${TMP}/${ASSET}" -d "${ROOT}/bin"
chmod +x "${ROOT}/bin/jev" 2>/dev/null || true
echo "Jev ${JEV_VERSION} instalado em ${ROOT}/bin"
