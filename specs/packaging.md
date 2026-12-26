# Manjaro / Arch での更新

shortcut-pass-through 上で、本家のリリースに独自修正を載せて libskk を作る。
本家とパッケージ用の変更は Git 履歴で分け、以前の PKGBUILD の文字列置換は使わない。

初回は `git remote add upstream https://github.com/ueno/libskk.git` で本家を登録する。
この設定は clone ごとに必要。既に登録済みなら不要。

更新はリポジトリ直下で実行する。まず `git status` でブランチと未保存の変更を確認する。

```sh
git fetch upstream --tags
git tag --sort=-version:refname | head
```

対象のリリースを選び、以下の 1.1.1 をそのタグに置き換える。
競合したら解消して `git rebase --continue`、中止は `git rebase --abort`。
rebase 成功後にパッケージを作る。

```sh
git rebase 1.1.1 && makepkg -s
```

- 初回の現行版作成はタグ取得後に `makepkg -s` だけでよい。依存不足時は -s が導入を求める。
- ローカルの HEAD を展開する。未コミットのソース変更は含めない。PKGBUILD 自体は makepkg が作業ツリーから読む。
- バージョンはHEAD と upstream/master の共通祖先からたどれる直近の数値タグ（X.Y.Z）、そこからのコミット数、短縮ハッシュを含む。本家履歴上の数値タグは本家専用とし、fork 独自のコミットに付いたタグは使わない。タグがない場合は停止する。同じ版を再作成するときは `makepkg -sf` で既存の成果物を上書きする。
- 1.1.1 は Autotools、Meson 移行後は Meson でビルドし、本家のテストと変換中・候補選択中の Shift+Space の通過を検証する。
- 出力は makepkg の保存先（既定はカレントディレクトリ）。導入、更新保留の解除、GitHub への反映は別作業。
