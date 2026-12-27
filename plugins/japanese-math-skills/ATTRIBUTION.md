# 出典・著作者・変更の記録

## 数学文書

出典は[数識電収](https://dempacomm.github.io/)。著作者はナンブキトラ（旧名：一色三良）です。原文の名義はそのまま保持し、現在名との対応を収録台帳に記録しています。

公開登録された169記事の179 TeXファイルを保存しています。原TeXの保存は末尾の公開用コピーの例外を除き無改変です。検索用データでは改行を正規化して文章を分割し、役割・分野・年代を付与しました。抜粋には行範囲、原文への参照、前後の依存先を記録し、編集注や新しく作った例と区別しています。

[収録台帳](publication/inventory.md)と[原文の取得・照合記録](skills/write-japanese-math/references/corpus-manifest.json)を参照してください。用法の確認は数学的正しさの認証や、著作者による各注釈の承認を意味しません。

再利用の表示例：

> ナンブキトラ『文書タイトル』、数識電収、該当文書の公開URL、CC BY 4.0。原文の著者表記：一色三良。原文から抜粋し、改行を正規化した。注釈は日本語数学文書用スキルによる。

実際に行った加工だけを記してください。無改変の原TeXには改行正規化の表示は不要です。ライセンスは[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)です。

## 元になったスキル

Haruhisa Enomoto の [math-paper-skills](https://github.com/haruhisa-enomoto/math-paper-skills) の `write-research-paper` / `read-research-paper` を参照し、日本語向けに翻訳・適応しました。元の著作権表示とMITライセンスを [LICENSES/upstream-MIT.txt](LICENSES/upstream-MIT.txt) に保存しています。

参照版のファイルごとのハッシュは [upstream-manifest.json](skills/write-japanese-math/references/upstream-manifest.json)、適応の内容は [adaptation.md](skills/write-japanese-math/references/adaptation.md) に記録しています。日本語版は独立して保守します。

公開用コピーの例外：`2023-12-01-02` のTeXコメント1行から個人情報を除去し、空行として行番号を保っています。残る178ファイルは無改変です。収録マニフェストには公開用コピーのハッシュ、取得原文のハッシュ、加工箇所を区別して記録しています。元サイトの原稿は変更していません。

## v0.4.0 の追加分

証明・対訳・引用の監査手順、対訳・引用・条件列の抽出プログラム、架空の入力を使ったテストを追加しました。収録原文、台帳、用例データの内容は維持しています。
