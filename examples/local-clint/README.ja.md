# RISC-Vのタイマー割り込み（mtime・mtimecmp）と32ビットバスからの更新を検証する

[English](README.md)

RISC-Vの機械モードのタイマー割り込みは、64ビットの`mtime`が`mtimecmp`以上になると保留されます。32ビットのバスしかないCPUは、この64ビットのレジスタを上下2回のアクセスで読み書きします。その2回の間に桁上がりや比較が起きると、存在しなかった時刻を読んだり、意図しない割り込み（spurious interrupt）が一瞬立ったりします。この例は、SiFive CLINT互換の配置を持つ小さな回路で、ハードウェアの定義どおりの動作と、ソフトウェアの更新手順の良し悪しを分けて確かめる教材です。[RTL](rtl/clint.sv) ／ [期待値モデル](run.py) ／ [テストベンチ](tb/clint_tb.sv)

## 回路の契約

| オフセット | レジスタ | 動作 |
| --- | --- | --- |
| `0x0000＋4h` | MSIP（hart h） | ビット0だけを保持し、`msip[h]`へ出す。他のビットは0として読める |
| `0x4000＋8h`・`＋4` | MTIMECMP（hart h）の下位・上位 | 32ビットずつ読み書きする |
| `0xBFF8`・`0xBFFC` | MTIMEの下位・上位 | 32ビットずつ読み書きする。`tick`が1のサイクルに1だけ進む |

