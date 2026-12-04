# FPGAの実装と実機検証：iCEBreakerでALUの自己判定を行う

[English](README.md)

FPGAを対象に、RTLの機能確認から、実際のデバイス向け合成、配置配線、ビットストリーム生成、ボード上の判定までをつなぐ演習です。実機以外の工程は専用CIで自動化します。[FPGAの検証手順](../../docs/method/fpga-verification.ja.md)と併せて読みます。

既存の[合成できる自己判定テストベンチ](../local-synth-testbench/README.ja.md)を再利用します。64個の刺激をLFSRで生成し、ALUの応答をMISRで署名へ圧縮します。ボード用のトップではボタンのリセットとLEDを接続します。FPGAそのものを製品とする場合の検証と、ASIC試作での検証の両方へ応用できる最小の構成です。

**初版の確認範囲（2026-12-03）**：ボードの公開資料・ピン番号・既存のRTLのインターフェースを確認し、正常時の期待署名0xdca2と最後の応答を入れる前の0xe65cを計算しました。新規RTL・テストベンチのシミュレーション、合成、配置配線、ビットストリーム生成、実機の書込み・動作は未実行です。以下の値は期待値です。自動化後の実際の合否・測定値は[FPGA verificationの実行履歴](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/fpga.yml)で確認します。実機は未確認です。

## 自動実行（FPGA実機不要）

