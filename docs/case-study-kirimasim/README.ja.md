# kirimasimでローカル検証例を実行する

[English](README.md)

2026-12-27時点の登録表は230項目で、自動選択する計画は140例・167構成です。`uvm`スイートは、これとは別にUVMの例12個（13ジョブ）を選びます。固定版のUVMライブラリを使うと、リリース版の0.7.5では13ジョブすべて、0.7.4では10ジョブが合格します（[状況](#kirimasimがuvmに対応したら)）。`python3 tools/run_kirimasim_examples.py --list`が、選択する例と構成数を表示します。以下の80例・107ジョブは2026-11-03の実測記録であり、その後に加えた例（LBIST、RAM、PLL・ADC・PWMなど）のkirimasimでの実行結果を含みません。追加した例の結果は、毎日の[Kirimasim latest](../../tools/CI.ja.md#kirimasimの最新版)で確かめます。Icarusでの確認は、各例のREADMEと[由来](../../PROVENANCE.ja.md)を参照してください。

2026-11-03に、このリポジトリのIcarus向け検証例を[kirimasim](https://github.com/kurochan001/kirimasim)で実行し、テストベンチ2件の修正後、80例・107構成のsmokeがすべてPASSしました。対象、実行方法、移植時に見つけた問題、確認できない範囲を記録します。これは教材側の回路とチェッカーを使った互換性確認であり、SystemVerilog全体への適合性評価ではありません。その後の版を含む[実行結果の一覧](results.ja.md)は、別のページにまとめています。

## 1. 対象と判定方法

[`tools/regressions.json`](../../tools/regressions.json)の130登録行から、`kind=simulation`かつ必要ツールが`iverilog`・`vvp`だけの80例を選びました。構成行列を展開すると107ジョブです。各例の既存smoke計画をそのまま使い、境界条件、固定ケース、seed 17のランダム入力、誤実装の検出、必要な機能カバレッジ、完了数、JUnitとソースハッシュを判定します。例ごとに含まれる項目は異なります。

通常回路の終了コード0だけを合格条件にしていません。意図的な誤実装・不正入力等は、既存ランナーが予定する失敗ラベルで検出される必要があります。未実装、コンパイルエラー、クラッシュ、タイムアウトは検出成功へ数えません。機能カバレッジは各例の`COVER`ログと要求カタログによるもので、ネイティブの`covergroup`やコードカバレッジの実測とは区別します。

### 使用した版

| 項目 | 条件 |
| --- | --- |
| 教材の起点 | [`aabb243ffcc5ae33b3bd06cc387a39840b5c3056`](https://github.com/kurochan001/lsi-verification-handbook/commit/aabb243ffcc5ae33b3bd06cc387a39840b5c3056)に、後述するテストベンチ2件の修正と実行ツールを追加 |
| kirimasim | [`d73d8922dfa20e19ccb9411adbe42a6d258bb49d`](https://github.com/kurochan001/kirimasim/commit/d73d8922dfa20e19ccb9411adbe42a6d258bb49d)、`0.0.0 (commit d73d8922dfa2)` |
| ビルド | 手元のdevビルド、CMake `Debug`、AppleClang `21.0.0.21000334`。配布release版の計測ではない |
| ホスト・Python | macOS 27.2、arm64、Python 3.13.15 |
| 比較対象 | Icarus Verilog 14.0開発版。kirimasimとは別の出力先で、同じ例・構成・smoke・seedを実行 |
| 設定 | 並列2、1コマンド60秒・1ジョブ900秒、kirimasim内蔵乱数seed 0、`--stop=error`、`--timescale=1ns/1ps` |

kirimasimのコミットは、確認時点の公開`main`とも一致しました。実行中に版が変わらないようバイナリーを出力先へ複製し、SHA-256を実行前後で確認します。今後の版で同じ結果になることや、性能の優劣を示すものではありません。

## 2. 実測結果

テストベンチ2件の修正後、**kirimasim・Icarusの両方で、80例・107構成のsmokeがすべてPASS**しました。追加したFIFO・AXI4・幅変換のnightlyも、両方で8構成すべてPASSしました。全80例のnightlyは今回実行していません（その後の実行は[結果のページ](results.ja.md)にあります）。

| 確認 | kirimasim | Icarus | 範囲 |
| --- | --- | --- | --- |
| 修正前のsmoke、時間単位を未指定 | 46／107 PASS | 107／107 PASS | 設定差による失敗を含む初回結果 |
| 時間単位を明示、テストベンチ修正前 | 105／107 PASS | 107／107 PASS | AXI4・幅変換が失敗 |
| 修正後の全対象smoke | **107／107 PASS** | **107／107 PASS** | 80例、登録された全構成、既存の各smoke計画 |
| 修正後の追加nightly | **8／8 PASS** | **8／8 PASS** | FIFOの6構成＋AXI4＋幅変換。各nightlyの3 seedを使用 |

全smokeでは、kirimasimのlowering（内部表現SIRへの変換）936回と実シミュレーション2,314回を記録しました。実シミュレーションは終了コード0が1,509回、予定した失敗として既存ランナーが判定した終了コード1が805回で、未実装・クラッシュ・タイムアウトによる異常終了は0件でした。これらはツール起動数であり、要求数や検証項目数へ合算しません。

両シミュレータのsmoke出力先を照合し、生成した入力・期待値・実行トレース等の`.txt`・`.hex`・`.mem`計3,609ファイルが同一であることを確認しました。2,314個のシミュレーションログでは、`COVER`・`COUNT`・`RESULT`・`CHECK_FAIL`の内容と出現回数が一致しています。16ログは`COVER`の出力順が異なり、`COVER`以外の検査マーカーの順序は一致しました。ログの完全一致や、全信号・全時刻の波形等価性を示す比較ではありません。

[機械可読の実測記録](results-20261103.json)に、構成別の結果、起動数、ソース760件とバイナリーのSHA-256、修正前の試行、追加確認の終了コード、証跡のハッシュを収録しています。生ログ・入力・波形等はGit管理外の`artifacts/kirimasim-20261103/`に保存しました。`final-smoke/`・`icarus-final/`が最終smoke、`selected-nightly/`・`icarus-nightly/`が追加nightlyで、修正前の`full-smoke/`・`full-smoke-timescale/`を上書きしていません。

記録内の`adapter_sha256`と`tools/run_kirimasim_examples.py`のハッシュは、実測時のアダプターの値です。2026-11-06のアダプター修正により、現行ファイルのハッシュとは一致しません。修正後も、同じバイナリーと下記の手順で全107構成のsmokeを1回再実行し、PASSと起動数・終了コードの内訳が上記と同じであることを確認しました。この再実行は並列4・Python 3.14で行い、Icarusとの出力照合と追加nightlyは再実行していません。その後の[全体レビュー](../../PROVENANCE.ja.md#repository-review-20261107)で刺激とテストベンチを増やしたため、起動数は変わりました。レビュー後に同じバイナリーで全107構成のsmokeを並列6で再実行した結果は、107／107 PASS、lowering 936回、実シミュレーション2,367回で、シミュレーションの終了コードは0が1,559回、1が808回です（lowering 936回を含む全起動では、0が2,495回です）。

### smokeを実行した80例

下表の構成数は統合ランナーが展開するジョブ数です。各ジョブ内でも、元の例が持つ追加構成・通常ケース・変異検出等を実行します。たとえば幅変換は1ジョブの内部で待ち0／2の2構成を扱います。

| 例 | ジョブ数 | kirimasim・Icarus |
| --- | --- | --- |
| [local-access-control](../../examples/local-access-control/README.ja.md) | 1 | PASS |
| [local-activation](../../examples/local-activation/README.ja.md) | 1 | PASS |
| [local-address-map](../../examples/local-address-map/README.ja.md) | 1 | PASS |
| [local-ahb](../../examples/local-ahb/README.ja.md) | 1 | PASS |
| [local-apb](../../examples/local-apb/README.ja.md) | 3 | PASS |
| [local-apb-irq](../../examples/local-apb-irq/README.ja.md) | 3 | PASS |
| [local-apb-irq-coverage](../../examples/local-apb-irq-coverage/README.ja.md) | 1 | PASS |
| [local-apb-timer](../../examples/local-apb-timer/README.ja.md) | 1 | PASS |
| [local-apb-uart](../../examples/local-apb-uart/README.ja.md) | 9 | PASS |
| [local-arbiter](../../examples/local-arbiter/README.ja.md) | 3 | PASS |
| [local-async-fifo](../../examples/local-async-fifo/README.ja.md) | 1 | PASS |
| [local-automotive-ecu](../../examples/local-automotive-ecu/README.ja.md) | 1 | PASS |
| [local-axi](../../examples/local-axi/README.ja.md) | 1 | PASS |
| [local-axi-reorder](../../examples/local-axi-reorder/README.ja.md) | 1 | PASS |
| [local-axi4](../../examples/local-axi4/README.ja.md) | 1 | PASS |
| [local-axis](../../examples/local-axis/README.ja.md) | 1 | PASS |
| [local-branch-predictor](../../examples/local-branch-predictor/README.ja.md) | 1 | PASS |
| [local-bus-bridge](../../examples/local-bus-bridge/README.ja.md) | 1 | PASS |
| [local-cache-coherence](../../examples/local-cache-coherence/README.ja.md) | 1 | PASS |
| [local-cache-dma](../../examples/local-cache-dma/README.ja.md) | 1 | PASS |
| [local-cdc-bridge](../../examples/local-cdc-bridge/README.ja.md) | 1 | PASS |
| [local-cdc-handshake](../../examples/local-cdc-handshake/README.ja.md) | 1 | PASS |
| [local-clock-reset](../../examples/local-clock-reset/README.ja.md) | 1 | PASS |
| [local-conv-window](../../examples/local-conv-window/README.ja.md) | 1 | PASS |
| [local-counter-snapshot](../../examples/local-counter-snapshot/README.ja.md) | 1 | PASS |
| [local-coverage-feedback](../../examples/local-coverage-feedback/README.ja.md) | 1 | PASS |
| [local-credit-link](../../examples/local-credit-link/README.ja.md) | 1 | PASS |
| [local-descriptor-dma](../../examples/local-descriptor-dma/README.ja.md) | 1 | PASS |
| [local-divider](../../examples/local-divider/README.ja.md) | 1 | PASS |
| [local-dma](../../examples/local-dma/README.ja.md) | 1 | PASS |
| [local-dma-ownership](../../examples/local-dma-ownership/README.ja.md) | 1 | PASS |
| [local-dram](../../examples/local-dram/README.ja.md) | 1 | PASS |
| [local-dsp](../../examples/local-dsp/README.ja.md) | 1 | PASS |
| [local-e2e-guard](../../examples/local-e2e-guard/README.ja.md) | 1 | PASS |
| [local-ecc](../../examples/local-ecc/README.ja.md) | 1 | PASS |
| [local-ecc-memory](../../examples/local-ecc-memory/README.ja.md) | 1 | PASS |
| [local-failure-reduction](../../examples/local-failure-reduction/README.ja.md) | 1 | PASS |
| [local-fdir](../../examples/local-fdir/README.ja.md) | 1 | PASS |
| [local-fifo](../../examples/local-fifo/README.ja.md) | 6 | PASS |
| [local-i2c](../../examples/local-i2c/README.ja.md) | 1 | PASS |
| [local-image-sobel](../../examples/local-image-sobel/README.ja.md) | 1 | PASS |
| [local-image-soc](../../examples/local-image-soc/README.ja.md) | 1 | PASS |
| [local-interconnect](../../examples/local-interconnect/README.ja.md) | 1 | PASS |
| [local-irq-cdc](../../examples/local-irq-cdc/README.ja.md) | 1 | PASS |
| [local-jtag-tap](../../examples/local-jtag-tap/README.ja.md) | 1 | PASS |
| [local-load-store](../../examples/local-load-store/README.ja.md) | 1 | PASS |
| [local-lockstep-monitor](../../examples/local-lockstep-monitor/README.ja.md) | 1 | PASS |
| [local-mbist](../../examples/local-mbist/README.ja.md) | 1 | PASS |
| [local-memory-order](../../examples/local-memory-order/README.ja.md) | 1 | PASS |
| [local-motion-control](../../examples/local-motion-control/README.ja.md) | 1 | PASS |
| [local-motion-io](../../examples/local-motion-io/README.ja.md) | 1 | PASS |
| [local-network-echo](../../examples/local-network-echo/README.ja.md) | 1 | PASS |
| [local-network-soc](../../examples/local-network-soc/README.ja.md) | 1 | PASS |
| [local-packet-crc](../../examples/local-packet-crc/README.ja.md) | 1 | PASS |
| [local-packet-switch](../../examples/local-packet-switch/README.ja.md) | 1 | PASS |
| [local-performance-monitor](../../examples/local-performance-monitor/README.ja.md) | 1 | PASS |
| [local-power](../../examples/local-power/README.ja.md) | 1 | PASS |
| [local-priority-irq](../../examples/local-priority-irq/README.ja.md) | 1 | PASS |
| [local-recovery](../../examples/local-recovery/README.ja.md) | 1 | PASS |
| [local-reduction](../../examples/local-reduction/README.ja.md) | 1 | PASS |
| [local-regression-report](../../examples/local-regression-report/README.ja.md) | 1 | PASS |
| [local-requantize](../../examples/local-requantize/README.ja.md) | 1 | PASS |
| [local-retry-link](../../examples/local-retry-link/README.ja.md) | 1 | PASS |
| [local-riscv-iss](../../examples/local-riscv-iss/README.ja.md) | 1 | PASS |
| [local-riscv-pmp](../../examples/local-riscv-pmp/README.ja.md) | 1 | PASS |
| [local-riscv-traps](../../examples/local-riscv-traps/README.ja.md) | 1 | PASS |
| [local-scan-atpg](../../examples/local-scan-atpg/README.ja.md) | 1 | PASS |
| [local-secure-lifecycle](../../examples/local-secure-lifecycle/README.ja.md) | 1 | PASS |
| [local-sha256](../../examples/local-sha256/README.ja.md) | 1 | PASS |
| [local-spi](../../examples/local-spi/README.ja.md) | 1 | PASS |
| [local-store-buffer](../../examples/local-store-buffer/README.ja.md) | 1 | PASS |
| [local-stream](../../examples/local-stream/README.ja.md) | 4 | PASS |
| [local-stream-dma](../../examples/local-stream-dma/README.ja.md) | 1 | PASS |
| [local-sv32](../../examples/local-sv32/README.ja.md) | 1 | PASS |
| [local-systolic-array](../../examples/local-systolic-array/README.ja.md) | 1 | PASS |
| [local-timer-watchdog](../../examples/local-timer-watchdog/README.ja.md) | 1 | PASS |
| [local-tlb](../../examples/local-tlb/README.ja.md) | 1 | PASS |
| [local-tmr](../../examples/local-tmr/README.ja.md) | 1 | PASS |
| [local-uart](../../examples/local-uart/README.ja.md) | 6 | PASS |
| [local-width-converter](../../examples/local-width-converter/README.ja.md) | 1 | PASS |

## 3. 既存ランナーとの接続

[`run_kirimasim_examples.py`](../../tools/run_kirimasim_examples.py)を追加しました。Icarusのコンパイル・実行用インターフェースを受け、実体としてkirimasimを起動します。DUT、入力生成、期待値、チェッカー、カバレッジの合格条件は共通です。2026-12-06からは、`uvm`スイートでUVM例のVerilator向けビルドも受けます（[UVMの例を実行する](#uvmの例を実行する)）。

```mermaid
flowchart TD
  accTitle: Icarus向けランナーからkirimasimを実行する経路
  accDescr: コンパイル要求はloweringの確認とソース実行手順の保存に置き換え、実行要求ではソースを再読込みして実際にシミュレーションします。最後に既存判定と異常終了の記録を照合します。
  R["既存ランナー：固定計画と入力生成"] --> C["コンパイル要求を受けるアダプター"]
  C --> L["kirimasim --dump-sir：loweringのみ"]
  L --> D["ソース・設定・ハッシュをJSONに保存"]
  D --> E["実行要求：kirimasimへ同じソースと入力を渡す"]
  E --> J["既存チェッカー・カバレッジ・JUnit判定"]
  E --> A["実際の終了コード・未実装・異常終了の監査"]
  J --> F["両方を満たしたジョブだけPASS"]
  A --> F
```

kirimasimは1段階でソースを処理・実行するため、次の違いを明示しています。[固定版のユーザーマニュアル](https://github.com/kurochan001/kirimasim/blob/d73d8922dfa20e19ccb9411adbe42a6d258bb49d/docs/USER_MANUAL.md)も参照してください。

| Icarus向けの操作 | このアダプターで行うこと |
| --- | --- |
| `iverilog -g2012 -s TOP -P... -o ...` | `--dump-sir`でloweringまで確認し、実行手順とハッシュをJSONへ保存する |
| トップのパラメータ指定 | 独立した`kirimasim_parameters`モジュールの`defparam`へ変換し、元のトップとこのモジュールの2つを明示選択する |
| `vvp ... +VECTORS=... +WAVE=...` | 保存したソースと設定を再読込みし、同じplusarg・作業ディレクトリでkirimasimを実行する |
| `iverilog -V`・`vvp -V` | 「kirimasim adapter」と実際のkirimasimの版を返す。Icarusで実行したとは表示しない |

保存する`.vvp`は**JSON形式の実行手順**で、Icarusのバイトコードではありません。`.sir`も実行可能モデルではなく、`--dump-sir`はシミュレーションを実行しません。実行時に元ソースから再処理するため、Icarusとの速度比較にもそのまま使えません。`tools.json`等の`iverilog`・`vvp`というキーは、既存ランナーの入口名として残ります。

パラメータは整数のトップパラメータだけに限定し、不明なオプションや重複指定は拒否します。ソースの書換え、SVAの無効化、期待値の変更、失敗ケースの恒久除外は行いません。テストベンチの修正は次節に明記します。

## 4. 実行で見つかった問題と修正

### 時間単位の省略

最初は、時間単位を省略したRTLと、`timescale`を持つテストベンチの組合せで`design element does not have a time scale defined`が発生しました。アダプターで`--timescale=1ns/1ps`を渡し、時間単位を省略した要素の既定値を指定しました。明示済みの`timescale`はそのままです。RTLファイルへ時間指定を一律追加したものではありません。

### AXI4：ファイル名の型

[`axi4_tb.sv`](../../examples/local-axi4/tb/axi4_tb.sv)は、ファイル名を`reg [2047:0]`へ保持し、`$dumpfile`・`$fopen`へ渡していました。Icarusでは動作していましたが、今回のkirimasimはpacked配列から`string`への暗黙変換を拒否しました。

ファイル名の宣言を`string vectors,wave;`へ変更しました。入力ファイル、波形出力先、回路への刺激、比較内容は同じです。

この拒否は、kirimasimのフロントエンドslangの既知の制限でした（[#74](https://github.com/kurochan001/kirimasim/issues/74)）。#74によれば元の書き方も規格で許されるので、テストベンチの誤りの修正ではなく、この制限を避けるための変更です。#74は2026-11-28に修正されました。2026-12-06には、kirimasim 0.5.0（`88ce928ca991`）が、`reg [2047:0]`のファイル名を`$dumpfile`・`$fopen`・`$value$plusargs`で受け付けました。テストベンチは、ここで使うどのシミュレーターも受け付ける`string`のままにしています。packed配列でファイル名を持つ例は、他にありません。

### 幅変換：テストベンチ内の同一エッジの競合

[`width_tb.sv`](../../examples/local-width-converter/tb/width_tb.sv)は、クロック立上りで`ticks=ticks+1`を実行し、そのカウンターから組合せの`ready`を作っていました。同じエッジでDUTと下位スレーブも`ready`を読むため、プロセスの実行順序に依存します。

修正前の通常回路では、kirimasimが最初の64ビット書込みの途中で`WIDTH_SUBDATA`を報告しました。保存した波形では、下位Wデータが二重に受け付けられ、上位32ビットを期待する時点に下位32ビットが残っていました。同じ入力のIcarus実行はPASSしており、シミュレータ間の差からテストベンチの競合を発見できました。

カウンターを`ticks<=ticks+1`へ変更し、同一エッジのサンプリング中はカウンター由来の`ready`を安定させました。DUTの状態機械、データ経路、期待値、15目標、4種類の変異と失敗ラベルは変更していません。修正前の失敗結果も、修正後の再実行とは別に保存しています。

### DMAとディスクリプターDMA：残っていた同じ競合

2026-11-07に上の修正を見直したところ、幅変換と同じ形の競合が2つのテストベンチに残っていました。[`dma_tb.sv`](../../examples/local-dma/tb/dma_tb.sv)の`cycles`と、[`descriptor_tb.sv`](../../examples/local-descriptor-dma/tb/descriptor_tb.sv)の`tick_count`、`fetches`です。クロック立上りのブロッキング代入で更新した値から、DUTとRAMが同じエッジで見る組合せ信号を作っていました。

kirimasimとIcarusのどちらでも合格し、両者の出力も一致していたので、これまでの実行では見つかりませんでした。一時コピーでDUTやRAMのクロックだけを連続代入で少し遅らせ、規格が許す実行順を作ると、kirimasimで次のように失敗します。

| 条件 | 修正前 | 修正後 |
| --- | --- | --- |
| `dma_tb.sv` | `DMA_PROTOCOL`、`DMA_TIMEOUT` | 合格 |
| `descriptor_tb.sv`の`tick_count` | `SG_TIMEOUT`、`SG_COPY_ADDRESS` | 合格 |
| `descriptor_tb.sv`の`fetches`（nightlyだけ） | `SG_FETCH`、`SG_TIMEOUT` | 合格 |

3つの変数をノンブロッキング代入へ変えました。テストベンチ側の問題で、kirimasimのバグではありません。Icarusはこの実験でもすべて合格しましたが、遅らせても実行順が変わっていない可能性があり、安全の根拠にはなりません。出力が一致しても、実行順の競合がないとは言えないということです。[確認の詳細](../../PROVENANCE.ja.md#testbench-race-fix-20261107)は由来にあります。

同じ形が増えないように、[`check_tb_races.py`](../../tools/check_tb_races.py)が全テストベンチをテキスト検索し、ツールのセルフテストの中で毎回確かめます。全数は保証しません。

### CORDIC：generateの中の定数の分岐（kirimasimの#144）

2026-11-21に加えた[CORDICの例](../../examples/local-cordic/README.ja.md)は、Kirimasim latest（`cd1bdfafc49e`）でビルドの段階で止まりました。反復の段は、generateのループの中で、genvarで選んだ配列の要素へ書く`always_ff`です。そのプロセスに、定数で偽になる`if`の分岐（意図的な誤実装を選ぶ条件）があると、kirimasimの内部の検査が「書込みの集合の外へ書いている」という内部エラーを出します。条件が変数の場合や、generateを使わずに同じプロセスを書き並べた場合は動きます。規格で許される書き方で、Icarus Verilog 14.0とVerilator 5.052は正しく動くので、最小例を作って最新の`main`で再現し、[#144](https://github.com/kurochan001/kirimasim/issues/144)として報告しました。この例のRTLは書き換えていません。同じ日に加えたほかのIcarusだけで動く11例は、手元でビルドした同じコミットのkirimasimで、11／11とも合格しました。2026-12-06にも、kirimasim 0.5.0（`88ce928ca991`）は同じエラーで止まりました。2026-12-05のKirimasim latestの実行でも、不合格はこの例だけでした。#144は2026-12-15に閉じられました。2026-12-26には、リリース版の0.7.3で、RTLを変えずにこの例が合格しました。

## 5. 再実行する

POSIX環境、Python 3.12以上、実行可能なkirimasimを別途用意します。全例用の[環境準備](../../tools/ENVIRONMENT.ja.md)はkirimasimのインストール・ビルドを行いません。この実測で使ったビルドが必要な場合は、上記コミットと[kirimasim側のビルド手順](https://github.com/kurochan001/kirimasim/blob/d73d8922dfa20e19ccb9411adbe42a6d258bb49d/README.md)を確認してください。

リポジトリのルートから、新しい出力先を指定します。

```sh
# FIFOの全6構成を実行する
python3 tools/run_kirimasim_examples.py \
  --kirimasim /path/to/kirimasim --example local-fifo \
  --out artifacts/kirimasim-fifo

# 条件に合う全登録例を、既存smoke計画で実行する（2026-11-03の実測では80例・107構成）
python3 tools/run_kirimasim_examples.py \
  --kirimasim /path/to/kirimasim --profile smoke --seed 17 --jobs 2 \
  --command-timeout 60 --job-timeout 900 \
  --out artifacts/kirimasim-smoke

# 同じ範囲をIcarusで比較するときの例：まず修正した2例
python3 tools/run_regression.py \
  --example local-axi4 --example local-width-converter \
  --profile smoke --seed 17 --jobs 2 --out artifacts/icarus-comparison
```

`--command-timeout`は、kirimasimの`--max-wall-time`へ整数秒に切り上げて渡す上限です。時間超過を`events/`へ記録できるよう、アダプターのプロセス監視はこれより5秒、既存ランナー側の上限は10秒長くしています。

`--example`は繰り返し指定でき、省略時は条件に合う全登録例を選びます。`--profile nightly`も渡せますが、nightlyを指定した実行の範囲と結果を別に確認してください。未対応のシミュレータ用オプションを黙って捨てたり、Icarusへ自動的に切り替えて合格させたりはしません。

| 出力 | 確認すること |
| --- | --- |
| 最上位`summary.json` | 既存ランナーとkirimasimの実行監査を合わせた合否、対象数、ソース変更の有無 |
| `manifest.json`・`adapter.json` | 実行コマンド、選んだ例、ソース・バイナリーのSHA-256、実際の版 |
| `events/*.json` | lowering／実行の実コマンドと作業ディレクトリ、終了コード、未実装・異常終了 |
| `campaign/` | 既存統合ランナーの計画・判定・JUnit・ソース照合 |
| `campaign/runs/` | 構成別ログ、入力列、波形、必要目標、誤実装の検出結果、JSONの実行手順、SIR |

既存ランナーがPASSでも、対応するkirimasimの実行記録が無い場合や、未実装・クラッシュ・タイムアウトがある場合は最上位でPASSにしません。異常終了を拒否するテスト、パラメータ変換、不明なオプションの拒否、保存後のソース・バイナリー変更の検出は[ツールのセルフテスト](../../tools/tests/test_kirimasim_examples.py)で確認します。

### GitHub Actionsで最新版を実行する

[Kirimasim latest](../../.github/workflows/kirimasim.yml)は、kirimasimの`main`の最新コミットをビルドし、その時点の登録表から同じ条件で選んだ全例（冒頭の計画）のsmokeを毎日実行します。[起動条件と失敗の切り分け](../../tools/CI.ja.md#kirimasimの最新版)はCIの説明にあります。この節の上にある記録は`d73d8922dfa2`の実測のままで、Actionsの結果では更新しません。各実行の結果はSummaryの表と14日間保存される証跡で確認します。記録した結果は[実行結果の一覧](results.ja.md)にあります。

## 6. 確認範囲の外側

残る50登録行は、Verilatorや外部モデル等を使うシミュレーション27行、`formal`タグ13行、集約9行、STA 1行です。必要ツールが異なるため、今回の80例の実行へ混ぜていません。集約の子として同じ回路を使う場合もありますが、親側の全工程を実行したとは扱いません。[公開DV環境の参照例13件](../method/open-source-dv-environments.ja.md)も、このローカル実行範囲とは別です。

代表的なSVA例とUVM例については、追加で`--dump-sir`までを試しました。以下は**シミュレーションの成功結果ではありません**。

| 追加確認 | 実際に確認した結果 |
| --- | --- |
| [`local-sva`](../../examples/local-sva/README.ja.md)の3 SystemVerilogソース | 終了コード2。`irq_checker.sv`の同時アサーションで`unsupported: statement 'ConcurrentAssertion'`。アサーションを無効化して実行してはいない |
| [`local-uvm`](../../examples/local-uvm/README.ja.md)＋UVM 2020.3.2、`UVM_NO_DPI` | macOSのビルドで終了コード2。`uvm_globals.svh:139`等で`expected subroutine port declaration`。この条件ではUVM例を実行できず、UVM全体の対応可否は推測しない |

SVAの追加確認は、次のように再現できます。`--dump-sir`の成功だけでも、アサーションの実行・検出力・カバレッジの確認にはなりません。

```sh
/path/to/kirimasim --dump-sir --top=sva_tb --timescale=1ns/1ps \
  examples/local-irq-cdc/rtl/irq_pending.sv \
  examples/local-sva/irq_checker.sv examples/local-sva/sva_tb.sv
```

UVMの確認は、[固定版ライブラリ](../../tools/uvm-source-sha256.json)を用意し、同じ条件で行いました。

```sh
UVM_HOME=/path/to/1800.2-2020.3.2
/path/to/kirimasim --dump-sir --top=top --timescale=1ns/1ps \
  -I"$UVM_HOME/src" -Iexamples/local-uvm/tb +define+UVM_NO_DPI \
  "$UVM_HOME/src/uvm_pkg.sv" examples/local-uvm/tb/apb_if.sv \
  examples/local-uvm/tb/uvm_apb_pkg.sv examples/local-apb/rtl/apb_regs.sv \
  examples/local-uvm/tb/top.sv
```

### kirimasimがUVMに対応したら

kirimasimがUVMを実行できるようになったので、このリポジトリのUVM例も実行しています。2027-01-01時点の状況は次のとおりです。結果はビルド環境で変わることがあります。

| ビルド | kirimasim | UVMライブラリの解析 | `local-uvm`のlowering |
| --- | --- | --- | --- |
| Linux、GCC 13.3.0、`dev`プリセット（[2026-12-27のKirimasim latest](https://github.com/kurochan001/lsi-verification-handbook/actions/runs/52090055658)） | [`f00035ac2970`](https://github.com/kurochan001/kirimasim/commit/f00035ac29703ea40c67773a59f5b98418d974e1)（0.7.4より後） | 通過 | 通過。例の実行もできる |
| macOS arm64、0.7.5のリリース（2027-01-01） | [`632a8c0b9fe9`](https://github.com/kurochan001/kirimasim/commit/632a8c0b9fe960bc36048a108d19cf69697161c0)（0.7.5） | 通過 | 通過。例の実行もできる |
| macOS arm64、0.7.4のリリース（2026-12-27） | [`52b90da9e71d`](https://github.com/kurochan001/kirimasim/commit/52b90da9e71d)（0.7.4） | 通過 | 通過。例の実行もできる |
| macOS、AppleClang 21、`release`プリセット（2026-12-06） | [`88ce928ca991`](https://github.com/kurochan001/kirimasim/commit/88ce928ca991c9c0e82a066a012fa4c34df3cf8c)（0.5.0） | 通過 | UVMの`src/reg/uvm_reg_map.svh:2058`で停止（メンバーに既定値を持つ構造体のキューが未対応） |

kirimasim自身のUVMの結果はAccellera UVM 2020.3.1で確かめたものですが、このリポジトリは1800.2-2020.3.2に固定しています。2020.3.2では、レジスター層の構造体`uvm_reg_bus_op`が`data`メンバーに既定値を与えていて（`src/reg/uvm_reg_item.svh`の`data=0`）、`uvm_reg_map`はこの構造体のキュー（`uvm_reg_bus_op accesses[$];`）を持ちます。2020.3.1にはこの既定値がありません。kirimasim 0.5.0は、メンバーに既定値を持つ構造体のコンテナに対応していなかったので、2020.3.2の`uvm_pkg`をimportする設計は、`import uvm_pkg::*;`と`run_test()`だけのトップも含めて、すべてこの行で止まりました。この構文への対応は[#203](https://github.com/kurochan001/kirimasim/issues/203)で依頼し、2026-12-12に閉じられました。今は、固定版のライブラリのloweringが最後まで通ります。その後、2026-12-27に、このライブラリで初めて例を実行しました（[結果](#uvmの例を実行する)）。経緯は[Issue 5](https://github.com/kurochan001/lsi-verification-handbook/issues/5)にあります。

Linuxのビルドは、最初は`uvm_apb_pkg.sv:69`で止まりました。これはこのリポジトリのテストベンチの問題でした。`bus2reg`の引数名が`item`で、UVMの元の宣言の`bus_item`と違っていました。仮想メソッドを上書きするときは引数名も同じにする必要があり（IEEE 1800の8.20）、kirimasimのバグではありません。Verilatorはこの違いを拒否しないので、それまで気づきませんでした。2026-11-07に引数名を直しました。

停止箇所は、kirimasimの機能が増えるにつれて先へ進んでいます。2026-11-07には、連想配列が未実装だったため、UVMの`local uvm_object m_extensions[uvm_object_wrapper];`（`src/base/uvm_policy.svh:51`）で止まりました。2026-12-05の0.4.1は、仮想インターフェース型のクラスのプロパティ（`src/base/uvm_resource.svh:60`）で止まりました。0.5.0は、上のレジスター層のキューで止まりました。次の順に進めます。

1. **開始の判断：** 表のとおり、Linuxでは条件を満たしました。Linuxのビルドで、上のUVMの確認コマンドが終了コード0になることを確かめます。[Kirimasim latest](../../tools/CI.ja.md#kirimasimの最新版)の各実行のSummaryの先頭に、UVMライブラリの解析と`local-uvm`のloweringの結果が出ます。選択した構成の合否には影響しません。macOSのビルドは[#110](https://github.com/kurochan001/kirimasim/issues/110)で止まっていましたが、2026-11-28に修正され、2026-12-06にはLinuxと同じ箇所まで進みました。
2. **実行の準備：** 2026-12-06に済みました。[アダプター](../../tools/run_kirimasim_examples.py)の`uvm`スイートがVerilatorの代わりを務めます。[UVMの例を実行する](#uvmの例を実行する)を参照してください。
3. **最初の例：** 2026-12-27に、固定版のライブラリで済みました。並行アサーション、`covergroup`、DPIを使っていない`local-uvm`は、すべての判定を通ります。
4. **対象の拡大：** 同じ実行で12例すべてを対象にし、0.7.4では9例が合格しました。残りの3例には、covergroupのbinの名前が必要です（#205）。kirimasimは、0.7.4より後のコミットで名前を書くようになり、Linuxの`f00035ac2970`と、macOSのリリース版0.7.5では、12例すべてが合格しました。2026-12-04に閉じた[#111](https://github.com/kurochan001/kirimasim/issues/111)で、クロック付きの`assert property`と`cover property`の最初の範囲が実装されました。
5. **判定：** 既存の計画と判定をそのまま使い、緩めません。

最初の2列は、各例のディレクトリーのソースを検索した結果です。「試行」の2列は、固定版の代わりにUVM 2020.3.1を使ったもので、下で説明します。**合格の記録ではありません。** 最後の列は、固定版のライブラリでの実行です（2026-12-27のmacOSの0.7.4とLinuxの`f00035ac2970`、2027-01-01のmacOSの0.7.5）。断りがなければ、結果はどれも同じです。

| 例 | 並行アサーション | `covergroup`またはDPI | 0.5.0での試行（2026-12-06） | 0.7.3での試行（2026-12-26） | 固定版のライブラリと0.7.4、`f00035ac2970`、0.7.5 |
| --- | --- | --- | --- | --- | --- |
| [`local-uvm`](../../examples/local-uvm/README.ja.md) | なし | なし | 13件の判定がすべて通過 | 13件の判定がすべて通過 | **13件の判定がすべて通過** |
| [`local-generated-ral`](../../examples/local-generated-ral/README.ja.md) | なし | なし | 15件の判定がすべて通過 | 15件の判定がすべて通過 | **15件の判定がすべて通過** |
| [`local-register-spec`](../../examples/local-register-spec/README.ja.md) | なし | なし | 17件の判定がすべて通過 | 17件の判定がすべて通過 | **17件の判定がすべて通過** |
| [`local-uvm-layering`](../../examples/local-uvm-layering/README.ja.md) | なし | なし | loweringで停止：`container receiver in an array class property`が未対応 | 11件の判定がすべて通過 | **11件の判定がすべて通過** |
| [`local-uvm-random`](../../examples/local-uvm-random/README.ja.md) | なし | あり | covergroupのbinの判定で停止。網羅ファイルにbinの名前が無い（[#205](https://github.com/kurochan001/kirimasim/issues/205)） | 同じ（#205） | `f00035ac2970`と0.7.5では**17件の判定がすべて通過**。0.7.4では11件が通過し、残りはcovergroupのbinの名前が必要（#205） |
| [`local-uvm-reg-sequences`](../../examples/local-uvm-reg-sequences/README.ja.md) | なし | あり | loweringで停止：`dependency observation or pattern formatting with class objects`が未対応 | `local-uvm-random`と同じく、covergroupのbinの判定で停止 | `f00035ac2970`と0.7.5では**26件の判定がすべて通過**。0.7.4では15件が通過し、残りはcovergroupのbinの名前が必要（#205） |
| [`local-uvm-hierarchy`](../../examples/local-uvm-hierarchy/README.ja.md) | あり | なし | 16件の判定がすべて通過 | 16件の判定がすべて通過 | **16件の判定がすべて通過** |
| [`local-uvm-multiclock`](../../examples/local-uvm-multiclock/README.ja.md) | あり | なし | loweringが内部エラーで終了（[#202](https://github.com/kurochan001/kirimasim/issues/202)） | 73件の判定がすべて通過（#202は2026-12-15に閉じられた） | **73件の判定がすべて通過** |
| [`local-uvm-outstanding`](../../examples/local-uvm-outstanding/README.ja.md) | あり | なし | loweringで停止：`runtime selection in a sampled operand`が未対応 | 14件の判定がすべて通過 | **14件の判定がすべて通過** |
| [`local-uvm-reactive`](../../examples/local-uvm-reactive/README.ja.md) | あり | なし | 20件の判定がすべて通過 | 20件の判定がすべて通過 | **20件の判定がすべて通過** |
| [`local-uvm-coordination`](../../examples/local-uvm-coordination/README.ja.md) | あり | あり | `local-uvm-random`と同じく、covergroupのbinの判定で停止 | 同じ | `f00035ac2970`と0.7.5では**19件の判定がすべて通過**。0.7.4では15件が通過し、残りはcovergroupのbinの名前が必要（#205） |
| [`local-uvm-migration`](../../examples/local-uvm-migration/README.ja.md) | あり | あり | 25件の判定がすべて通過 | 25件の判定がすべて通過（下の`top.sv`の修正後） | **active 27件、passive 25件の判定がすべて通過** |

2026-12-06まで、この表には[`local-mxfp4`](../../examples/local-mxfp4/README.ja.md)が載っていて、`local-uvm-layering`、`local-uvm-reactive`、`local-uvm-reg-sequences`が抜けていました。`local-mxfp4`は、取り込み元のUVM環境を取り込んでいないので、UVMライブラリを使いません。今の表は、UVMライブラリを受け取る登録例の一覧です。

どちらの試行でも、[kirimasim-uvm-tests](https://github.com/kurochan001/kirimasim-uvm-tests)のUVM 2020.3.1を作業用にコピーし、版の文字列だけを2020.3.2に変えました。ランナーがこの文字列を確かめるためです。`local-uvm-reactive`では、2020.3.2の規則も取り入れました。テストの終了処理中に親プロセスが終わったシーケンスは、`SEQPRTZMB`の警告を出さずに止める、という規則です。2020.3.1はここで警告し、ランナーは想定外の警告を不合格にします。`run_regression.py`は固定版のライブラリしか受け付けないので、ランナーはアダプターのコマンドを使って直接起動しました。2026-12-06の試行では、kirimasimの網羅ファイルについて[#204](https://github.com/kurochan001/kirimasim/issues/204)（クラスに埋め込んだcovergroupに名前が無い。2026-12-15に閉じられた）と#205が見つかりました。また、`local-uvm-migration`のランナーが、VCDのtimescaleをIcarusの書き方`1ps`でしか受け付けないことも分かりました。IEEE 1800-2023の21.7.2.1は数と単位を2つの字句として書き、kirimasimもそう書きます（`1 ps`）。ランナーは両方を受け付けるようにしました。1 psであることは今も求めます。

2026-12-26の試行では、Linux x86-64向けの0.7.3のリリース（`3776daf69ea6`）を使いました。12例のうち9例はすべての判定を通過し、残りの3例が止まるのは、ランナーがcovergroupのbinを読む所だけです。この試行で、Verilatorは受け付けるものの、より厳しい4値のシミュレータでは通らない箇所が、このリポジトリに2つ見つかりました。

- `local-uvm-migration`の`top.sv`は、`initial`ブロックの変数に、宣言の中で値を与えていました。この変数は静的なので、IEEE 1800-2023の6.21は`static`キーワードを求めています。kirimasim 0.7.3はエラーを出します。値は、宣言とは別の文で代入するようにしました。
- `local-uvm-reg-sequences`の参照モデルは、読み出しデータに不定のビットがあるログを拒否していました。メモリのワードは、最初の書き込みまで全ビットが不定で、その書き込みの間、バスにもそれが見えます。モデルは、書き込みのときはこれを無視し、読み出しのときは今までどおり拒否するようにしました。セルフテストが両方を確かめます。

2026-12-27の実行では、変更していない固定版のライブラリを`run_regression.py`経由で使ったので、合格を記録として扱えます。0.7.4では、試行で通った9例が、ここでも合格しました。残りの3例で不合格になった判定は、covergroupのbinを読むものと、その理由で不合格になった実行に依存するものだけです。元のシミュレーションは`RESULT PASS`で終わり、UVMのエラーはなく、誤りの検出を期待するケースはすべて合格しています。それでもランナーは、この3ジョブを不合格にします。計画は名前の付いた各binに当たることを求めていて、0.7.4の網羅ファイルではそれを示せないからです。その後のkirimasimのコミットは、binの名前も書きます。アダプターはその名前を読み、`f00035ac2970`では13ジョブすべてが[合格しました](results.ja.md#uvmの例)。2027-01-01には、名前を書く最初のリリースの0.7.5でも、同じ結果になりました。

#### UVMの例を実行する

`run_kirimasim_examples.py --suite uvm`は、Verilatorでビルドする登録済みのUVM例を選びます。smoke計画では12例・13ジョブです。icarusスイートの`iverilog`・`vvp`と並べて、kirimasimを動かす`verilator`コマンドを前に置きます。`run_regression.py`は、Verilatorのときと同じく、ライブラリを[固定版のソース一覧](../../tools/uvm-source-sha256.json)と照合します。`--rdl-python`は、PeakRDLでレジスターモデルを生成する`local-generated-ral`のために引き渡します。

```sh
python3 tools/run_kirimasim_examples.py --suite uvm \
  --kirimasim /path/to/kirimasim --uvm-home /path/to/1800.2-2020.3.2 \
  --rdl-python /path/to/python-with-peakrdl --out artifacts/kirimasim-uvm
```

| Verilatorへの操作 | このアダプターでの扱い |
| --- | --- |
| `verilator --binary`、またはC++のmainを付けた`--cc --exe --build` | `--dump-sir=1`でSIRを保存し、`V<top>`を残します。このスクリプトは、バイナリー・ソース・C++のmain・SIRをSHA-256で確かめてから、同じplusargと作業ディレクトリーで、SIRを`--load-sir`で実行します |
| `--timing`、`--trace`、`--assert`、`--coverage-user`、`-Wno-fatal`、`-j` | 何も引き渡しません。kirimasimは、遅延、`$dumpvars`、アサーション、cover文を常に実行し、警告では止まりません。`--coverage-user`は、`coverage.dat`を書くかどうかだけを決めます |
| `-I`、`+define+`、`--top-module`、`--timescale` | 引き渡します。`--timescale`が無いときは、Verilatorと同じく、`` `timescale ``の無いファイルを1ps/1psにします |
| 実行の終わり | C++のmainは`local-uvm-random`と`local-generated-ral`のハーネスだけを受け付けます。これらと同じく、`$finish`の前に事象が尽きると`V<top>`は終了コード2を返します。ハーネスが無いときは、Verilatorの`--binary`のmainと同じく、どちらでも0を返します。kirimasimが0で終わっても、結果ファイルが`$finish`か事象切れで終わったと示していなければ、`V<top>`はエラーを記録して2を返します |
| `local-uvm-random`のハーネスが`$finish`の後に書く`coverage.dat`と、`--coverage-user`を付けた`--binary`のビルドがどちらの終わり方でも書く`coverage.dat` | kirimasimの網羅ファイルから書きます。各`cover property`に、ラベル、ファイル、行、空でない成功の回数を書きます。クラスの中のcovergroupの単独のbinと、そのようなbinの交差が自動で作るbinには、固定版のVerilatorが書く名前と、全インスタンスを合わせたヒット数を書きます。これには、網羅ファイルにbinの名前を書くkirimasimが必要です（`160be534c875`以降。リリースでは0.7.5以降）。行は、coverpointかcrossの行です。配列の要素やdefaultのbinなど、ほかのbinは書かず、その数をコメント行に示します。空成功や`cover sequence`があると、エラーで実行を終えます |
| `verilator --version` | 「kirimasim adapter (verilator interface; not Verilator)」とkirimasimの版を返します |
| ほかのオプションとC++ファイル | 拒否します |

2026-12-06に、固定版のライブラリとmacOSのkirimasim `88ce928ca991`でuvmスイートを実行したところ、13ジョブ中0ジョブが合格でした。13件のビルドはすべて、上のレジスター層のキューでloweringが止まりました。`local-register-spec`と`local-uvm-migration`のIcarusを使う部分は、icarusスイートのコマンドで実行されました。#203が閉じられた後の2026-12-27に、macOS arm64向けの0.7.4のリリース（[`52b90da9e71d`](https://github.com/kurochan001/kirimasim/commit/52b90da9e71d)）を使い、シード17で実行したところ、13ジョブ中10ジョブが合格しました。loweringの起動は29回、シミュレータの起動は236回で、異常終了はありません。`local-uvm-random`、`local-uvm-reg-sequences`、`local-uvm-coordination`のジョブは、[#205](https://github.com/kurochan001/kirimasim/issues/205)のため不合格でした。同じ日に、binの名前を書くコミット[`f00035ac2970`](https://github.com/kurochan001/kirimasim/commit/f00035ac29703ea40c67773a59f5b98418d974e1)では、Linuxで13ジョブすべてが合格しました。起動の回数は同じで、異常終了はありません。2027-01-01には、macOS arm64向けの0.7.5のリリース（[`632a8c0b9fe9`](https://github.com/kurochan001/kirimasim/commit/632a8c0b9fe960bc36048a108d19cf69697161c0)）でも、13ジョブすべてが同じ起動の回数で合格しました。ジョブごとの結果は[実行結果](results.ja.md#uvmの例)にあります。`cdbb7a160bc7`から`f00035ac2970`の直前までのコミットは、CIの実行環境と同じGCC 13.3でビルドすると、UVMライブラリのlowering中に落ちることがあります（[記録](../../PROVENANCE.ja.md#kirimasim-uvm-linux-20261227)）。0.7.5はこの修正を含みます。Linuxでは、毎日の[Kirimasim latest](../../tools/CI.ja.md#kirimasimの最新版)が、最新のkirimasimでこのスイートを実行し、結果を報告します（合否には使いません）。アダプター自身の確認は[ツールのセルフテスト](../../tools/tests/test_kirimasim_examples.py)にあります。

### この結果の読み方

この結果を、ネイティブcovergroup／コードカバレッジ、フォーマルの再証明、cocotb・VPI、C++・DPI、SystemC、SPICE協調、上流DV環境の実行成功へ読み替えません。通常のCIと環境診断の既定ツールもIcarus／Verilatorのままです。