- `mtip[h]`は、現在の`mtime`と`mtimecmp[h]`を符号なしで比べ、`mtime >= mtimecmp[h]`の間だけ1です（レベル）。比較値を未来へ書き直すと下がります。
- APBは待ちなしです。アクセスフェーズで、範囲外の番地、4バイト境界に合わない番地、存在しないhartのレジスタは`PSLVERR`を返し、読出し値は0、書込みは無視します。
- MTIMEの片方の書込みと`tick`が同じサイクルなら、書込みを優先し、そのサイクルは進めません。書いていない半分も変えません。
- リセットで`mtime`と`msip`は0になります。`mtimecmp`は全ビット1にします。これは教材の選択で、[ACLINTの仕様](https://github.com/riscv/riscv-aclint/blob/v1.0-rc4/riscv-aclint.adoc)はリセット後のMTIMECMPを不定としています。実際のソフトウェアは、割り込みを許可する前にmtimecmpを書きます。

レジスタの配置は、ACLINTの仕様が後方互換を明記しているSiFive CLINTの配置です（MSWIとMTIMERを並べた形）。比較が符号なしであることと、RV32でmtimecmpを更新する手順は、RISC-V特権仕様の機械タイマーの節（20211203版では3.2.1節）によります。[RISC-V ISA Manual](https://docs.riscv.org/reference/isa/)

## 32ビットのアクセスで起きること

**読出し**：下位を読んでから上位を読む間に下位が桁上がりすると、`0x0_FFFF_FFFE`と`0x1_0000_0000`のどちらでもない`0x1_FFFF_FFFE`を組み立ててしまいます。上位・下位・上位の順に読み、上位が変わっていたら読み直す方法（非特権仕様のrdcycle／rdcyclehの例と同じ形）で、存在した値だけを返せます。

**比較値の更新**：下位、上位の順に書くと、途中の値`{古い上位, 新しい下位}`が現在の時刻より小さくなることがあります。古い値も新しい値も未来なのに、1サイクルだけ`mtip`が立ちます。特権仕様は、下位へ全ビット1を書いてから上位、最後に下位を書く3回の手順を示しています。途中の値が、古い値と新しい値の小さいほうより小さくならないためです。

```mermaid
sequenceDiagram
  accTitle: mtimecmpの更新手順と途中の値
  accDescr: mtimeが0x1_8000_0000、古い比較値が0x1_9000_0000、新しい比較値が0x2_0000_0000のとき、下位から書く2回の手順では途中の値0x1_0000_0000がmtimeより小さくmtipが立つ。全ビット1を先に書く3回の手順では、途中の値が常にmtimeより大きい。
  participant S as ソフトウェア
  participant C as mtimecmp
  participant I as mtip
  Note over S,I: mtime = 0x1_8000_0000
  S->>C: 2回の手順：下位に0を書く
  C->>I: 途中の値0x1_0000_0000 ≤ mtime → 1（spurious）
  S->>C: 上位に2を書く
  C->>I: 0x2_0000_0000 > mtime → 0
  S->>C: 3回の手順：下位に0xFFFF_FFFF、上位に2、下位に0
  C->>I: 途中の値はどれもmtimeより大きい → 0のまま
```

ハードウェアは、どちらの手順でも「その時点のレジスタで比べる」という定義どおりに動いています。spuriousの割り込みはソフトウェアの手順の問題です。それでも、ハードウェアの検証で手順の両方を流しておくと、途中の値を比べていること（遅延や保持の誤りがないこと）と、ドライバーが使う手順で割り込みが立たないことを、同じ実行で確かめられます。同じ種類の問題は、RV32のLinuxで`stimecmp`の更新が2回の書込みになる箇所でも、2026年1月に修正されています。[修正パッチ](https://lists.infradead.org/pipermail/linux-riscv/2026-January/082878.html)

## 期待値と判定

Pythonのモデルは、番地の解読、上下の半分の書換え、64ビットの加算と折返し、符号なしの比較を、RTLとは別に書いています。1行が1クロックで、APBの転送はセットアップとアクセスの2行です。テストベンチは、アクセスフェーズの終わりに`PRDATA`・`PSLVERR`を、クロックの後に`mtime`・`mtip`・`msip`を毎行比べます。

| 判定ラベル | 比べるもの |
| --- | --- |
| `CLINT_BUS` | 読出し値、エラー応答 |
| `CLINT_TIME` | `mtime`の値 |
| `CLINT_IRQ` | `mtip`・`msip` |

固定シナリオは、MSIPの上位ビット、範囲外・境界外・存在しないhart、tickと下位から上位への桁上がり、書込みとtickの競合、引き裂かれた読出しと読み直し、比較の等号・符号なし・即時の成立と解除、2回と3回の更新手順、2^64での折返し、転送途中のリセットを通ります。ランダムな操作は、現在の時刻や比較値の近くの値、0・全ビット1・最上位ビットだけの値を混ぜます。到達目標は、テストベンチがその行の比較に合格したときだけ、Pythonが行に付けた目標名を記録します。[要求カタログ](requirements.json)は6要求・19目標です。

## 意図的な誤実装

| 番号 | 誤実装 | 検出ラベル |
| --- | --- | --- |
| 1 | 比較を符号付きにする | `CLINT_IRQ`（リセット直後に全ビット1の比較値を−1として扱う） |
| 2 | 下位から上位への桁上がりがない | `CLINT_TIME` |
| 3 | 等号を含めない（`>`） | `CLINT_IRQ` |
| 4 | MSIPの全ビットを保持する | `CLINT_BUS` |

判定の順序は`CLINT_BUS`→`CLINT_TIME`→`CLINT_IRQ`で、どの変異も最初に食い違う行とラベルが決まっています。

## 実行

```sh
python3 examples/local-clint/run.py --out artifacts/clint-smoke
python3 examples/local-clint/run.py --profile nightly --out artifacts/clint-nightly
python3 -m unittest discover -s examples/local-clint/tests -v
```

構成は`h1`（hart 1つ）と`h2`（hart 2つ）です。smokeはランダム操作200回×1 seed、nightlyは1000回×3 seedを固定シナリオに加えます。共通ランナーの判定と証跡は[共通手順](../local-common/README.ja.md)のとおりです。

## 確認範囲

2026-11-29にPython 3.13.18とIcarus Verilog 14系（固定コミット`ca6b8d3`からの構築）で、両構成のsmoke（12実行、JUnit 14件）とnightly（16実行）が合格し、各構成で19/19目標に到達し、変異を両構成で計8/8検出しました。セルフテストは8件です。Verilator 5.052の共通lintでは、2構成とも警告0件です。

この例は、比較と更新の論理を扱います。`mtime`を別のクロック（常時動く低速のクロック）で数える回路のクロック乗せ換え、64ビットのバスからの一括アクセス、`mtip`がCPUのmip.MTIPへ届くまでの遅延、割り込みの受付、Sstcの`stimecmp`、ACLINTのSSWIは対象外です。割り込みを受けたコアの動作は[特権モードとPMPの例](../local-riscv-priv/README.ja.md)が、タイマーの線をテストベンチから与えて扱います。割り込みの検証全体の観点は[割り込みの検証手順](../../docs/method/interrupt-verification.ja.md)にあります。
