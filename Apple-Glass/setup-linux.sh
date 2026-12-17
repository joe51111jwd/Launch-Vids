#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p raw log src assets build edit mix
package=blender-4.5.17-linux-x64
digest=b7d09d1aa7c346fed1e56390e815dbf1589d47324734fbad9e2007fe75ca0b8d
check_download() {
    echo "$digest  $package.tar.xz" | sha256sum -c -
}
if [[ ! -x "$package/blender" ]]; then
    for base in https://mirrors.ocf.berkeley.edu/blender/release https://download.blender.org/release https://mirrors.dotsrc.org/blender/blender-release https://ftp.halifax.rwth-aachen.de/blender/release; do
        if [[ -f "$package.tar.xz" ]] && check_download; then break; fi
        curl -fSL --connect-timeout 8 --speed-time 15 --speed-limit 125000 --max-time 240 --silent --show-error "$base/Blender4.5/$package.tar.xz" -o "$package.tar.xz" && check_download && break
    done
    check_download
    tar -xf "$package.tar.xz"
fi
if ldd "$package/blender" | grep -q 'not found' || ! command -v ffmpeg >/dev/null ; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get -qq update
    apt-get -qq install -y --no-install-recommends libxrender1 libxi6 libxfixes3 libxkbcommon0 libsm6 libgl1 libxxf86vm1 libegl1 libx11-6 libxext6 libxrandr2 libxinerama1 libgomp1 libice6 libfontconfig1 ffmpeg
fi
ln -sfn "$package/blender" blender
"$package/blender" --version |head -n 2
"$package/blender" -b -t 4 --factory-startup --python-exit-code 1 --python-expr "import bpy; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.refresh_devices(); print('Devices',[(d.name,d.type) for d in p.devices]); assert any(d.type=='OPTIX' for d in p.devices)"
