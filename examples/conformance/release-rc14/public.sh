set -eu
base=$PWD
url=https://github.com/openIE-dev/jmax/releases/download/notebook-0.1.34-rc.14
arch=x86_64-unknown-linux-gnu
if [ "$(uname)" = Darwin ];then arch=aarch64-apple-darwin;fi
mkdir -p public
cd public
for file in install.py SHA256SUMS SHA256SUMS.sig jmax-0.1.34-rc.14-$arch.tar;do
 curl -fsSL --retry 3 --max-time 120 "$url/$file" -o "$file"
 cmp "$base/build/$file" "$file"
done
bash "$base/install_verified.sh" "$base/build/allowed_signers" "$base/stable/jmax-0.1.33-$arch.tar.gz" "$base"
