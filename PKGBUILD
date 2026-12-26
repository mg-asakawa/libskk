pkgname=libskk
pkgrel=1
pkgdesc="GObject-based library for Japanese kana-to-kanji conversion"
arch=('x86_64')
url="https://github.com/mg-asakawa/libskk"
license=('GPL-3.0-or-later')
depends=(glib2 json-glib libgee libxkbcommon)
makedepends=(git glib2-devel gobject-introspection meson vala)

# バージョンと展開元を同じコミットに固定し、PKGBUILD の自動書き換えを避ける。
_commit=$(git -C "$startdir" rev-parse --verify HEAD) || exit 1
# fork だけに付けたタグが本家のリリース番号を上書きしないようにする。
_base=$(git -C "$startdir" merge-base "$_commit" upstream/master) || {
  echo 'Fetch upstream first: git fetch upstream --tags' >&2
  exit 1
}
_tag=$(git -C "$startdir" describe --tags --abbrev=0 --match '[0-9]*.[0-9]*.[0-9]*' "$_base") || {
  echo 'Fetch release tags with: git fetch upstream --tags' >&2
  exit 1
}
if [[ ! $_tag =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "Unsupported release tag: $_tag" >&2
  exit 1
fi
_count=$(git -C "$startdir" rev-list --count "refs/tags/$_tag..$_commit") || exit 1
_short=$(git -C "$startdir" rev-parse --short "$_commit") || exit 1
pkgver=$_tag.r$_count.g$_short

prepare() {
  mkdir -p "$_commit"
  (
    set -o pipefail
    git -C "$startdir" archive "$_commit" | bsdtar -xf - -C "$_commit"
  )
}

build() {
  cd "$_commit"
  if [[ -f meson.build ]]; then
    arch-meson . _build -Ddocs=disabled
    meson compile -C _build
  else
    ./autogen.sh --prefix=/usr
    make
  fi
}

check() {
  # 個人の dconf を使わず、user-dict.dat を共有するテストは順番に実行する。
  local -x GSETTINGS_BACKEND=memory
  cd "$_commit"
  if [[ -f meson.build ]]; then
    meson test -C _build --num-processes 1 --print-errorlogs
  else
    make -j1 check
  fi
}

package() {
  cd "$_commit"
  if [[ -f meson.build ]]; then
    meson install -C _build --destdir "$pkgdir"
  else
    make DESTDIR="$pkgdir" install
  fi
}
