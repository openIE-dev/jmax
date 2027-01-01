set -euo pipefail
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
export HOME="$root/home" HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_AUTO_UPDATE=1 HOMEBREW_NO_ENV_HINTS=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_INSTALL_UPGRADE=1
mkdir -p "$HOME"
git clone -q --depth 1 https://github.com/Homebrew/brew.git "$root/brew"
export PATH="$root/brew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
brew --version
test "$(brew --prefix)" = "$root/brew"
brew install openie-dev/jmax/jmax
jmax --version
test "$(jmax --version)" = "jmax 0.1.33"
test "$(jmax eval '6*7')" = 'I64(42)'
git -C "$(brew --repo openie-dev/jmax)" rev-parse HEAD
echo PASS homebrew
