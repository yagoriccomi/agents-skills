#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
"$script_dir/obter-doc.sh" "https://developers.facebook.com/documentation/business-messaging/whatsapp/changelog"
