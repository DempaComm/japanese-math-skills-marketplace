# 日本語数学文書用スキル

日本語の論文・解説・講義ノートの執筆、点検、監査に使える6本のスキルを収録しています。

- `write-japanese-math` — 執筆、和訳を伴う改稿、推敲。
- [`check-japanese-math-compliance`](skills/check-japanese-math-compliance/SKILL.md) — 執筆者による規約点検と修正後の再検査。
- `read-japanese-math` — 明示的に委任された独立レビュー。
- [`audit-mathematical-proof`](skills/audit-mathematical-proof/SKILL.md) — 証明を仮定と量化に戻って検証し、根拠の不足と影響を示す。
- [`audit-math-translation`](skills/audit-math-translation/SKILL.md) — 日英両方向の脱落・追加・意味の違いと採用した修正を照合する。
- [`audit-math-citations`](skills/audit-math-citations/SKILL.md) — 各引用の書誌・原典の主張・仮定・適用を確認する。

使い方の例

> $write-japanese-math を使って、この定理と証明を日本語の解説にしてください。読者は学部3年程度です。

> $write-japanese-math を使って第2節を推敲してください。定理の主張とラベルは変更しないでください。

> $check-japanese-math-compliance を使って、この原稿を変更せずに、執筆規約に合わない箇所と根拠を示してください。

> 別エージェントに $read-japanese-math を使わせ、凍結したこの原稿を editorial 方式でレビューしてください。

169記事に属する179の公開TeXファイルの出典・用例・ハッシュを執筆スキルに同梱する。
全文を毎回読み込まず、文脈別表現と検索スクリプトを使う。
独立レビューは執筆者の作業履歴を渡さずに開始する必要がある。