既存の[固定版OSS CAD Suite](../../tools/ENVIRONMENT.ja.md#oss-cad-suiteの固定版)（2026-10-31）を再利用します。GitHub Actionsではmainへのpush、PR、毎日日本時間03:43の予定、手動実行で[専用ワークフロー](../../.github/workflows/fpga.yml)を起動します。実機への書込みは行いません。

```sh
python3.13 tools/setup_oss_cad.py --out artifacts/toolchains/oss
python3.13 tools/run_fpga.py --oss-home artifacts/toolchains/oss/oss-cad-suite \
  --out artifacts/fpga-auto
```

導入済みの固定版を使う場合は1行目を省略できます。出力先は毎回新規に作ります。

| 自動判定 | 構成・合格条件 |
| --- | --- |
| RTLとマップ後機能シミュレーション | 正常と変異7でそれぞれ緑・赤の期待表示、リセット、再開、完了の保持を照合 |
| 検出力 | 変異7へ正常の期待値を与え、予定したLED不一致で非0終了することをRTLとマップ後で確認 |
| FPGA向け合成 | 2構成の合成・構造チェックが成功しネットリストが生成される |
| 配置配線 | 2構成×seed 1・17。JSONでCLKの12 MHz制約・達成周波数、LC使用と資源上限を照合。nextpnrは制約をピコ秒の整数で持ち、12 MHzを83,333 ps（12.00004768 MHz）として報告するので、制約は周期の差1 ps未満で照合する |
| ビットストリーム | 4構成でicepackが成功し、空でないファイルを生成。SHA-256を記録 |
| 証跡 | 固定ツール版と実行前後の内容、入力ハッシュ、26件の予定と完了、JSON・JUnitを照合 |

失敗・時間切れ・結果欠落を成功扱いしません。ActionsのArtifactsにはログ、合成・配置配線レポート、ネットリスト、4個のビットストリーム（生成できたもの）、summary.json、manifest.json、junit.xmlを14日間保存します。専用CIの成功とボードでの実測・全物理タイミングのサインオフは別です。

## 対象とファイル

| 項目 | 内容 |
| --- | --- |
| ボード | iCEBreakerメインボード（iCE40UP5K、SG48、12 MHz）。Bitsyや他のボードとは別 |
| [icebreaker_selftest.sv](icebreaker_selftest.sv) | リセットの解除を2段で同期化し、ALU自己判定を一度起動、結果をLEDへ表示 |
| [board_tb.sv](board_tb.sv) | ボードの4ピンだけを観測する自動判定。RTLとFPGA向け機能ネットリストで共用 |
| [icebreaker.pcf](icebreaker.pcf) | ピン制約と12 MHzのクロック制約 |
| 既存RTL | [ALU](../local-synth-testbench/rtl/alu_unit.sv)・[自己判定回路](../local-synth-testbench/rtl/selftest_harness.sv) |
| ツール | Icarus Verilog、Yosys、nextpnr-ice40、Project IceStorm（icepack、実機ではiceprog） |

ボードは[公式ハードウェア資料](https://docs.icebreaker-fpga.org/hardware/icebreaker/)と[IceStormのiCEBreaker用ピン情報](https://github.com/YosysHQ/icestorm/blob/main/examples/icebreaker/icebreaker.pcf)を参照してください。ボードの版とジャンパ設定が合うことを確認してから書き込みます。

## 1. 仕様と判定

| ID | 要求 | 観測・判定 |
| --- | --- | --- |
| FPGA-RST | ボタンを押すとリセット。安定した解除後に一度開始 | リセット中に両LEDが消灯し、解除後に判定へ進む。途中リセット後も再開できる |
| FPGA-PASS | 正しい回路の64応答の署名が0xdca2 | 緑のみ点灯。解除から68回目のクロックで判定し、次のリセットまで保持 |
| FPGA-FAIL | 最後の応答を取り込む前の署名と比較する変異を検出 | 赤のみ点灯（0xe65cは0xdca2と異なる）。両方消灯したままの停止は不合格 |
| FPGA-IMPL | 対象デバイスへ実装し、指定クロックの制約を満たす | 合成・配置配線成功、全ピンの割当て、12 MHzのタイミング合格とレポートレビュー |
| FPGA-BOARD | 指定したビットストリームで正常系・負例・再起動を確認 | ボードで緑／赤を区別し、版と実測結果を残す |

LEDはメインボード上のアクティブLowの2個です。電源やCDONEのLEDとは区別します。

| 状態 | LEDR_N | LEDG_N | 見え方 |
| --- | --- | --- | --- |
| リセット中・実行中 | 1 | 1 | 両方消灯 |
| 正常完了 | 1 | 0 | 緑のみ |
| 不合格完了 | 0 | 1 | 赤のみ |
| 不正な状態 | 0 | 0 | 両方点灯（不合格） |

リセットはボタンの非同期アサートとクロックに同期した解除を使います。電源投入後のリセット同期器の0初期値はiCE40の構成時初期化に依存します。ボタンのチャタリングを除去する回路は含まれません。手動の評価では安定して押下・解除し、チャタリングの扱いが要求される製品では別途検証します。RTLではメタスタビリティや物理的なリセットのタイミングを再現できません。

## 2. ボードを用意する前にRTLを検証する

POSIX環境でリポジトリのルートから実行します。出力ディレクトリは新規に作ります。最初に、既存の回路単体の期待値・変異・カバレッジを検証します。

```sh
python3 examples/local-synth-testbench/run.py --out artifacts/fpga-core-check
```

次に、ボード用トップを正常版（MUTATION=0）と変異版（MUTATION=7）でコンパイルし、外部ピンの判定を行います。変異7は既存回路の最終署名比較の誤りです。期待署名を故意に書き換えるのではなく、DUTの誤実装を確認します。

```sh
set -eu
ex=examples/manual-fpga-icebreaker
core=examples/local-synth-testbench/rtl
out=artifacts/fpga-rtl
mkdir "$out"
for m in 0 7; do
    expected=1
    if [ "$m" = 7 ]; then expected=0; fi
    iverilog -g2012 -s board_tb -Pboard_tb.MUTATION="$m" \
        -Pboard_tb.EXPECT_PASS="$expected" -o "$out/test-$m.vvp" \
        "$core/alu_unit.sv" "$core/selftest_harness.sv" \
        "$ex/icebreaker_selftest.sv" "$ex/board_tb.sv"
    vvp "$out/test-$m.vvp" > "$out/test-$m.log"
    grep -Fx "PASS FPGA_BOARD expected_pass=$expected" "$out/test-$m.log"
done
```

期待する結果は、正常版が緑を、変異版が赤を表示し、どちらのテストも予定した表示を観測して成功することです。変異版に正常版の期待値を与える負例ではテストベンチが非0終了することも確認します。単なるビルド失敗や時間切れは誤実装の検出に数えません。上のテストは完了後の保持・途中リセット・再起動も確認します。シミュレーションのクロック周期は機能確認用であり、ボードの実周波数の測定ではありません。

## 3. FPGA向け合成と機能ネットリストの確認

ネイティブYosys・nextpnr-ice40・IceStormを含む環境（例えば[OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build)）を準備します。既存の汎用ゲート合成とは異なり、synth_ice40でFPGAのLUTやFFなどにマップします。正常版・変異版を別々のディレクトリに作り、上のテストベンチでマップ後の機能も確認します。

```sh
set -eu
ex=examples/manual-fpga-icebreaker
core=examples/local-synth-testbench/rtl
out=artifacts/fpga-icebreaker
mkdir "$out"
yosys -V > "$out/yosys-version.txt"
nextpnr-ice40 --version > "$out/nextpnr-version.txt" 2>&1
cells="$(yosys-config --datdir)/ice40/cells_sim.v"
test -f "$cells"

for m in 0 7; do
    d="$out/mutation-$m"
    mkdir "$d"
    expected=1
    if [ "$m" = 7 ]; then expected=0; fi
    yosys -l "$d/synthesis.log" -p "
        read_verilog -sv $core/alu_unit.sv $core/selftest_harness.sv $ex/icebreaker_selftest.sv;
        chparam -set MUTATION $m icebreaker_selftest;
        synth_ice40 -top icebreaker_selftest -json $d/design.json;
        check -assert;
        stat;
        write_verilog -noattr $d/mapped.v
    "
    iverilog -g2012 -DMAPPED_NETLIST -s board_tb \
        -Pboard_tb.EXPECT_PASS="$expected" -o "$d/mapped.vvp" \
        "$cells" "$d/mapped.v" "$ex/board_tb.sv"
    vvp "$d/mapped.vvp" > "$d/mapped.log"
    grep -Fx "PASS FPGA_BOARD expected_pass=$expected" "$d/mapped.log"

    nextpnr-ice40 --up5k --package sg48 --freq 12 --seed 1 \
        --json "$d/design.json" --pcf "$ex/icebreaker.pcf" \
        --asc "$d/design.asc" --report "$d/implementation.json" \
        > "$d/implementation.log" 2>&1
    icepack "$d/design.asc" "$d/design.bin"
    test -s "$d/design.bin"
done
```

合成レポートで警告・マッピング・資源を確認し、配置配線のログとレポートで12 MHzの要求、最大周波数、ピン、資源、未解析の経路をレビューします。タイミング失敗を無視するオプションや未割当てピンを許容するオプションは使いません。nextpnrの解析だけで全I/Oのsetup・hold、リセットの解除、ボードの信号品質が保証されるわけではありません。この演習は外部同期インターフェースを持たず、機能ネットリストのシミュレーションはSDFを使った配置配線後の遅延シミュレーションではありません。

ビットストリームを生成できても実機で合格したとは扱いません。タイミングや実装資源の実測値は未取得です。

## 4. ボードで実際に検証する（任意）

ボードがある場合だけ実施します。接続するデバイスを確認し、既存のフラッシュ内容や必要な復旧方法を事前に確認してください。標準のiceprogによる書込みはオンボードSPIフラッシュの既存内容を変更します。別のボード・外部機器への書込みは行いません。

まず正常版を書き込みます。実機書込みは自動回帰には含めません。

```sh
iceprog artifacts/fpga-icebreaker/mutation-0/design.bin
```

| 操作 | 期待結果 |
| --- | --- |
| 起動後、ユーザーボタンを押して保持 | 両LED消灯 |
| ボタンを離す | 緑のみ点灯（約5.7マイクロ秒で判定するため、肉眼では途中の消灯を識別できない） |
| 再度押して離す | 同じ結果へ戻る |
| 電源を切り、再投入 | 正常にコンフィギュレーションされ、ボタン操作後に同じ結果になる |

続いて変異版を同じボードへ書き込み、同じ操作で赤のみ点灯することを確認します。

```sh
iceprog artifacts/fpga-icebreaker/mutation-7/design.bin
```

両版の結果が同じ、または両LED消灯のままなら合格にしません。クロック、ピン、リセット、ビットストリーム、自己判定回路を順に切り分けます。最後は意図した正常版へ戻し、その版での動作を再確認します。途中リセットのような数クロック単位の条件は上のシミュレーションで確認し、実機で必要なら外部刺激器と観測器を用意します。

## 5. 記録と未対応範囲

- RTLのコミットとツール一式の版、入力RTL・PCF、配置配線seed、正常版・変異版のネットリストとビットストリームのSHA-256を保存します。
- ログ・実装レポートを残し、実機を使った場合はボードの版・個体、環境、実行回数、LEDの観測結果を記録します。シミュレーション・実装・実機それぞれの未実行を区別します。
- 16ビット署名にはエイリアシングがあります。正常の緑LEDをすべてのALU入力・FPGA資源・タイミング・ボード機能の網羅と読み替えません。
- BRAM、DSP、PLL、外部メモリ、高速I/O、再構成の復旧などは本演習の対象外です。製品では対象のプリミティブとボード仕様に合わせて項目を追加します。

この例はボード専用の独立した自動回帰と手動実機演習です。既存の[共通回帰](../../tools/REGRESSION.ja.md)・共通lint・kirimasimの自動選択へは登録せず、登録件数・実行済み件数を増やしていません。ボード用ソースは共通のDUT用rtlディレクトリとは別に置いています。FPGAの実装ツールの役割とコマンド形式は[nextpnrの公式資料](https://github.com/YosysHQ/nextpnr)と[iCE40の制約形式](https://github.com/YosysHQ/nextpnr/blob/main/docs/ice40.md)を参照しています。
