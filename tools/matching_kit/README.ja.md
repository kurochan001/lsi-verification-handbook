# 要求とテストの照合ツール

[English](README.md)

IEEE 1800-2023 の要求台帳（`coverage/behaviors.json`）とテストを結び付けるツールです。担当者が照合案を作り、別の担当者が判定し、承認された案を統合します。全体の手順は[規格からテストを導く方法](../../docs/case-study-ieee1800/requirements-to-tests-method.ja.md)を参照してください。`merge.py` が承認済みの案を適用するまでは、対象リポジトリへのアクセスは読み取りのみです。提案、判定、メモはリポジトリの外の作業ディレクトリに置きます。

2026-10-26 のローカル改訂で、承認とレビュー時点の入力を結び付けました。承認後に入力が変化した場合の回帰テストがあります。

| ファイル | 用途 |
| --- | --- |
| `partition.py OUT_DIR` | 未照合の要求を担当ファイルに分割します。`p..` は引用するテストがあり、まず照合する要求です。`g..`、`a..`、`h..` は候補テストがなく、新しいテストが必要な要求です。 |
| `propose.py` | `scope`、`req`、`test` で入力を読み、`add`、`group`、`hold` で提案します。提案時に `behavior_coverage.validate()` の条件を検査します。検証担当者は `show`、`verdict`、`testverdict` を使います。 |
| `merge.py DIR --reviewer TEXT --date YYYY-MM-DD` | 最後の判定が `accept` の提案を再検査して適用します。再実行しても適用済みの内容は重複しません。`--dry-run` に対応します。 |
| `runsim.py tests/...` | Icarus Verilog 13.0 と Verilator 5.052（seed 1 と 73）でテストを実行します。どの結果が期待値に一致したかを使って `:oracle:` を決めます。 |
| `withdrawn-20261023.json` | 照合率 20% 時点の最終監査で撤回した組合せです。`propose.py` はこれらの再登録を拒否します。 |
| `workflows/match.js` | Claude Code Workflow で、区分ごとに照合担当者と検証担当者を 1 人ずつ割り当てます。 |
| `workflows/gap.js` | 区分ごとにテスト作成担当者と検証担当者を 1 人ずつ割り当てます。`combined` モードでは先に既存テストとの照合を試みます。 |
| `workflows/interpretation-review.js` | 分析担当者が解釈上の課題への回答を提案し、検証担当者がその解釈を検討します。 |

## 作業ディレクトリ

```text
<work>/
  assign/<label>.json                 partition.py の出力
  proposals/<wave>/<label>.jsonl      1 行につき 1 件の提案（JSON オブジェクト）
  proposals/<wave>/<label>.jsonl.verdicts.jsonl
  notes/<label>-tests.txt             担当者が作った新規テストの一覧
  notes/<label>-testverdicts.jsonl    検証担当者による新規テストごとの ok/defective 判定
  notes/<label>-simdiff.md            作成担当者が確認したシミュレータ間の差異
```

## 提案の記録

個別の照合は `propose.py add --out FILE` で登録します。次の形式の JSON を標準入力で渡します。

```json
{"requirement_id": "SV2023-...", "test": "tests/chN/test_x.sv",
 "observation": "刺激と、期待出力が比較する値",
 "rationale": "どの誤実装によってどの出力行がどう変わるか",
 "evidence": [{"file": "tests/chN/test_x.sv", "contains": "<条件を発生させる行>"},
              {"file": "tests/chN/test_x.expected", "contains": "<結果を示す行>"}]}
```

エラーを要求する場合は、テストに `:should_fail_because:` を指定します。期待出力の代わりに `:expected_stderr_regex:` の行を含む根拠を 1 件記録します。グループ（`group`）には `group_id`、`collective_observation`、`rationale`、`members` を記録し、各メンバーにテスト名、`observation`、`evidence` を付けます。保留（`hold`）には `test`、`requirement_ids`、`disposition`（`partial_observation`、`oracle_issue`、`citation_refinement`、`compound_requirement` のいずれか）、`explanation`、`evidence` を記録します。

<a id="workflows"></a>

## ワークフロー

`accept` の判定には、提案、各メンバーテストの入力（期待出力と補助ファイルを含む）、関連する各要求の内容と出典の SHA-256 を記録します。入力が変わった場合や、判定がこの形式の導入前に行われた場合は、`show` が承認に `[stale: ...]` を表示します。現行の入力を独立にレビューしてから、改めて `verdict --accept` を実行してください。このコマンドは確認した版を記録します。内容の妥当性は検証担当者が判断します。却下の判定には入力のスナップショットは不要です。

```mermaid
flowchart TD
  accTitle: 提案の承認と、版を照合した統合
  accDescr: 検証担当者が提案、テスト、要求を確認してハッシュを記録する。統合時に再照合し、未適用の承認と現在の入力が異なれば停止する。
  P["照合・グループ・保留の提案"] --> V["独立した検証担当者が現行の入力を読む"]
  V -- "承認" --> S["確認した提案・テスト・要求のハッシュを記録"]
  V -- "却下" --> R["却下を記録して提案の統合を見送る"]
  S --> M["merge.py が未適用の承認を再検査"]
  M --> J{"すべての検査を通り、記録した版と一致するか"}
  J -- "はい" --> W["台帳と統合ログを書き込む"]
  J -- "いいえ" --> X["書き込みを行わず終了コード 1"]
  X -- "現行の入力を独立に再レビュー" --> V
```

`merge.py` は書き込みの前に、承認済みで未適用のすべての提案とスナップショットを確認します。1 件でも検査に失敗すると、両方の台帳と統合ログを変更せず、終了コード 1 を返します。`--dry-run` でも同じ検査を行います。版の記録がない過去の承認は自動更新されません。適用済みの項目を改めて適用しても結果は変わらず、通常の台帳検査で保存済みの入力ダイジェストを照合できます。

これらのスクリプトは Claude Code の Workflow ツールに渡します。レビュー基準はスクリプト内の日本語のプロンプトにあります。代表的な引数は次のとおりです。

```js
{repo: "<repository root>", work: "<work directory>", pdf: "<the IEEE 1800-2023 PDF>",
 iverilogBin: "<Icarus Verilog 13.0>/bin",
 // match.js
 wave: "wave1", labels: ["p01-...","p02-..."],
 // gap.js
 parts: [{label: "p01-...", wave: "wave1", mode: "gap" | "combined" | "annexA"}],
 verifyOnly: false, resume: false,
 // interpretation-review.js
 batches: [{label: "A", issues: ["ISSUE-NAME", ...]}]}
```

検証担当者の作業が終わったら提案を統合し、手順書の第 9 節に従って台帳を再生成・検査します。