[DempaComm marketplace](https://github.com/DempaComm/japanese-math-skills-marketplace)
から6スキルとコーパスをまとめて導入できます。手順は[導入](#導入)を参照してください。
**v0.4.0** で証明・対訳・引用の監査を追加しました。執筆者の点検は共通23項目と日本語の文末の計24項目です。[条件列の抽出](skills/check-japanese-math-compliance/scripts/condition_inventory.py)では `\crefrange` などの両端を拾います。途中の項と表示順は組版結果で確認します。

> $audit-math-citations で補題2の引用を原典と照合し、どの仮定がどこで満たされるかを原稿を変えずに示してください。

**v0.3.0** では、初稿後に[必須規則](skills/write-japanese-math/references/mandatory-rules.md)を読み直し、構成・証明・文体・記法・引用・組版を順に点検します。点検のみの依頼では原稿を変更しません。

公開版 **v0.2.0** には、[六つの改稿例](skills/write-japanese-math/references/worked-revisions.md)、[入力とともに変わる対象の記述](skills/write-japanese-math/references/parameter-dependent-constructions.md)、[対訳稿とKichoの赤字の扱い](skills/write-japanese-math/references/workflow.md#対訳稿とkichoの赤字)を収録しています。
ライセンスと適用範囲は [LICENSE.md](LICENSE.md)、著作者・出典・加工内容は [ATTRIBUTION.md](ATTRIBUTION.md) を参照。

コーパスは34の文章上の役割を整理し、34件の用法確認済み例と408件の自動候補を分けている。改行をまたぐ検索、分野・定理環境による絞り込み、重複除外に対応する。詳しくは [コーパスの読み方](skills/write-japanese-math/references/corpus-method.md) と [文脈別辞書](skills/write-japanese-math/references/lexicon.md) を参照。

## ブラウザで検索する

[日本語コーパス検索](http://127.0.0.1:8769/) を開く。
サーバー停止中は `検索.command` をダブルクリックするか、次を実行する。

```sh
python3 viewer/serve.py
```

起動時に原TeXのハッシュを照合し、最新のコーパスと辞書から閲覧データを生成する。
ターミナルを閉じるか Ctrl-C で停止する。ポートが使用中なら `python3 viewer/serve.py --port 8770` のように変更できる。

語句の連続一致／同じ文にすべての語、用法確認済み例、文章の役割、年代、分野、文書、定理環境で絞り込める。
「本文と出典を見る」から前後の原TeX、追加の文脈、同じ文章の掲載箇所を読める。
原文と出典のコピー、公開ページへのリンク、結果のページ送りがある。
検索条件はURLに残る。初期画面は用法確認済み例を表示する。

## 証明のまとまり

[証明の運びを読む](http://127.0.0.1:8769/?evidence=passages) で、21件の採録を表示できる。
「仮定・設定→目標→論証→結論」ごとに編集注と対応する原文を開ける。
採録範囲、参考にする運び、そのまま移さない点、前後の依存先を併記する。
[用例集](skills/write-japanese-math/references/proof-passages.md) はスキルからも参照される。

## 収録範囲と出典

- [公開文書の収録台帳](publication/inventory.md)：191記事と公開登録ファイルの照合、既存コーパスとの対応。
- [収録方針](publication/collection-policy.md)：原文保存、文脈付き採録、確認状態、追加順序。
- [ライセンスと適用範囲](LICENSE.md)、[出典表示](ATTRIBUTION.md)。

ナンブキトラと一色三良は同一人物で、現在の名義はナンブキトラ。
台帳では原文の著者表記を保持し、対応する現在名を別欄で記録する。
179ファイルを保存し、本文のある177ファイルから21,801の検索単位を生成した。本文が空のひな形2ファイルは原文として保持する。TeXがない22記事は未収録。

[目的別の案内](skills/write-japanese-math/references/argument-guide.md)から14の論証の運びを選べる。各例には使う場面・必要な前提・説明を補う点があり、検索画面の「証明の目的」でも同じ分類を使える。

## 改稿の判断

[改稿案内](skills/write-japanese-math/references/revision-guide.md)に、対象の明示、選択への独立性、点ごとの量、条件の向き、近似の対象、導入と定義の整合性を整理しています。適用条件と保つべき数学的内容を確認して使います。

## 導入

### Codex marketplaceから導入する

[DempaComm marketplace](https://github.com/DempaComm/japanese-math-skills-marketplace)
から **Japanese Math Skills** を導入すると、6スキルと用例コーパスを一緒に使えます。
`codex plugin` に対応する Codex CLI で、次を実行します。

```sh
codex plugin marketplace add DempaComm/japanese-math-skills-marketplace
codex plugin add japanese-math-skills@dempacomm
```

導入後は新しいチャットを開始してください。marketplaceを登録した後は、
対応するアプリのプラグイン一覧で **DempaComm** を選び、
**Japanese Math Skills** をインストールすることもできます。
詳しくは[marketplaceの導入案内](https://github.com/DempaComm/japanese-math-skills-marketplace#導入)を参照してください。

更新は次のコマンドで行い、新しいチャットを開始します。

```sh
codex plugin marketplace upgrade dempacomm
codex plugin add japanese-math-skills@dempacomm
```

marketplace版は公開コミットのスナップショットなので、このリポジトリの変更は自動反映されません。

### ZIPで手動導入する

ZIPを展開し、`skills/write-japanese-math`、`skills/check-japanese-math-compliance` と `skills/read-japanese-math` の3フォルダを、利用環境のスキル探索ディレクトリに一緒にコピーします。規約点検用とレビュー用のスキルが執筆基準を参照するため、3フォルダを隣接させてください。既存の同名スキルがある場合は、先に退避してから更新してください。ライセンスと出典の表示は各フォルダ内にも同梱しています。

監査を使う場合は `skills` 内で `audit-` から始まる該当フォルダも追加します。同名の監査スキルを手動で導入済みなら、使う版を一つ選んでください。条件列・引用・対訳の抽出には Python 3.10 以上の標準ライブラリを使います。

### コーパス検索ツール

検索ツールには **Python 3.10以上**が必要です。追加PythonパッケージやTeXのインストールは不要です。閲覧にはJavaScriptが有効なブラウザを使います。検索・閲覧コマンドは、このREADMEがあるパッケージのルートで実行してください。

```sh
python3 viewer/serve.py
python3 skills/write-japanese-math/scripts/corpus.py '1の分割' --limit 3
python3 skills/write-japanese-math/scripts/corpus.py '1の分割' --literal --tier all --limit 3
```

「1の分割」「局所有限性」「well-defined」は登録された別表記も検索します。本文CLIでは `--literal`、画面では「入力どおりに探す」で展開を無効にできます。CLIの既定は2020年以降で、`--tier all` は全年代です。

## 配布版の検査

展開先のルートで次のコマンドを実行できます。抽出ツールは候補を示します。証明の正否、対訳の意味、引用の妥当性は関連箇所を読んで判断します。

```sh
python3 -B -m unittest discover -s tests
python3 -B -m unittest discover -s skills/check-japanese-math-compliance/scripts/tests
python3 -B -m unittest discover -s skills/write-japanese-math/scripts/tests
node viewer/tests/purpose-filter.cjs
```

## 初版の検証と限界

原文ハッシュ・出典・用例の範囲を検査し、検索と分類の自動テストを実施しています。全原稿の数学的検証、独立した利用評価、ブラウザの実操作・見た目の検査は完了していません。TeXのない22記事は未収録です。詳しくは [検査記録](publication/validation.md) を参照してください。

公開用ZIPは収録対象を限定して作成します。ローカルの改稿事例、会話履歴、作業環境の設定は配布対象外です。

公開用コピーの例外：`2023-12-01-02` のTeXコメント1行から個人情報を除去し、空行として行番号を保っています。残る178ファイルは無改変です。収録マニフェストには公開用コピーのハッシュ、取得原文のハッシュ、加工箇所を区別して記録しています。元サイトの原稿は変更していません。
