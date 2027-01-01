# lsi-verification-handbook が認めているオープンソースツールと用途

[English](OPEN_SOURCE_TOOLS.md) · [README](../README.ja.md) · [AI 開発方針](../AI_POLICY.ja.md)

例題ごとの入力、期待動作、検査手順を根拠にし、実際に実行した範囲を記録します。公開プロジェクトの解説と結果の再現を区別します。

表では最低要件（≥）、固定版、動作確認例を区別します。ツールは記載した用途に限って使います。

| ツール | 認められている用途 | 利用条件と制限 | 根拠 |
| --- | --- | --- | --- |
| Icarus Verilog、Verilator、kirimasim | 各シミュレータに対応する例題を実行します。 | 例題の README でオプションと対象範囲を確認します。Icarus 14 系は動作確認例です。 | [README](../README.ja.md) · [kirimasim.yml](../.github/workflows/kirimasim.yml) |
| Yosys、SymbiYosys (SBY)、Z3 | 形式検証の演習で設計を読み込み、プロパティを検査します。 | 指定された版の環境で、モード、仮定、深さを記録します。 | [README](../examples/local-formal-common/README.ja.md) |
| cocotb | Python から DUT を駆動し、応答を検査します。 | 演習の入力と独立した期待動作を使い、シミュレータを記録します。 | [README](../examples/local-cocotb/README.ja.md) |
| Python ≥ 3.12 | 文書を検査し、例題の環境を準備します。 | 全例の環境には Python 3.13 以上が必要です。docs、smoke、full の結果を区別します。 | [README](../README.ja.md) · [環境設定](../tools/ENVIRONMENT.ja.md) |

## 一覧にない用途とソースコードの扱い

一覧にないツールや用途は、名前、版、目的、根拠にしたい情報を添えて事前に[保守者に確認](https://github.com/kurochan001/lsi-verification-handbook/issues/new/choose)してください。CI で使用した実績だけで、出力を期待値の根拠にはできません。

ツールの実行許可はソースの閲覧や移植の許可を含みません。実装担当には GPL・LGPL のソースを渡しません。[商用 EDA ツールの制限と承認手順](../AI_POLICY.ja.md)に従ってください。
