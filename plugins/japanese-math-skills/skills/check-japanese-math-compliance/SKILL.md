---
name: check-japanese-math-compliance
description: 日本語の数学原稿を執筆者の立場で執筆規約と照合し、違反候補と修正後の影響を点検する。規約点検の依頼と write-japanese-math の仕上げに使う。独立査読や証明の認定は扱わない。
---

# 日本語原稿の規約点検

点検だけを頼まれたら原稿・台帳を変更しない。執筆から続ける場合も編集範囲を広げない。
一人で以下を進め、途中で依頼者に工程の操作を求めない。独立レビューや証明確認の判定は変更しない。

1. [執筆スキル](../write-japanese-math/SKILL.md)の資料案内と[必須規則](../write-japanese-math/references/mandatory-rules.md)を開き直す。執筆を再開する指示として循環させない。著者の指定、局所規則、該当資料の節を読み、追加規則・例外と適用範囲を `scope.local` に列挙する。全件なら現行の本文・付録の全該当箇所を、限定修正なら前後と利用先を含める。
2. `tools/writing_compliance.py` を備えたハーネスでは[実行方法](../write-japanese-math/references/validation.md)に従い、現行版から点検票を取る。他の環境では同じ項目を作業メモで追い、入力ファイル、定義、証明、添字、閉包、減少尺度の候補を検索する。
3. 以下を別々に読み、各規則について対象箇所、根拠、修正または残す理由を記す。候補がない項目も読む。

| 工程 | 照合する内容 |
|---|---|
| 構成 | [執筆基準](../write-japanese-math/references/paper-writing.md)に沿い、各定理とその利用先を対応させる。追加仮定の作用域、分割、地の文を含む定義語、節のつながりを確認する。 |
| 証明 | 主張から必要な仮定へ戻り、[省略判断](../write-japanese-math/references/proof-detail.md)と[用例](../write-japanese-math/references/argument-guide.md)を参照する。目標、選択の順序、操作の式、根拠と結論を照合する。数学的な疑義は別に報告する。 |
| 文体 | [日本語スタイル](../write-japanese-math/references/japanese-style.md)と[用例](../write-japanese-math/references/lexicon.md)を引き、式を含む文を通して読み、述語・接続・著者の語彙を点検する。 |
| 記法 | [組版規則](../write-japanese-math/references/tex.md)に従って対象と記号を双方向にたどり、添字を変更した場合は初項から和の範囲まで計算し直す。 |
| 引用 | 引用した主張を出典と照合し、番号、仮定、適用箇所と文献表を確認する。 |
| 組版 | エンジン、見出し、ラベル、図表、影響する組版結果を確認する。ビルドは必要な修正をまとめた後に行う。 |

4. 候補の全文を読み、例外には根拠を付ける。たとえば複素共役の `\overline` は閉包の違反に数えない。正当な表記を機械置換しない。
5. 許可された違反を修正し、最終版で再抽出する。各指摘を旧箇所から修正箇所と利用先へ追い、影響した工程をやり直して `regression.uses` に記す。修正なしでも最終版との照合結果を記す。未解決ならその範囲・理由を報告し、適合済みとしない。
6. 点検票と現行入力を照合する。報告には対象、点検した規則、主な根拠、例外、残件をまとめる。小さな訂正では一時メモで済ませる。

## 範囲と根拠を確かめる

- 条件の列挙には[条件列の抽出](scripts/condition_inventory.py)を使える。スキル内で `python3 -B scripts/condition_inventory.py --list --aux build/main.aux main.tex body.tex` のように、現行のTeXファイルを掲載順に明示する。補助ファイルごとに `--aux` を繰り返す。`\crefrange` と `\Crefrange` は星付きも含めて両端を拾う。途中の項、括弧、表示順とリンクは組版結果を開いて調べる。
- `metric-hyphen` は `$p$-開球` のような表記の候補を示す。`$G$-delta` などの意味を前後から確認する。`checked` には範囲内の `ファイル:行` と根拠を書く。例えば「`body.tex:4` にある開球の中心と距離を直後の包含式の両辺で照合した」と記す。
- 回数の指定があれば各回の版、点検箇所、指摘、処置、再照合を対応させる。検索やビルドの回数とは区別する。独立レビューへの委任は明示された場合に限る。
- 証明、対訳、引用の専門的な点検には、利用できれば `audit-mathematical-proof`、`audit-math-translation`、`audit-math-citations` を使い、規約点検と結論を分ける。
