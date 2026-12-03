# Icarus Verilog 13.0・Verilator 5.052 と規格の差異

[English](simulator-differences.md)

本稿は kirimasim-tests で行った検証の記録です。結果とツールのバージョンは、本文に記載した日付時点のものです。パスやコマンド、CI の説明は当時の kirimasim-tests を前提としています。再現するときは [必要なファイルと配置](../../tools/README.ja.md#動作確認する場所と依存ファイル) を参照してください。

スイートの期待出力はIEEE 1800-2023に基づき、Icarus Verilog 13.0とVerilator 5.052で照合しています。根拠はREADMEの「期待出力の出典」を参照してください。以下に、いずれかの版が引用した規格節と異なる結果を返した事例、または規格上は違法な設計を受理した事例を、それを示すテストと併せて記録します。

機能自体が未対応で、コンパイル時にエラー、「sorry」、「unsupported」で停止する場合は、コンパイルできない既知の差異として別に扱います。2状態シミュレータであるVerilatorがx、z、ドライブ強度を扱えないことも、この一覧から除いています。違法な設計でも、構文未対応だけを理由に拒否された場合は同様です。そのエラーがテストで指定した行に出ればランナーは検出として数えますが、その版を`:oracle:`に載せなかった理由をテストのコメントに残しています。

ここに挙げる差異は、いずれも各プロジェクトへは未報告です。報告する前に、現在の開発版で再確認してください。[夜間実行レポート](https://github.com/kurochan001/kirimasim-tests/tree/results#readme) は両方の最新の `master` を実行します。既知の差異が開発版で解消した場合、Icarus Verilog では `NOW MATCHES` として、または新たに一致したテストとして表示されます。

新しいテストでこうした差異が見つかったら、この一覧に加え、そのテストのコメントにも記録してください。

## Icarus Verilog 13.0

### 実行結果

| 規格の節 | Icarus Verilog 13.0 での動作 | テスト |
| --- | --- | --- |
| 11.4.11 | 条件が x または z のとき、両オペランドの同じビットがともに z だと `?:` のそのビットが z になります。表 11-20 では x です。 | `gen/ch11/test_gen_xz_cond_07`, `_08` |
| 28.12.1, 28.12.4 | wand、wor、triand、triorのネットではドライバーの強度を無視して値を論理合成し、結果を常にstrongにします。規格では強いドライバーが優先し、強度が等しいドライバーだけが、その強度のまま論理合成されます。 | `:oracle: spec` を指定した 29 件の `gen/ch28/test_gen_strength_{wand,wor,triand,trior}_*` テスト |
| 30.4.4.1, 32.4.1 | 状態依存パスの条件がxまたはzのときに偽として扱います。規格上は真として扱い、SDFファイルのCONDエントリにも同じ規則が適用されます。 | `ch30/test_specify_condition_unknown_true`, `ch32/test_sdf_cond_unknown_true` |
| 28.14 | rcmosがstrongの駆動をstrongのまま伝えます。規格ではrtranやrtranifと同様にpullへ弱めます。 | `ch28/test_rcmos_reduction` |
| 29.7 | 順序回路 UDP のインスタンスに遅延を指定すると初期値の反映まで遅れ、その間は x が現れます。 | `ch29/test_udp_initial_value_not_delayed` |
| 24.3 | programのinitial手続きが終了した後も、そこからforkしたスレッドが動き続けます。規格ではprogramとともに終了します。 | `ch24/test_program_end_kills_descendants` |
| 24.5, 24.3.1 | programのスレッドと、そこから呼ぶmodule側のtaskを、Reactive領域ではなくmoduleのプロセスと同じActive領域で実行します。そのため、その時刻のノンブロッキング代入による更新前の変数を読み、再開した時刻にはmodule自身のプロセスより先に動きます。 | `ch24/test_program_calls_module_task` |
| 24.3.1 | program 内のプロセスには、同じタイムステップのノンブロッキング代入による更新前の値が見えます。Verilator 5.052 でも同じです。 | `ch24/test_program_reactive_sees_nba`, `ch24/test_program_stimulus_after_clock_edge` |
| 10.6.1, 4.9.2 | 手続き的連続代入 `assign` は右辺を一度しか評価せず、その後に右辺が変化しても変数は追従しません。この制限について警告が出ます。Verilator 5.052 でも同じです。 | `ch4/test_sched_procedural_assign_deassign` |
| 11.5.2, 7.4.5 | 2状態メモリの無効なアドレスを読むとxを返します。規格上の既定値は0です。 | `ch11/test_memory_invalid_address_2state` |
| 22.5.3 | `` `undefineall `` を認識せず、空のマクロとして扱うため、既存のマクロ定義が残ります。 | `ch22/test_undefineall` |
| 32.5 | SDF ファイルの INCREMENT で指定した遅延を絶対値として適用します。 | `ch32/test_sdf_increment_absolute` |
| 32.3 | DELAYFILE の TIMESCALE を無視し、遅延値を設計側の時間単位で読み取ります。 | `ch32/test_sdf_timescale` |
| 32.4.1 | COND エントリのあるモジュールパスには、specify ブロックで指定した遅延がそのまま残ります。 | `ch32/test_sdf_cond_iopath` |
| 32.4.3 | SDF ファイルの LABEL セクションを読み込みません。 | `ch32/test_sdf_label_specparam` |
| 32.9 | `$sdf_annotate` の最初の 2 引数だけを使用し、モジュールインスタンスを指定する引数を空にすると拒否します。 | `ch32/test_sdf_mtm_spec`, `ch32/test_sdf_scale_factors` |
| 33 | config 宣言をエラーを出さずに読み飛ばすため、指定した構成が設計に適用されません。 | `ch33/test_config_cell_use`, `ch33/test_config_cell_with_library`, `ch33/test_config_binding_nested`, `ch33/test_config_defparam_precedence`, `ch33/test_config_design_top`, `ch33/test_config_design_two_tops`, `ch33/test_config_instance_deep_path`, `ch33/test_config_instance_over_cell`, `ch33/test_config_instance_use`, `ch33/test_config_library_binding_format` |
| 31 | `$setup`、`$timeskew`、`$fullskew` などのタイミングチェックをエラーを出さずに読み飛ばすため、各 notifier の値は変化しません。 | `ch31/test_timing_timeskew_flags`、`ch31/test_timing_timeskew_remain_active`、`ch31/test_timing_fullskew_event_based`、`ch31/test_timing_notifier_x_and_z` のほか、`:oracle: spec` を指定した第 31 章のテスト、および `ch32/test_sdf_recrem_limits`、`ch32/test_sdf_timing_check_limits`、`ch32/test_sdf_separate_setup_hold`、`ch32/test_sdf_width_period_limits` |
| 36.10.1, 38.36.2 | 規格ではエラーになるコールバックを `vpi_register_cb` が拒否した後も、`vpi_chk_error` はエラーを報告しません。また、遅延 0 の cbAtStartOfSimTime を指定すると内部アサーションで停止します。 | `ch36/test_vpi_chk_error_callbacks`, `ch36/test_vpi_chk_error_status` |
| 37.42 | ユーザー定義システムタスクで、アプリケーションが読み出さない引数まで評価します。この引数を評価することは規格で認められていません。 | `ch36/test_vpi_systf_argument_on_demand` |
| 38.34 | `vpi_put_value`は3種類すべての遅延モードで予定済みのイベントをすべて残します。慣性遅延では保留中の該当イベントを取り消す必要があります。 | `ch38/test_vpi_put_value_delay_modes` |
| 38.36.1 | 名前付きイベントの値変化コールバックに、値を格納する構造体が渡されます。 | `ch38/test_vpi_value_change_event` |
| 36.8.1 | ユーザー定義システム関数は、コンパイル時に `.sft` ファイルで戻り値の型を指定する必要があります。型を指定しないと、手続きコードからの呼び出しは 32 ビットの結果として扱い、連続代入からの呼び出しはコンパイルできず、最初に real 型の結果が返った時点で停止します。 | `ch36/test_vpi_systf_function_types`, `ch36/test_vpi_systf_function_in_continuous_assign` |
| 9.6.1, 9.6.3 | 内部アサーションで停止します。 | `ch9/test_wait_fork_disable_fork` |
| 7.10.2.4, 7.10.2.5, 7.4.5 | int 型の空のキューに `pop_front()` または `pop_back()` を適用すると x が返り、代入先の int 変数にも x が格納されます。表 7-1 では 0 です。 | `ch7/test_queue_method_edges` |
| 20.17.2 | `$stacktrace` を関数として呼び出すと、コンパイラが内部アサーションで停止します。 | `ch20/test_stacktrace_function` |
| 37.3.5 | 添字の評価に副作用があるシステムタスク引数に`vpi_put_value`を使うと、規格違反を診断する前にシミュレータ内部のアサーションで停止します。 | `ch37/test_vpi_put_value_side_effect` |
| 30.7.4.2 | showcancelled宣言が効きません。負のパルスで出力が変化しませんが、規格ではxを出力します。 | `ch30/test_negative_pulse_cancelled` |
| 29.3.2 | 組合せUDPの出力をregとして宣言すると、該当する規格違反を診断せず、シミュレータ内部のアサーションで停止します。 | `ch29/test_illegal_udp_combinational_reg` |
| 6.21, 7.5 | 動的配列の要素を連続代入で駆動すると、該当する規格違反を診断せず、シミュレータ内部のアサーションで停止します。 | `ch6/test_illegal_dynamic_array_element_continuous` |
| 13.4.4 | 関数の fork-join_none が遅延を含むプロセスを生成すると、関数自身が遅延を含むものとして拒否します。生成されたプロセスには、タスクで使用可能な文を記述できます。 | `ch4/test_sched_fork_join_none_in_function` |
| 9.6.3 | タスク内の disable fork では、呼び出し元のプロセスがそのタスクを呼ぶ前に生成したプロセスが終了しません。 | `ch4/test_sched_disable_fork_in_called_task` |
| 21.2.1.3 | 関数呼び出しなどの式に`%h`を適用したとき、最上位桁が4ビット未満でその全ビットがxだと、大文字のXを表示します。期待値は小文字のxで、同じ値を変数から表示するとxになります。 | `gen/ch13/test_gen_wide_subroutine_w65_4state` |
| 7.4.5, 11.5.1 | `m[i][7:0] = v`のように、可変の添字で選んだパック配列要素の部分選択へ書き込むと、「Array index expressions must be constant here」と診断して拒否し、さらにシミュレータ内部のアサーションで停止します。 | 7 件の `gen/ch7/test_gen_wide_select_*_2state` テスト |
| 20.9 | `$countones` のチェック後、`$countbits` が内部アサーションで実行を停止します（終了コード 134）。 | `ch20/test_countones_bits` |
| 6.16.12, 6.16.9 | 負のintに`hextoa`を適用すると、負号と絶対値の数字列を出力します（32'hDEADBEEFなら`-21524111`）。符号を読まない`atohex`の逆変換として、値を表す16進数字列を出力する必要があります。 | `ch6/test_string_hextoa` |
| 21.2.1.2 | `%h` でフィールド幅を指定すると空白で埋めます（8'hab の `%4h` の出力は `[  ab]`）。10 進以外の表記では、先頭のゼロを常に表示します。 | `ch21/test_display_format` |
| 16.3 | 即時 cover 文の式が真でも、その成功時の文を実行しません。Verilator 5.052 でも同じです。 | `ch16/test_assert_immed_2` |
| 30.7.1 | `PATHPULSE$` を無視し、モジュールパスの遅延より幅が狭いパルスを抑止します。`PATHPULSE$` の reject 限界と error 限界に従えば通過するパルスや x になるパルスも抑止します。 | `ch30/test_specify_pulse_filtering`, `ch30/test_specify_pulsestyle_ondetect` |
| 36.3.2 | `$signed`または`$unsigned`として登録したVPIアプリケーションが組み込み関数を置き換えません。結果の幅もsizetfルーチンが指定した幅にならず、引数の幅のままです。 | `ch36/test_vpi_systf_override_signed_width` |
| 37.3.5 | 関数呼び出しや`k++`など、副作用を持つシステムタスク引数を`vpi_get_value`で読むたびに、タスク呼び出し時の値を返します。規格では読み出すたびに引数を評価し直し、副作用も起こります。 | `ch37/test_vpi_get_value_side_effects` |
| 37.20 | vpiMemoryとvpiMemoryWordの関係を辿ると、規格が定めるvpiRegArrayとvpiRegではなく、型vpiMemoryとvpiMemoryWordのオブジェクトを返します。各ワードのvpiIndexも配列の宣言範囲における添字にならず、0から数えた値になります。 | `ch37/test_vpi_memory_word_objects` |
| 38.3 | `vpi_compare_objects` は、`mem[j]` のように変数の添字で要素やビットを選ぶ引数と、その添字で選んだ要素やビットの組み合わせに対して 0 を返します。 | `ch38/test_vpi_compare_objects_variable_select` |
| 38.22 | `vpi_handle_multi(vpiInterModPath, ...)` に異なる階層のポートを渡すと、パスを挿入できないと報告して NULL を返します。 | `ch38/test_vpi_intermod_path_levels` |

### 受理された規格違反の設計

| 規格の節 | 設計 | テスト |
| --- | --- | --- |
| 10.6.1 | 変数の部分選択への手続き的な assign 文 | `ch10/test_sched_procedural_assign_part_select` |
| 9.2.2.2 to 9.2.2.4 | always_ff、always_comb、always_latch の変数に別のプロセスも書き込む設計。別プロセスが関数を介して書き込む場合も含みます | `ch9/test_illegal_always_ff_other_writer`, `ch9/test_illegal_always_comb_other_writer`, `ch9/test_illegal_always_latch_other_writer`, `ch9/test_illegal_always_ff_written_via_function` |
| 6.5 | 変数として宣言した入力ポートに、そのモジュール自身が代入する設計 | `ch6/test_illegal_input_port_variable_assigned` |
| 25.5 | インターフェースで宣言されていない信号を modport が指定する設計 | `ch25/test_illegal_modport_undeclared_name` |
| 8.10 | 非 static プロパティを読み取る static メソッド | `ch8/test_illegal_static_method_uses_property` |
| 13.4 | 関数内の fork-join または fork-join_any | `ch13/test_illegal_function_fork_join`, `ch13/test_illegal_function_fork_join_any` |
| 6.20.5 | 値の指定に specify パラメータを使ったパラメータ | `ch6/test_illegal_parameter_from_specparam` |
| 33.4.1.2, 33.4.1.4, 33.4.2 | 2 つの default liblist 句、ライブラリと liblist の両方を指定する cell 句、および別の config の階層内のインスタンスを指定する instance 句。config 宣言自体が読み飛ばされます | `ch33/test_illegal_config_two_default_liblists`, `ch33/test_illegal_config_cell_library_liblist`, `ch33/test_illegal_config_instance_inside_other_config` |
| 6.7.1 | ネット型のキーワードの直後に `reg` を置く宣言（`wire reg`） | `ch6/test_illegal_net_type_then_reg` |
| 23.10.4.2 | generate ブロックのエラボレーションが済むと、階層名が別のパラメータを指す defparam | `ch23/test_illegal_defparam_early_resolution` |
| 30.7.4.2 | モジュールパスを宣言した後、そのパスの出力を指定する showcancelled 宣言 | `ch30/test_illegal_showcancelled_after_path` |
| 24.3, 24.5 | program の変数を読むモジュール、および program のタスクを呼び出すモジュール | `ch24/test_illegal_program_signal_from_module`, `ch24/test_illegal_module_calls_program_task` |
| 12.8 | fork-join ブロック内から、それを囲むループを終了する break | `ch12/test_illegal_break_in_fork_to_outer_loop` |
| 29.3.4, 29.6 | 同じ入力に異なる出力を返す 2 行がある UDP テーブル、および 2 つの入力の遷移を同時に指定する行 | `ch29/test_illegal_udp_conflicting_entries`, `ch29/test_illegal_udp_two_transitions_in_entry` |
| 31.4.4, 31.4.5, 31.4.6 | 基準イベントにエッジ指定のない `$width` と `$period`、およびエッジ制御を指定した `$nochange`。タイミングチェック自体が読み飛ばされます | `ch31/test_illegal_width_reference_not_edge`, `ch31/test_illegal_period_reference_not_edge`, `ch31/test_illegal_nochange_edge_control` |

違法な設計を、その違反とは別の理由で拒否する場合もあります。refポートや関数のoutput引数が未対応であり、moduleのinterfaceポートに指定したmodportも構文解析できません。

## Verilator 5.052

### 実行結果

| 規格の節 | Verilator 5.052 での動作 | テスト |
| --- | --- | --- |
| 20.10 | `$error`で実行が停止します。規格ではエラーを報告した後も実行を続けます。ランナーは`+verilator+error+limit+1000000`を渡しており、この設定なら実行が続きます。 | `ch20/test_error_does_not_end_run`（そのオプションを省略） |
| 20.10, 9.2.3 | `$fatal` で実行を終了すると final 手続きが実行されません。 | `ch20/test_fatal_runs_final_procedures` |
| 4.4.2.3, 21.2.2, 21.2.3 | 時刻 0 で `$strobe` と `$monitor` が表示するのは、`#0` の後で行った書き込みやノンブロッキング代入による更新より前の値です。`$monitor` はインターフェースインスタンスの変数の変化も捉えません。 | 結果が一致しなかった 45 件の `gen/ch4/test_gen_sched_*_{strobe,monitor}_*` テスト、`ch4/test_sched_strobe_after_zero_delays_and_nba`、`ch4/test_sched_monitor_once_per_time_step` |
| 4.9.1, 4.4.2.3 | 2 回目の `#0` の後も、連続代入の更新前の値が見えます。 | `ch4/test_sched_contassign_zero_delay` |
| 9.2.2.2.2 | `always @*` は時刻 0 に実行され、呼び出し先の関数内でしか参照していない変数が変化しても起動します。 | `ch9/test_always_comb_vs_always_star` |
| 9.4.2 | 何も変化していないのに、イベント制御で待っているプロセスが時刻 0 に 1 回起動します。 | `ch9/test_event_nested_struct_member`, `ch12/test_foreach_index_shadows_outer`, `ch16/test_deferred_assertion_disable_inner_scope` |
| 24.3.1 | program 内のプロセスには、同じタイムステップのノンブロッキング代入による更新前の値が見えます。Icarus Verilog 13.0 でも同じです。 | `ch24/test_program_reactive_sees_nba`, `ch24/test_program_stimulus_after_clock_edge` |
| 24.7 | moduleのプロセスから`$exit`を呼ぶとシミュレーションが終了します。規格ではこの呼び出しを無視します。 | `ch24/test_exit_outside_program_ignored` |
| 24.7 | program内のtaskから`$exit`を呼ぶと、そのtaskから戻るだけでinitial手続きが続きます。規格ではそのprogramのinitial手続きがすべて終了します。 | `ch24/test_program_exit_in_task` |
| 24.7 | programからforkしたスレッドで`$exit`を呼ぶと、シミュレーション全体が終了します。規格上、終了するのはそのprogramのinitial手続きだけです。 | `ch24/test_program_exit_from_fork` |
| 16.4, 16.4.2, 16.4.4 | Observed deferred assertionのaction blockを、Reactive領域まで待たずにアサーションの位置ですぐ実行します。その結果、const ref引数はノンブロッキング代入による更新前の値を読み、flush pointやdisable文で報告を取り消すこともできません。 | `ch4/test_sched_deferred_action_arguments`, `ch16/test_deferred_assertion_forked_processes`, `ch16/test_deferred_assertion_disable_inner_scope` |
| 15.5.1 | `->>` でトリガーしたイベントを待っているプロセスが再開しません。 | `ch4/test_sched_nonblocking_event_trigger` |
| 26.3 | 別のpackageから同名の識別子をワイルドカードでインポートすると、明示的なインポートが優先しません。規格では明示的にインポートした名前が優先します。 | `ch26/test_package_explicit_import_hides_wildcard` |
| 8.11, 6.23 | static メソッド内の type(this) を拒否し、「Cannot use 'this' in a static method」と報告します。type(this) は、クラス内のどこで使っても、そのクラスの型を表します。 | `ch8/test_type_this` |
| 10.6.1, 4.9.2 | 手続き的連続代入 `assign` は、その後の右辺の変化に追従しません。Icarus Verilog 13.0 でも同じです。 | `ch4/test_sched_procedural_assign_deassign` |
| 11.5.2, 7.4.5 | 無効なメモリアドレスの上位ビットが切り捨てられ、別の要素が読み書きされます。 | `ch11/test_memory_invalid_address_2state` |
| 29.7, 29.8 | 遅延を指定した順序回路 UDP インスタンスの出力が、遅延時間を待たずに変化します。遅延値を 2 つ指定した場合はどちらも使わず、クロックのエッジで変化します。 | `ch29/test_udp_initial_value_not_delayed`, `ch29/test_udp_instance_rise_fall_delay` |
| 14.16 | ネットに接続したクロッキング出力を同期駆動しても、出力がネットに伝わりません。ここでは weak 強度の 1 に対して 0 を駆動する場合と、wand ネットを駆動する場合を試しています。 | `ch14/test_clocking_output_net_driver` |
| 33.4.1.1, 33.5.4 | design 文で 2 つのセルを指定する config で、他のどこからもインスタンス化されていない別のモジュールまでトップレベルモジュールとします。 | `ch33/test_config_design_two_tops` |
| 30 | specify ブロックのモジュールパス遅延をエラーを出さずに無視するため、出力がその分の遅延なしで変化します。 | `ch30/test_specify_path_rise_fall` など、`:oracle:` に `iverilog@13.0` と記録された第 30 章のテスト |
| 31 | タイミングチェックをエラーを出さずに読み飛ばすため、対応する notifier の値は変化しません。 | `ch31/test_timing_recrem_windows` などの `:oracle: spec` を指定した第 31 章のテストと、`ch32/test_sdf_recrem_limits`、`ch32/test_sdf_timing_check_limits`、`ch32/test_sdf_separate_setup_hold`、`ch32/test_sdf_width_period_limits` |
| 20.4.2 | `$printtimescale` は設計要素の名前を括弧を付けずに出力します。 | `ch20/test_printtimescale_other_module`, `ch3/test_timeunit_with_precision` |
| 21.2.3 | `$monitoron` は何も出力しません。 | `ch21/test_monitor_end_of_step` |
| 21.3.7 | エラーがないとき、`$ferror`が結果の文字列に「Undefined error: 0」を入れます。 | `ch21/test_file_fflush_ferror` |
| 21.3.5 | ファイル末尾を起点に`$fseek`を行うと、次の読み出しでEOFとなり、報告するファイル位置も誤っています。 | `ch21/test_file_seek_tell_rewind` |
| 35.5.6, H.7.4 | インポートした関数のshortreal引数と戻り値が、誤って0.0になります。 | `ch35/test_dpi_shortreal` |
| 18.5.12 | 制約にガード条件を設けても、null ハンドルの参照を防げません。 | `ch18/test_constraint_guard_null` |
| 18.6.3 | ランダム化に失敗しても post_randomize を呼び、`std::randomize` に渡した変数の値を変更します。 | `ch18/test_randomize_failure_keeps_values` |
| 8.26.5 | インターフェースクラスのハンドルから、別のインターフェースクラスのハンドルへのキャストに失敗します。 | `ch8/test_interface_class_cast` |
| 19.5, 19.5.7 | ビンの値をカバーポイントの型にキャストすると表現できなくなる値も、そのビンに残ります。また、サンプル値をカバーポイントの型に変換せずにビンと比較します。 | `ch19/test_cg_bins_value_resolution`, `ch19/test_cg_coverpoint_type_resolution` |
| 19.5.1 | ビン数の指定を無視し、値ごとに 1 つのビンを作ります。 | `ch19/test_cg_fixed_count_bins` |
| 19.5.3 | enum型のcoverpointで生成する自動ビンの数が正しくありません。 | `ch19/test_cg_enum_auto_bins` |
| 19.5.5, 19.5.6 | 除外値や違法値が自動ビンを含むビン内に残り、カウントされます。遷移ビンにも、除外または違法とした遷移を含むシーケンスが残ります。 | `ch19/test_cg_ignore_bins`, `ch19/test_cg_illegal_bins_removed`, `ch19/test_cg_auto_bins_illegal_ignore`, `ch19/test_cg_excluded_transitions` |
| 19.7 | `at_least` を無視し、ビンに 1 回ヒットしただけでカバー済みとします。 | `ch19/test_cg_at_least` |
| 19.6, 19.11 | クロスカバレッジと重みを付けたカバーグループのカバレッジを、重みの設定を無視して全ビンに占めるヒット済みビンの割合で計算します。 | `ch19/test_cg_cross_coverage`, `ch19/test_cg_item_weighted_average` |
| 19.8 | `stop()` の後もサンプリングを続け、`get_coverage` は両方の引数に 0 を設定します。 | `ch19/test_cg_start_stop_counts` |
| 11.3.1 | shortrealをrealとして扱います。そのため、shortrealオペランドを含みrealオペランドを含まない式の幅が、規格の32ビットではなく64ビットになります。 | `ch11/test_real_operand_result_types` |
| 7.10.3, 13.5.2 | キュー要素への参照が要素自体ではなく位置を追跡します。参照先の要素を削除した後にその参照を介して書くと、同じ位置に移動した別の要素が変わります。またキュー全体へ代入した後は、キューがすでに所有していないメモリを読みます。 | `ch7/test_queue_reference_persistence` |
| 16.9.1 | `x throughout y ##1 z`を`(x throughout y) ##1 z`と解釈します。規格では`##`がthroughoutより強く結合します。 | `ch16/test_sequence_operator_precedence` |
| 20.4.1 | 引数を省いた`$timeprecision`が、対象の設計要素の時間精度ではなく、シミュレーション全体の時間精度を返します。 | `ch20/test_timeunit_timeprecision_functions` |
| 20.7 | 動的な次元の後に置かれた固定サイズの次元の `$size` が 0 になります。 | `ch20/test_array_query_fixed_dimensions` |
| 21.2.1.6 | `%p`がintメンバーを`'h`付きの16進数として表示し、enumメンバーも名前ではなく数値として表示します。 | `ch21/test_format_p_struct` |
| 28.3.3, 28.10 | 遅延を指定した pullup で内部エラーとなり、停止します。そのエラーが pullup の行を指すため、ランナーはテストが要求する拒否と判定します。`:oracle:` に `verilator@5.052` は載りません。 | `ch28/test_illegal_pullup_delay` |
| 6.6.3 | wand、wor、triand、triorのネットが、全ドライバーのANDまたはORを取らず、いずれか1個のドライバーの値を取ります（`1 & 0`は1、`0 \| 1`は0）。 | `ch6/test_net_wand`, `ch6/test_net_wor`, `ch6/test_net_triand`, `ch6/test_net_trior`, `ch6/test_edge_wor_wand`, `ch6/test_net_resolution`, `ch6/test_net_types_resolution` |
| 20.5 | `$shortrealtobits` は 0（0.0001 ではそれとは異なるビット列）、`$bitstoshortreal` は 0.0 を返します。 | `ch20/test_shortreal_ieee754`, `ch20/test_system_shortrealtobits`, `ch20/test_system_bitstoshortreal`, `ch20/test_real_bits_simple`, `ch20/test_real_literal_type`, `ch20/test_realtobits_bitstoreal`, `ch20/test_realtobits_corner_cases`, `ch20/test_math_special_values`, `ch20/test_type_conversion` |
| 20.8.2, 6.12 | 数学関数に定義域外の値を渡したときの NaN や `$bitstoreal` が返す NaN は、表示上は nan ですが、自分自身との比較で等しいと判定されます（`v != v` が偽）。real は C の double に対応し、その NaN は自分自身を含むどの値とも等しくありません。 | `ch20/test_math_special_values`, `ch20/test_math_advanced`, `ch20/test_math_hyperbolic_special_values`, `ch20/test_system_functions_edge`, `ch20/test_realtobits_bitstoreal` |
| 4.4.2.3, 4.5 | `#0` の直後には、その前の書き込みで起動された連続代入や always_comb ブロックの値がまだ更新されていません。規格では、Active 領域が空になってからプロセスが再開します。 | `ch4/test_delta_cycle`, `ch4/test_ieee1800_2023_delta_convergence`, `ch9/test_always_comb_cascade_propagation` |
| 9.2.2.2, 4.4.2.3 | `a = 1; b = 2; #0; a = 3; b = 4; #1` の後、`a + b` の always_comb は値 3 のままです。`#0` より後の書き込みでは起動しません。 | `ch9/test_sensitivity_edge_cases` |
| 9.4.2.2 | `always @*` ブロック内で変数（カウンタ）を読み、同じ変数に書き込むと、DIDNOTCONVERGE で実行が停止します。自身への書き込みはブロックが待機に戻る前に起きるので、それだけでは再び起動しません。 | `ch9/test_implicit_event` |
| 21.3.4.3 | `$sscanf`はフィールド幅を無視し、`%4d%4d`では`12345678`をすべて最初の変数に読み込みます。また`%d`はアンダースコアで読み取りを止めますが、規格ではこれも数値の一部として読みます。 | `ch21/test_scanf_comprehensive`, `ch21/test_numeric_edge_cases` |
| 6.16.9 | `atoi`は符号を読み取り、先頭の空白を飛ばすため、`"-9876"`が-9876、`"   42"`が42になります。規格では文字列の先頭から数字とアンダースコアだけを読み取るため、どちらも0になります。 | `ch6/test_string_atoi`, `ch6/test_string_atoi_2` |
| 5.7.1 | 幅を指定しない 2147483648 以上の 10 進数を、絶対値の表現に必要なビット数だけで符号付き値として解釈するため、負になります。`1000000000000` は -99511627776 になり、値 2147483648 の longint と `2147483648` は等しくないと判定されます。 | `ch6/test_int_types_edge_cases`, `ch11/test_ieee1800_2023_arithmetic_edge` |
| 11.6.1, 11.6.2 | int に対する `INT_MIN / -1` は 0 になります。商 2147483648 を 32 ビットに切り詰めた値は -2147483648 です。 | `ch11/test_ieee1800_2023_arithmetic_edge` |
| 29.6 | クロックの立ち上がりで出力を反転させるテーブルを持つ順序回路 UDP（初期値 0 の T フリップフロップ）で、立ち上がり後も出力が 0 のままです。 | `ch29/test_udp_seq` |
| 21.2.1.1 | `%E` と `%G` の出力は小文字の `e` になります。real の書式は C に従うため、規格上の出力は `E` です。 | `ch21/test_format_advanced`, `ch21/test_format_float` |
| 16.3 | 即時 cover 文の式が真でも、その成功時の文を実行しません。Icarus Verilog 13.0 でも同じです。 | `ch16/test_assert_immed_2` |
| 15.4.9 | 型パラメータを省略して宣言した mailbox を「Class parameter type without default value」として拒否します。規格上、この宣言は型を限定しない mailbox を表します。 | `ch15/test_mailbox_typeless_try_type_check` |
| 16.4.3, 9.2.2.2.1 | 手続きコードの外にある遅延アサーションでアクションブロックが変数に書き込むと、DIDNOTCONVERGE で停止します。アクション内の式は感度リストに加わらないのに、その書き込みでアサーションが再び起動します。 | `ch16/test_static_deferred_assertion_always_comb` |
| 16.12.7, 16.9.8 | `a ##[1:3] b \|=> c`は、前件のマッチのうち1つに続いて後件が成り立てば合格します。`first_match`を指定した場合も同様です。規格ではすべてのマッチの後で後件が成り立つ必要があり、`first_match`の場合は最初のマッチの後が対象です。 | `ch16/test_first_match_antecedent` |
| 16.12.14 | kが評価を中断したときに`not (accept_on (k) ...)`が合格します。中断でオペランドが真になるため、規格上はその否定が偽になり、不合格です。 | `ch16/test_property_abort_nesting` |
| 18.5.13.1 | 外部定義した制約ブロック内のsoft制約の優先順位が、プロトタイプの並び順ではなく、制約ブロックの定義順で決まります。 | `ch18/test_soft_priority_layers` |
| 18.5.13.2 | `disable soft x` は優先順位が低い soft 制約をすべて削除します。x を参照しない制約まで削除します。 | `ch18/test_disable_soft_direct_reference` |
| 18.5.8, 18.11 | 引数を指定した `randomize()` は、引数に挙げていない rand ハンドルが指すオブジェクトまでランダム化し、それらの制約も適用します。 | `ch18/test_global_constraints_nested_inactive` |
| 18.5.7.1, 18.4 | `randomize() with { q.size() == 3; }`では`q[0]`を3にしますが、`q`のサイズが元のままです。規格ではサイズも3になる必要があります。 | `ch18/test_foreach_dynamic_multidim_constraint` |
| 18.11.1 | ランダム変数のないオブジェクトで`randomize()`を呼ぶと、制約が成り立たない場合も1を返します。この場合の規格上の戻り値は0です。 | `ch18/test_randomize_checker_state_only` |
| 18.16 | randcase の実行ごとに、選択肢の重み式を 2 回評価します。規格で許される評価は各式につき最大 1 回です。 | `ch18/test_randcase_weight_precision` |
| 35.6.1.1, H.7.6 | 非パック配列を逆向きの添字範囲の仮引数へ渡すと（`int up[0:3]`から`int a[3:0]`へ）、実引数の並びのままCに届き、C側の要素0が`up[0]`になります。規格では実引数から仮引数へ左から右に位置を対応させて代入するため、C側の要素0は`a[0]`、すなわち`up[3]`です。 | `ch35/test_dpi_wysiwyg_formal_types` |
| 35.5.3 | インポートを起点とする呼び出しの途中でエクスポートしたサブルーチンを呼ぶと、復帰後もエクスポート側で設定したスコープが残ります。規格では、その呼び出しの直前のスコープに戻ります。 | `ch35/test_dpi_context_call_chain` |
| 38.6, 37.17 | int、byte、longint変数の`vpiType`がすべてvpiLogicVarになり、対応するvpiIntVar、vpiByteVar、vpiLongIntVarを返しません。real変数のvpiScalarは1になります。vpiTimeUnitとvpiTimePrecisionも、各moduleとシミュレーションで定めた時間単位・時間精度と異なる値を返します。 | `ch38/test_vpi_get_property_values` |
| 38.35 | 2 次元配列に対して `vpi_put_value_array` を実行すると、別の要素の値を異なる順序で書き出します。 | `ch38/test_vpi_put_value_array_order` |
| 38.36.1 | 値変化コールバックの`s_cb_data`で渡される時刻が、現在のシミュレーション時刻ではなく0になります。 | `ch38/test_vpi_release_handle_keeps_object` |

### 受理された規格違反の設計

| 規格の節 | 設計 | テスト |
| --- | --- | --- |
| 10.6.1 | 変数の部分選択への手続き的な assign 文 | `ch10/test_sched_procedural_assign_part_select` |
| 9.2.2.2 to 9.2.2.4 | always_ff、always_comb、always_latch の変数に別のプロセスも書き込む設計。MULTIDRIVEN の警告だけが出ます | `ch9/test_illegal_always_ff_other_writer`, `ch9/test_illegal_always_comb_other_writer`, `ch9/test_illegal_always_latch_other_writer`, `ch9/test_illegal_always_ff_written_via_function` |
| 9.2.2.4 | 遅延または 2 つ目のイベント制御を含む always_ff | `ch9/test_illegal_always_ff_delay`, `ch9/test_illegal_always_ff_two_event_controls` |
| 6.6.2 | 2 つのドライバを持つ uwire ネット | `ch6/test_illegal_uwire_two_drivers` |
| 6.5 | 同じ変数の重なるビット範囲への複数の連続代入、および出力ポートが駆動する変数に別の場所からも代入する設計 | `ch6/test_illegal_overlapping_continuous_assigns`, `ch6/test_illegal_output_port_variable_also_assigned` |
| 26.3 | 2 つのワイルドカード import がともに提供する名前への参照 | `ch26/test_illegal_wildcard_import_conflict` |
| 13.5.2 | static タスクまたは static 関数の ref 引数 | `ch13/test_illegal_ref_in_static_task`, `ch13/test_illegal_ref_in_static_function` |
| 13.4 | 連続代入から出力引数を持つ関数を呼び出す設計 | `ch13/test_illegal_function_in_continuous_assign_output` |
| 30.4.1, 30.4.5 | 出力ポートから始まるモジュールパス、入力ポートで終わるモジュールパス、または幅の異なるベクトル間の並列パス | `ch30/test_illegal_specify_path_from_output`, `ch30/test_illegal_specify_path_to_input`, `ch30/test_illegal_specify_parallel_width_mismatch` |
| 33.4.1.2, 33.4.1.4 | 2 つの default liblist 句、およびライブラリと liblist を両方指定する cell 句 | `ch33/test_illegal_config_two_default_liblists`, `ch33/test_illegal_config_cell_library_liblist` |
| 6.7.1 | ネット型のキーワードの直後に `reg` を置く宣言（`wire reg`） | `ch6/test_illegal_net_type_then_reg` |
| 6.22.2, 6.22.3 | 別々の宣言で定義された 2 つの無名の非パック構造体型は等価ではありません。その異なる型の変数間での代入 | `ch6/test_illegal_anonymous_struct_not_equivalent` |
| 23.10.4.2 | generate ブロックのエラボレーションが済むと、階層名が別のパラメータを指す defparam | `ch23/test_illegal_defparam_early_resolution` |
| 8.26.4 | 型パラメータを implements で指定するクラス、またはインターフェースクラスの前方 typedef 宣言 | `ch8/test_illegal_class_implements_type_parameter`, `ch8/test_illegal_implements_forward_typedef` |
| 8.26.6.2 | 2 つのインターフェースクラスから同名の typedef を継承し、自身ではその名前を宣言しないインターフェースクラス | `ch8/test_illegal_interface_class_typedef_conflict` |
| 16.12.22 | `\|=>` の前件が、決してマッチしないシーケンスである設計 | `ch16/test_illegal_nonoverlapping_antecedent_no_match` |
| 20.7.1 | 次元番号がキューの次元を指している `$size` | `ch20/test_illegal_array_query_variable_dimension` |
| 20.10.1 | エラボレーション時の `$error` を USERERROR の警告として報告します。ランナーが指定する `-Wno-fatal` を使うとシミュレーションが開始されます | `ch20/test_illegal_elaboration_error_task` |
| 25.6, 30.7.4.2 | ref ポートをモジュールパスの端点に使う設計、およびパス宣言の後に置いた showcancelled 宣言。specify ブロック自体が無視されます | `ch25/test_illegal_specify_ref_port_terminal`, `ch30/test_illegal_showcancelled_after_path` |
| 28.3.4 | インスタンス名のないゲートインスタンス配列 | `ch28/test_illegal_unnamed_gate_array` |
| 3.14.2.2 | モジュールの他の要素の後に置いた timeunit 宣言、および最初と異なる値を指定する 2 回目の timeunit 宣言 | `ch3/test_illegal_timeunit_after_item`, `ch3/test_illegal_timeunit_mismatch` |
| 17.5, 17.7.1 | チェッカー内の通常の always 手続き、always_ff 内のブロッキング代入、initial 手続き内のチェッカー変数への代入。また、モジュールから階層名を使ってチェッカー変数に代入する設計 | `ch17/test_illegal_checker_plain_always`, `ch17/test_illegal_checker_always_ff_blocking`, `ch17/test_illegal_checker_variable_initial_assignment`, `ch17/test_illegal_checker_variable_hierarchical_write` |
| 18.5.9 | rand として宣言されていないプロパティを指定する solve-before 制約 | `ch18/test_illegal_solve_before_state_variable` |
| 24.3, 24.5 | program の変数を読むモジュール、および program のタスクを呼び出すモジュール | `ch24/test_illegal_program_signal_from_module`, `ch24/test_illegal_module_calls_program_task` |
| 29.3.1, 29.3.4, 29.7 | ベクトル入力を持つ UDP、同一入力に異なる出力を返す 2 行を持つ UDP テーブル、および UDP の initial 文に記述した遅延 | `ch29/test_illegal_udp_vector_port`, `ch29/test_illegal_udp_conflicting_entries`, `ch29/test_illegal_udp_initial_delay` |
| 31.4.4, 31.4.5, 31.4.6 | 基準イベントにエッジ指定のない `$width` と `$period`、notifier を指定し閾値を省略した `$width`、およびエッジ制御を指定した `$nochange`。specify ブロック自体が無視されます | `ch31/test_illegal_width_reference_not_edge`, `ch31/test_illegal_period_reference_not_edge`, `ch31/test_illegal_width_notifier_without_threshold`, `ch31/test_illegal_nochange_edge_control` |
| 33.4 | パッケージ名を別のパッケージに結び付ける cell 句 | `ch33/test_illegal_config_package_binding` |
| 7.4.1 | real として定義した型へのパック次元の指定 | `ch7/test_illegal_packed_array_of_real` |
| 9.2.2.2.2, 9.2.2.3 | always_comb 内の遅延、イベント制御、fork-join、および always_latch 内の遅延 | `ch9/test_illegal_always_comb_delay`, `ch9/test_illegal_always_comb_event_control`, `ch9/test_illegal_always_comb_fork_join`, `ch9/test_illegal_always_latch_delay` |
| 8.19 | 初期値を持つクラス定数にコンストラクタで代入する設計、およびインスタンス定数を static として宣言する設計 | `ch8/test_illegal_global_constant_assigned_in_constructor`, `ch8/test_illegal_static_instance_constant` |
| 6.19 | 基底型よりも幅が狭いサイズ付きリテラルを値に指定した列挙子 | `ch6/test_illegal_enum_sized_literal_width` |
| 12.8 | fork-join ブロック内から、それを囲むループを終了する break | `ch12/test_illegal_break_in_fork_to_outer_loop` |
| 26.3 | ワイルドカード import を介して既に可視になった名前のローカル宣言 | `ch26/test_illegal_local_declaration_after_import` |
| 8.20 | :final を付けて宣言した純粋仮想メソッド | `ch8/test_illegal_final_pure_virtual` |
| 35.5.1.3, 35.5.4 | pure として宣言した import タスク | `ch35/test_illegal_dpi_pure_import_task` |

## 2026-10-22 の検証項目の掘り下げで追加したケース

これらのケースは、それまで直接その節を引用するテストが1本だけだった箇所を補うものです。期待結果は各リリース版で実行する前に導出しました。未対応の構文はソースのコメントに記載し、独立した裏付けには数えていません。現在確認できる差異を以下に示します。

- Icarus 13.0 では、キューの最後の要素を取り出しても、キューサイズの変化を待つプロセスが再開しません（7.10.2.7）。[test_queue_size_wait_after_pop](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch7/test_queue_size_wait_after_pop.sv)。
- Icarus 13.0 は型を明示したコンストラクタで派生クラスのオブジェクトを生成しますが、基底クラスのハンドルを介した呼び出しでは基底クラスの仮想メソッドを実行します（8.8、8.20）。[test_typed_constructor_into_base_handle](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch8/test_typed_constructor_into_base_handle.sv)。
- Icarus 13.0 では `undefineall` の後もソースで定義したマクロが残ります（22.5.3）。[test_undefineall_clears_nested_macro_expansion](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch22/test_undefineall_clears_nested_macro_expansion.sv)。
- Icarus 13.0 は、引数を取らない `$stacktrace` に値引数を渡す呼び出しを受理します（20.17.2）。[test_illegal_stacktrace_argument](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch20/test_illegal_stacktrace_argument.sv)。
- 両リリースとも、program の入力に応じてモジュール側で行う NBA 更新が完了する前に、その program の連続代入による出力が伝播します（24.3.2）。[test_program_output_after_module_nba_chain](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch24/test_program_output_after_module_nba_chain.sv)。
- Verilator 5.052 は、連想配列の符号付きキーを 0 をまたいで並べるときに符号なし値として扱います（7.8.4）。[test_assoc_signed_boundary_order](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch7/test_assoc_signed_boundary_order.sv)。
- Verilator 5.052 は real 型のメンバーを含む型を連想配列のキーとして受理します（7.8.5）。[test_illegal_assoc_real_member_key](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch7/test_illegal_assoc_real_member_key.sv)。
- 5.052では、内側の文字列連結を1個の文字列要素として保持せず、キューの2要素に展開します（10.10.3、該当例は[test_unpacked_concat_typed_array_and_string_item](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch10/test_unpacked_concat_typed_array_and_string_item.sv)）。
- Verilator 5.052 では、クラス外のメソッド定義で規格が認めるとおりデフォルト値を省略すると、プロトタイプで指定したデフォルト値が失われます（8.24）。[test_extern_method_scoped_return_type](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch8/test_extern_method_scoped_return_type.sv)。
- Verilator 5.052 は、複数種類のイベントを感度条件に持つプロセスを、後の 4 回の入力変化に加え時刻 0 にも実行します（9.4.2.1、6.8）。[test_event_or_mixed_comma_forms](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch9/test_event_or_mixed_comma_forms.sv)。
- Verilator 5.052 は、実引数が定数である仮引数をチェッカー内のカバーグループから参照する記述を受理します（17.6）。[test_illegal_checker_covergroup_constant_actual](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch17/test_illegal_checker_covergroup_constant_actual.sv)。
- Verilator 5.052 では、1 文字を押し戻した後にシークした位置が期待と異なり、I/O 操作が成功した後もエラー文字列が消えません（21.3.5、21.3.7）。[test_fseek_cancels_ungetc_and_clears_error](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch21/test_fseek_cancels_ungetc_and_clears_error.sv)。
- Verilator 5.052 は、NBA 更新後にアサーションの成功時アクションで現在値を参照しても、サンプリング時の値を出力します（4.4.2.5、16.5.1）。[test_preponed_sample_observed_before_action](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch4/test_preponed_sample_observed_before_action.sv)。
- Icarus 13.0 では LABEL をアノテーションできません。Verilator 5.052 は SDF アノテーションを無視するため、追加した依存ラベル式とパルスの境界条件も反映しません（32.4.3、32.7）。[test_sdf_label_recomputes_delay_expression](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch32/test_sdf_label_recomputes_delay_expression.sv)、[test_sdf_pulse_limit_near_delay_boundary](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/tests/ch32/test_sdf_pulse_limit_near_delay_boundary.sv)。

## 2026-10-23 の式に関するレビュー後に追加したケース

- IEEE 11.7、6.24.1、20.7。Icarus 13.0は、`ch11/test_signed_system_cast_shape_and_value`と`ch6/test_size_cast_intermediate_context`でキャスト式に対する配列問い合わせをコンパイルするとセグメンテーション違反で停止します。固定サイズの整数型式への問い合わせは合法です。Verilator 5.052では両テストとも期待結果に一致しました。
- IEEE 11.3.5。Icarus 13.0は`ch11/test_short_circuit_suppresses_fatal_operand`で、評価してはならないオペランドを評価して`$fatal`を実行します。選択されたオペランドだけを評価すれば、関数呼び出し・副作用・実行時エラーはいずれも起きません。Verilator 5.052は5回の呼び出しをすべて省き、期待出力に一致しました。
- IEEE 11.3.1、6.12。`ch11/test_shortreal_result_and_condition_types`で、Icarus 13.0は演算式の幅を1と報告します。期待値はshortrealで32、realを含む式で64です。Verilator 5.052はshortrealをrealに拡張するため、shortreal演算と分岐でも幅を64と報告します。期待出力には規格が定める32ビットのshortrealを採用し、どちらの版もこのテストのoracleには登録していません。

新しい `ch11/test_real_boolean_results_without_shortreal` は、real オペランドに対する論理演算、関係演算、inside の結果が 1 ビットになることだけを調べます。shortreal のサポートを必要とせず、Verilator 5.052 で期待値と一致します。Icarus 13.0 は未対応の `inside` を拒否するため、コンパイル失敗を実行成功の根拠にはできません。

## 2026-10-23 の連想配列のレビュー後に追加したケース

追加テストの期待値は IEEE 1800-2023 に基づきます。初期化シード 1 と 73 で、Verilator 5.052（2026-09-05、vUNKNOWN-built20260905）は 15 件中 8 件で一致しました。次の 7 件では差異が残り、いずれも実行成功には数えていません。

- IEEE 7.9.3–7.9.7。`ch7/test_assoc_method_expression_types`は`exists()`に対して`logic[31:0]`、first/last/next/prevに対して`integer`を報告します。規格では各メソッド式が`int`になります。別の`ch7/test_assoc_count_expression_types`ではnum/sizeの型と個数が期待どおりでした。
- IEEE 7.9.6。`ch7/test_assoc_traversal_gaps_and_preserved_keys`で、存在するキー10と30の間にある未登録キー20から`next()`を呼ぶと、ステータス0を返し、キーは20のままです。正しくはステータス1を返し、キーを30に更新します。
- IEEE 7.8.7。`ch7/test_assoc_ref_allocates_before_callee_write` では連想配列の要素を実引数に渡すと「Function/task ref argument is not of allowed type」で拒否されます。このテストが観測するのは、呼び出し先で読み書きする前に要素が確保されるかどうかです。呼び出しがサポートされず失敗した結果からは、確保の有無は分かりません。
- IEEE 7.8.4。`ch7/test_assoc_signed_and_unsigned_key_order`では符号付き8ビットのキーを走査すると、-128より先に0が現れます。符号付きの正しい順序は-128、-1、0です。
- IEEE 7.8.4。`ch7/test_assoc_integral_index_cast_context`は`4'hf + 4'h1`をキー0として評価します。8ビットの添字へキャストする文脈ではキー16になります。
- IEEE 7.8.6、表7-1。`ch7/test_assoc_missing_read_reports_diagnostic`で存在しない`integer`要素を読むと、`xxxxxxxx`ではなく、初期化済みの既知のビットパターンを返します（seed 1では`f7df13e4`など）。この出力の違いだけでは、別に調べるべき警告の有無までは判定できません。
- IEEE 7.8.6。`ch7/test_assoc_invalid_write_reports_diagnostic`はXを含むキーへの書き込みで2番目の要素を作ります。規格では警告を出して書き込みを無視するため、元の1要素だけが残ります。

Icarus Verilog 13.0 安定版（v13_0-dirty）では、連想配列または非パック構造体が未対応のため 15 件すべてでコンパイルに失敗しました。この結果は既知の差異として記録し、合格には数えていません。

入力、意図的な誤実装を使った確認、実行結果のスナップショット、カバレッジの変化は [テスト追加報告](https://github.com/kurochan001/kirimasim-tests/blob/0da4f2fc/docs/associative-gap-tests-20261023.md) を参照してください。最初の 15 件の実行と、その後にワイルドカードや件数の扱いを見直した 1 件ずつの実行は、別個のスナップショットです。各回で成功した部分を寄せ集めて 1 回の結果にすることはありません。

## 2026-10-23 のヘッダーと VPI モデルのテストで追加したケース

規定の C ヘッダー（附属書 I、K、L、M）を対象とする追加テストでは、シミュレーターが提供するヘッダーの定数、型、インクルードガード、宣言を各附属書と比較します。次のヘッダーでは定義が規格と異なります。

- IEEE H.10.1.2、I.3。Verilator 5.052 の svdpi.h は `SV_MASK(N)` を unsigned int の `~(0xffffffffU << (N))` と定義します。規格では int の `~(-1 << (N))` です。設定される下位ビットは同じです。`ch35/test_svdpi_h_sv_mask` ではマクロの文字列と型のチェックがともに 0 となり、`:oracle:` にはシミュレーター名が載りません。

上記と同じ基準で、次の未対応機能は差異一覧に含めません。Icarus Verilog 13.0 の vpi_user.h と sv_vpi_user.h は、K.2 と M.2 の定数 855 個のうち 218 個を定義し、その値はすべて附属書と一致します。両節の宣言の大半がないため、定数のテストでは出力行が欠け、宣言のテストはコンパイルできません。どちらのリリースも vpi_compatibility.h を提供していません。Verilator の vpi_user.h では、そのヘッダーをインクルードする行がコメントアウトされています。そのため 6 件の `ch36/test_vpi_compatibility_h_*` テストではルーチン名が対応付けられません。第 37 節の VPI テスト 24 件（同日に追加した `ch37/test_vpi_*`）では、Icarus Verilog 13.0 のヘッダーにない定数と、Verilator 5.052 が呼び出せない vpi_register_systf で登録したシステムタスクを使います。1 件は Icarus Verilog 13.0 で一致し、残りの扱いは `:oracle: spec` です。

## 2026-10-24 の予約語テストで追加したケース

`generators/keywords.py` が生成するテストでは、各予約語について、その語を予約している版の `begin_keywords` 領域で変数名として宣言します。両リリースとも、496 件のうち 493 件を該当の宣言行で拒否します。

- IEEE 5.6、附属書 B、22.14.7。`begin_keywords "1800-2023"` と `begin_keywords "1800-2009"` では `global` は予約語ですが、Verilator 5.052 は変数名として受理します。`gen/ch5/test_gen_kw_2023_global`、`gen/ch22/test_gen_kw_1800_2009_global`。
- IEEE 5.6、22.14.2。`begin_keywords "1364-1995"` では `ifnone` は予約語ですが、Verilator 5.052 は変数名として受理します。`gen/ch22/test_gen_kw_1364_1995_ifnone`。
- IEEE 22.14。Icarus Verilog 13.0 は版を示す文字列 "1800-2017" と "1800-2023" を認識せず、これらを無視すると出力して既定の予約語集合を使い続けます。22.14 は両方を規格の有効な版として挙げ、未知の版はエラーと定めています。既定の集合に附属書 B の予約語がすべて含まれるため、248 件の `gen/ch5/test_gen_kw_2023_*` テストの結果自体は一致します。

<a id="cases-added-by-the-2026-10-24-gap-tests"></a>

## 2026-10-24 に未検証の要求を対象に追加したケース

未検証の要求に追加したテスト（[実行結果の報告](gap-tests-20261024.ja.md) を参照）で見つかった差異を示します。テスト作成者の記録を独立したレビュー担当者が確認しました。前述の基準に従い、リリースが拒否する構文や未対応の機能、ツール内部の障害、ヘッダーにない定数、未実装の VPI 関係、Verilator の 2 状態値による差異はここには含みません。

### Icarus Verilog 13.0 の実行結果

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 6.16（表 6-9） | `string s_b = "b"` を指定した `s_b < "ab"` は 1 になり、`s_b > "ab"` も 1 になります。 | `ch6/test_string_comparison_operators_and_literals` |
| 6.11.3, 6.8 | `integer unsigned u = '1;` は `%0d` で -1 を表示します。integer の unsigned 指定が無視されています。 | `ch6/test_integer_types_state_and_signing` |
| 6.12, 6.13 | `1.0 + 2.0 ** -30` で初期化した shortreal は倍精度の値を保持するため、1.0 と等しくないと判定されます。一方、その値に対する `$shortrealtobits` の結果は 3f800000 です。 | `ch6/test_shortreal_ieee754_single` |
| 6.10, 23.2.2.1, 22.8 | `` `default_nettype wand `` の下で、ポート宣言だけの非 ANSI 形式ポート（`output [3:0] y;`）の暗黙ネットが wire になります。2 つの駆動値 1101 と 0110 を解決した結果は x1xx です。連続代入、ポート接続、ゲート端子から生じる暗黙ネットは wand になり、`ch6/test_implicit_net_scope_and_lookup` は一致します。 | `ch6/test_implicit_port_expression_nets` |
| 6.16.10 | 文字列配列の各要素に `s[i].atoreal()` を適用すると、どの要素（`"2.5e3xyz"`、`"3.75"` など）についても 0.0 が返ります。空の要素は空白として表示されます。 | `ch6/test_string_atoreal_scan_rules` |
| 6.19, 6.24.1 | `bit [4:0]`型のenumで、列挙値の式`4'hf + 4'h1`をオペランドの4ビット幅で評価します（Q=0、R=1）。規格では5ビットの基底型へキャストする文脈で評価します（Q=16、R=17）。 | `ch6/test_enum_encoding_cast_to_base` |
| 6.16, 6.20 | `parameter string S`をNUL文字を含むリテラル（`"\0"`）で初期化すると、NUL文字が残ります。`S.len()`は7になりますが、規格どおりNUL文字を取り除いた文字列の長さは3です。 | `ch6/test_param_literal_initializers_follow_type` |
| 7.3.1, 6.11.2 | 4状態メンバーを持つパックunionから2状態メンバー`bit [7:0] b2`を読むと、格納済みのx/zビットがそのまま返ります（`b2=1x0z10x1`、`$isunknown(m.b2)=1`、`b2+1=xxxxxxxx`）。規格どおり0に変換した結果は`10001001`、0、`10001010`です。b2の初回の読み出しも、`00000000`ではなく`xxxxxxxx`になります。 | `ch7/test_packed_union_mixed_two_four_state` |
| 7.4.4 | `typedef tri_t row_t [0:3]; row_t tab [0:1];` では typedef に由来する非パック次元が最も外側になり、`$size(tab,1)=4`、`$size(tab,2)=2`、`tab[1][2]` は範囲外、部分配列への代入 `one_row = tab[1]` はエラーになります。規格では typedef の次元が宣言側の次元より内側で変化するため、tab は [0:1][0:3] です。 | `ch7/test_multidim_typedef_stages_and_shared_declaration` |
| 7.10.1 | 変数で境界を指定したキューのスライス `q[a:b]` は、どの境界の組み合わせでもキュー全体（`size=5: 10 20 30 40 50`）を返します。 | `ch7/test_queue_slice_bounds_clip_and_empty` |
| 11.4.7, 11.3.5 | `->` の第 1 オペランドが偽でも第 2 オペランドを評価し、`lhs(1'b0) -> rhs(1'b0)` が rhs を呼びます（`nr=1`）。`&&` と `->` では、第 1 オペランドが論理的に偽なら、第 2 オペランドを評価してはなりません。 | `ch11/test_logical_operands_evaluated_once_and_unknown_left` |
| 11.4.1, 11.4.10 | `int arr[4]` の要素が -16 のとき、`arr[k] >>>= 2` は上位をゼロで埋めて 1073741820 を返します。一方、int 変数に対する `x >>>= 2` と `arr[1] = arr[1] >>> 2` は -4 です。複合代入はその二項演算を使ったブロッキング代入と同じ意味で、符号付きオペランドの >>> は上位を符号ビットで埋めます。 | `ch11/test_compound_assignment_index_evaluated_once` |
| 11.5.1 | 2 状態の `bit [7:0] b` から範囲外の添字（`b[i8]`、i8 = 8）または x の添字でビットを読むと x になります。全体が範囲外の `q4 = b[i9 +: 4]` では、2 状態の `bit [3:0] q4` に x が残ります（`xxxx`）。2 状態値に対する無効な選択の読み出し値は 0 です。 | `ch11/test_vector_select_declared_bounds_direction_and_invalid` |
| 26.3 | `import lp::*;`より前に`localparam int k_first = k;`を書くと、インポート後に`k`を再参照した場合は`lp::k`（5）になります。後続の参照がなければコンパイル単位の`k`（100）になります。使用できるのは参照より前のワイルドカード候補だけなので、規格上はどちらも100です。 | `ch26/test_package_lookup_reference_point` |
| 28.6 | notif0 と notif1 にデータ 0 または 1、制御 x または z を与えると、StX が表示されます。表 28-5 の結果はデータ 0 で H、データ 1 で L であり、表示はそれぞれ StH と StL です。 | `ch28/test_notif_gate_truth_table_all_inputs` |
| 28.7, 28.14 | rnmos または rpmos だけでネットを駆動すると出力が strong 強度（St0、St1、StX）になり、表 28-6 で L または H の箇所も StX になります。規格では strong のデータを pull 強度に落とします（Pu0、Pu1、PuX、PuL、PuH）。同じネットに z を駆動する 2 本目のドライバを加えると rnmos の結果は一致しますが、rpmos には差異が残ります。nmos と pmos の結果は一致します。 | `ch28/test_mos_switch_truth_tables` |
| 28.9, 28.14 | rcmos は strong の入力を strong のまま（St0、St1）伝えます。28.14 では pull 強度になり、1 本のネット上で組み合わせた rnmos と rpmos ではそのとおりになります。ここでは既知の rcmos の差異を、その組み合わせとの比較で確認しています。 | `ch28/test_rcmos_switch_rnmos_rpmos_equivalence` |
| 28.8 | 2 つの遅延値 (d1, d2) を持つ tranif0 が、制御信号が 1 に上がるとき（スイッチがオフ）に d1、0 に下がるとき（オン）に d2 を使います。28.8 では第 1 の値がオン遅延、第 2 の値がオフ遅延です。tranif1 は期待どおりです（tests/ch28/test_pass_switch_control_delay_forms.sv）。 | `ch28/test_tranif0_control_turn_on_off_delays` |
| 28.12.4 | 強度が曖昧なドライバーを持つwandとworで、期待値650、65X、56X、56Xに対し、St0、St1、St0、StXを返します。これはwired netでドライバー強度を無視する既知の差異です。 | `ch28/test_wired_logic_ambiguous_strength_combinations` |
| 30.5.1 | module pathの遅延が負の場合（specparamで-3、または式1 - 6）、遅延を0として扱いません。無遅延で起きるべき出力変化が、実行中に一度も現れません。 | `ch30/test_specify_negative_path_delay` |
| 30.7.4.2 | showcancelledとpulsestyle_ondetectを無視し、負のパルスが来ても出力は1のままです。期待値は、on-eventでは時刻15から、on-detectでは時刻12から、いずれも時刻17までxです。 | `ch30/test_showcancelled_negative_pulse_x` |
| 32.3 | 対応するmodule pathがないIOPATHエントリを、警告ではなく「SDF ERROR: Unable to match ModPath」と報告します。他のエントリへの遅延注釈は適用されます。 | `ch32/test_sdf_unannotatable_entry_warning` |
| 36.5, 36.8.1 | sizetf が 12 を返す vpiSizedFunc の戻り値は 32 ビットになります（"function result: 00000f01"）。Icarus は sizetf の値を使わず、コンパイル時に .sft ファイルから幅を取得します。他の出力行はすべて一致します。 | `ch36/test_vpi_systf_task_function_places` |
| 37.39 | パス端子に対する vpi_get(vpiDirection) は vpiInput、vpiOutput 以外の値を返し、vpi_handle(vpiModPath, path_term) は NULL を返します。パスの vpiModule と、そのパスに対する vpi_get_delays、vpi_put_delays は期待どおりです。 | `ch37/test_vpi_mod_path_relations_delays` |
| 37.41, 13.4 | 関数に対する vpiFuncType は、integer では vpiSizedFunc、time では vpiSizedSignedFunc を返します。どちらも 37.41 がそれぞれの型に対して定めた値とは異なります。 | `ch37/test_vpi_function_decl_type_range` |
| 38.3 | vpi_compare_objects は同じハンドルなら 1 を返し、mem[j] の j が範囲外でも同様です。一方、同じ要素を指す別々のハンドルでは 0 を返します。例は j==k での mem[j] と mem[k]、および mem[j] と vpi_handle_by_index(mem,0) です | `ch38/test_vpi_compare_objects_current_object` |
| 38.15, K.2 | vpi_user.hがs_vpi_vecvalのavalとbvalをPLI_INT32として宣言しています。図38-8ではPLI_UINT32です。 | `ch38/test_vpi_value_time_delay_structures` |
| 38.34 | vpiInertialDelay と vpiTransportDelay は予約済みイベントを取り消しません。3 つのモードがすべて vpiPureTransportDelay と同じ動作になります | `ch38/test_vpi_put_value_delay_modes_queue` |
| 38.19 | vpi_handle_by_index(scalar, 0)がハンドルs[0]を返します。スカラーのビット選択は11.5.1では違法であり、38.19に従えばNULLを返します。また、未使用の変数もVPIモデルから除外されます。 | `ch38/test_vpi_handle_by_name_scope_index` |
| 38.27, 38.25 | vpi_mcd_openまたは$fopenですでに開いたファイルにvpi_mcd_openを使うと、既存の記述子ではなく新しい記述子を返します。ファイルを開いていないチャネルのvpi_mcd_flushはfflush(NULL)を呼び、0を返します。 | `ch38/test_vpi_mcd_open_reuse` |

### Icarus Verilog 13.0 が受理した規格違反の設計

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 6.21 | 動的配列の要素へのノンブロッキング代入 `da[1] <= 2;` を受理します。 | `ch6/test_illegal_nonblocking_to_dynamic_array_element` |
| 7.4.1 | パック次元を単一のサイズで指定した `bit [8] octet;` をエラーを出さずに受理します。パック次元には `[ constant_expression : constant_expression ]` の範囲指定が必要です。 | `ch7/test_illegal_packed_dimension_single_size` |
| 8.17 | extends 句で既にコンストラクタ引数を指定したサブクラスで、`super.new(3)` を明示しても受理します（`extends base_c(5)`）。 | `ch8/test_illegal_super_new_with_extends_arguments` |
| 29.7 | UDPのinitial文で、出力regの代わりに入力へ代入する宣言を受理します。 | `ch29/test_illegal_udp_initial_assigns_input` |
| 30.4.2, 30.4.5, 30.4.6 | 始点を列挙した `(a, b => y)` や終点を列挙した `(b => y, z)` を並列モジュールパスとして受理します。構文 30-3 の並列接続は入力端子と出力端子が 1 つずつで、30.4.5 と 30.4.6 は始点や終点が複数のときに完全接続を要求します。Verilator 5.052 も両方を受理しますが、specify パス自体を検査しません。 | `ch30/test_illegal_specify_parallel_multiple_sources`, `ch30/test_illegal_specify_parallel_multiple_destinations` |

### Verilator 5.052 の実行結果

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 6.16.3 | `getc()`に符号なしの型`bit[7:0]`を与えるため、`$typename`は`bit[7:0]`を表示し、文字8'he9に`s.getc(64'h1_0000_0002)`を適用すると233を表示します。プロトタイプが定める符号付きの型は`byte`で、期待値は`byte`と-23です。 | `ch6/test_string_getc_index_rules` |
| 6.16.9 | atoi、atohex、atooct は C の strtol と同じように先頭の空白を飛ばし、符号も解釈します（`" 12".atoi()=12`、`"-12".atoi()=-12`、`"+12".atoi()=12`、`"-ff".atohex()=-255`、`"-7".atooct()=-7`）。規格では先頭から数字とアンダースコアだけを読み、符号は解釈しないため、これらはすべて 0 です。 | `ch6/test_string_ato_integer_scan_rules` |
| 6.19.5.3, 6.19.5.4 | 列挙型のメンバーでない値（{A=1,B=2,C=3} の `t_t'(7)`）に対して、next() は A、prev() は B、next(2) は B を返します。基底型が logic [2:0] の列挙型の `l_t'(3'd6)` に対しては、next() と prev() が P（001）を返します。規格での戻り値は列挙型のデフォルト初期値で、int 基底なら 0、logic 基底なら xxx です。なお、デフォルト値 0 自身に対する prev() は 0 です。 | `ch6/test_enum_next_prev_from_non_member` |
| 6.19.5.5, 20.6.1 | `$typename(c.num())`が`bit[31:0]`を表示します。num()のプロトタイプが定める戻り型は`int`です。値3と、符号付きの比較`c.num() - 5 < 0`の結果は正しくなっています。 | `ch6/test_enum_num_name_result_types` |
| 6.22.1 f, 7.4.2 | `int fa [0:3]` と `int fd [4]` の `type(fa) == type(fd)` は 0 です。`[4]` が宣言する範囲は `[0:3]`（7.4.2）なので、両方の固定サイズ配列は範囲が同じで要素も一致し、期待値は 1 です。 | `ch6/test_type_matching_rules_by_type_compare` |
| 6.24.1, 20.6.1 | `bit [3:0] b` の `$typename(signed'(b))` と `bit signed [3:0] bs` の `$typename(unsigned'(bs))` は `logic[3:0]` になります。2 状態オペランドの符号キャストで 4 状態ベクトルになりますが、規格では要素の型は bit のままです。サイズキャスト `8'(b)` の結果 `bit[7:0]` は規格どおりです。また、`$typename` に `signed` が含まれません（`$typename(bit signed [3:0])` は `bit[3:0]`）。Icarus Verilog 13.0 はデータ型に対する `$typename` をサポートしません。 | `ch6/test_cast_size_sign_keep_state_domain` |
| 20.5, 6.24.1 | `$shortrealtobits`は64ビット倍精度のビットパターンを返します（-2.5に対する`$shortrealtobits(n)`は`c004000000000000`を表示し、`$shortrealtobits(3.375)`を代入した32ビット変数は0になります）。期待値は32ビット単精度のパターン（`c0200000`、`40580000`）です。 | `ch6/test_cast_shortreal_round_vs_bit_pattern` |
| 7.4.1, 6.22.1 e, 6.23 | 幅が規定された整数型と対応するベクトル型を型参照で比較すると 0 になります。`type(byte) == type(bit signed [7:0])` やそのベクトルの typedef で同じ結果となり、shortint、int、longint、integer、time でも同様です。一方、`type(int) == type(int)` は 1 になります。規格上これらは対応する型なので、いずれの比較結果も 1 です。 | `ch7/test_integer_atom_types_match_vector_types` |
| 7.4.5、表 7-1 | real、shortreal、string、class、interface class、virtual interfaceを要素とする固定サイズの非パック配列を、範囲外の添字（[0:3]に対して7）またはxビットを含む添字で読むと、格納済みの値（1.5、2.5、"full"、非nullハンドル）を返します。期待値は0.0、空文字列、nullです。event配列要素の読み出しや`== null`との比較を含む場合はC++ビルドにも失敗します（`cannot convert 'VlEvent' to 'IData'`）。 | `ch7/test_array_invalid_index_read_handles_real_string` |
| 7.4.5、表 7-1 | キュー、動的配列、連想配列、固定サイズ配列、非パックstruct、非パックunionを要素とする`[0:1]`の配列を添字5または2'bx0で読むと、格納済み要素（サイズ2/3/1、値1,2,3、格納済みのstructとunion）を返します。期待値は、空配列、'xまたは'0を持つ配列、各メンバーの既定値（初期代入c = 9を含む）を持つstruct、およびunionの先頭メンバーの'xです。 | `ch7/test_array_invalid_index_read_aggregates` |
| 7.4.5、表 7-1 | C側が各要素に非nullポインターを設定した`chandle ch [0:3]`を添字7または2'b1xで読むと、期待するnullではなく非nullのchandle（`null=0`）が返ります。 | `ch7/test_array_invalid_index_read_chandle` |
| 7.5.1, 13.5.2 | `d = new[3](d)`のため、taskが持つ`d[1]`への`ref int r`が古い要素への参照になった後も、taskから`r = 99`で書くと新しい配列が変わります（`t=4: 5 99 7`）。期待結果では古い要素だけが変わります（`5 6 7`）。 | `ch7/test_dynamic_array_new_discards_data_and_references` |
| 7.10.1 | q = {10,20,30,40,50}で、`q[5:5]`の結果が`{}`ではなく`{50}`に、`q[-1:-1]`の結果が`{}`ではなくキュー全体になります。また、境界にzビットを含む`q[1:3'b0z1]`の結果は`{}`ではなく1要素です。範囲内、境界で切り詰める場合、境界が逆順の場合には正しくスライスします。 | `ch7/test_queue_slice_bounds_clip_and_empty` |
| 7.10.5 | 満杯の`int bq[$:2]`に`insert(1, 9)`を行うと4要素に増えます（`0 9 1 2`）。規格では添字2の外に押し出された要素が捨てられます（`0 9 1`）。push_back、push_front、[$+1]への書き込みでは上限が正しく適用されます。 | `ch7/test_bounded_queue_methods_discard_beyond_bound` |
| 7.10.5 | 5要素の上限なしキューを`int bq[$:2]`へ代入すると、規格どおり3要素（`20 21 22`）を残さず、2要素（`20 21`）だけを残します。連結式による代入には上限が正しく適用されます。 | `ch7/test_bounded_queue_assign_discards_beyond_bound` |
| 7.12.1, 7.8.4 | `int dn [4:1] = '{7,0,9,5}`でfind_first/find_first_indexは値5・添字0、find_last/find_last_indexは値7・添字3を返します。期待値は順に値7・添字4、値5・添字1です。`up [1:4]`では添字が0と3になります（期待値1と4）。キーが-5、0、3、10の`int aa[int]`では、find_first/find_lastが符号なしのキー順（値8・キー3、値6・キー-5）に従い、first()/last()の順（値6・キー-5、値4・キー10）と一致しません。 | `ch7/test_array_locator_first_last_by_range_and_min_tie` |
| 7.12.2 | `int b[$] = '{3, -1, 2}`にwith節なしで`sort()`または`rsort()`を適用すると、要素を符号なしとして整列します（`2 3 -1`、`-1 3 2`）。規格では符号付きintの関係演算子による順序（`-1 2 3`、`3 2 -1`）です。with節を使う場合や、文字列・構造体を整列する場合は正しい結果です。 | `ch7/test_array_ordering_methods_with_and_iterator` |
| 7.12.3 | リダクション結果の幅が要素型や with 式の型に従いません。`$bits(b.sum(v) with (int'(v)))` は 8（期待値 32）、{8'h0f, 8'h0e} に対する `lo.sum with (item[3:0])` は 29、`$bits` は 8（期待値はそれぞれ 13 と 4）です。`bit ba[4] = '{1,1,1,0}` に対する `ba.sum()` は 3（期待値は 1 ビットの 1）です。int'() による総和の値は正しく計算されます。 | `ch7/test_array_reduction_result_type_and_with_width` |
| 8.23 | 派生クラスが自身の非virtualな`f`を宣言しているとき、`base_c::f()`を呼ぶと派生クラスの`f`が実行されて合計224になります。期待値はbase_cのメソッドによる124です。`base_c::pv`、`base_c::pub`、`base_c::ps`はいずれも基底クラスのメンバーを正しく選択します。 | `ch8/test_class_scope_base_members_from_derived` |
| 11.4.6 | 別々のオブジェクトを指す 2 つのハンドル（インターフェースクラスの `i1 !=? i3` と通常のクラスの `b1 !=? b2`）、および異なる 2 つの chandle（`c1 !=? c2`）に対する `!=?` は 0 になります。class、interface class、chandle のオペランドではワイルドカード比較演算子は == と != と同じ意味なので、ここでの結果は 1 です。 | `ch11/test_equality_class_interface_chandle_handles` |
| 11.4.12.1 | 反復回数が 0 だと反復連接のオペランドを評価せず、Z = 0 の `{{Z{next()}}, 4'hf}` では呼び出し回数が 0 のままです。規格では反復回数が 0 でも各オペランドをちょうど 1 回評価します。 | `ch11/test_concatenation_pattern_string_operand_and_replication_once` |
| 11.2.1, 20.4.1, 20.5 | localparam の中で `$shortrealtobits(0.5)` は 00000000、`$bitstoshortreal` は 0.0 になります。 | `ch11/test_constant_system_function_calls_at_elaboration` |
| 20.2 | `$finish(0)` の後も呼び出し元の手続きが続き、実行終了前に `10: after $finish` を出力します。 | `ch20/test_finish_ends_simulation` |
| 20.2, 24.7 | 最初の program から `$exit()` を呼ぶと、呼び出した手続きの残りを実行した後、時刻 5 でシミュレーション全体が終了します（`5: p_first after $exit`） | `ch20/test_exit_waits_for_programs` |
| 19.5、19.5.2、19.7（`ch19/test_cg_at_least` でも記載済み） | `at_least` を無視し、各ビンは最初のヒットでカバー済みになります（`value bin after 0, 1, 2: 100`） | `ch19/test_cg_bin_hit_counts` |
| 27.5, 23.3.1 | `--top-module` がない場合、条件付き generate の中で自分自身だけがインスタンス化するモジュール `self_only` をトップレベルとしてエラボレートし、その initial 手続きを実行します（"self_only elaborated with D=2"）。自身のインスタンスを含むモジュールはトップレベルモジュールにはなりません。 | `ch27/test_generate_recursive_module` |
| 26.6 | packageで`import xt_base::w;`より先に`export xt_base::*;`を書くと、`w`が見えません。`xt_early::w`をインポートしたmoduleには、期待する`xt_base::w`（2）ではなくコンパイル単位の`w`（200）が見えます。規格では、対応するimportより前にexportを書けます。 | `ch26/test_package_export_transitivity` |
| 26.6 | `export p::*`は、package内で一度も参照していないワイルドカードimportの候補までexportします。そのため`xw_pkgwild`経由で`xw_base::b`（2）、`xw_list`経由で`xw_other::c`（3）を得ます。規格ではコンパイル単位でこれらの名前を探索し、値は500と700になります。 | `ch26/test_package_export_wildcard_forms` |
| 26.5, 26.3 | moduleで`import so_e::*;`の後に`import so_i::c;`を書くと、修飾していない`c`がワイルドカードの候補`so_e::c`（4）に束縛されます。規格では明示的なimportが優先し、値は7です。 | `ch26/test_package_search_order_cases` |
| 26.3 | ローカルな`z`の宣言より前の`z`への参照が、コンパイル単位の`z`（300）ではなく、後続のローカル宣言（30）に束縛されます。また、ワイルドカードimportより前に書いた`k`への参照が`lp::k`（5）に束縛されます。 | `ch26/test_package_lookup_reference_point` |
| 29.5 | レベル感応の順序UDPで、表の`1 1 : 0 : 1`と`1 1 : 1 : 0`の行は現在の状態を使って次状態を選びます。状態0でsが立ち上がり、入力が1 1になったとき、現在の状態欄が使われず、期待値1に対して0を返します。 | `ch29/test_udp_level_sequential_next_state_by_current` |
| 29.8 | UDP インスタンス `u_and2 #3` と `u_buf #(2, 4)` の遅延が無視され、出力が直ちに変化します。上記の順序回路 UDP に加え、ここでは組み合わせ回路 UDP にも差異があります。 | `ch29/test_udp_instance_delay_name_and_terminal_forms` |
| 36.10.1, 38.36.2 | 時間型を vpiSuppressTime とした cbAfterDelay の登録が受理されます。38.36.2 ではエラーになるはずですが、vpi_chk_error は 0 を返し、cbPLIError コールバックは呼ばれません。 | `ch36/test_vpi_chk_error_pli_error_callback` |
| 38.36.2 | cbNextSimTimeコールバックに渡るcb_data->timeが、現在のシミュレーション時刻30ではなく、登録要求のtimeフィールドの値2になります。 | `ch38/test_vpi_time_callbacks_without_events` |
| 38.21, 38.36.2 | 空のモジュールのインスタンス u_sub に対する vpi_handle_by_name は NULL を返します。vpi_register_cb は vpiScaledRealTime を無視し、high と low を遅延値として読み取ります | `ch38/test_vpi_time_callback_scaled_real` |
| 38.4, 20.2 | vpi_control(vpiFinish, 0) はルーチンの実行中に '- :0: Verilog $finish' を出力します。ファイル名が空なので、ランナーはこの行をバナーとして取り除きません。一方、$finish(0) は何も出力しません。 | `ch38/test_vpi_control_finish_on_return` |
| 38.11 | vpi_get_str(vpiName) が返した文字列は、後で別のオブジェクトに対して vpi_get_str を呼んでも変化しません。各呼び出しが 1 つの一時バッファを共有する動作とは異なります。 | `ch38/test_vpi_string_buffers` |
| 38.34 | vpi_put_value はすべての遅延モードで遅延を無視し、その場で値を設定します。最後の書き込みの値が残ります | `ch38/test_vpi_put_value_delay_modes_queue` |
| 38.34 | 連続代入で駆動されるネットに vpi_put_value を行っても変化が見えず、ネットはドライバの値 10 のままです | `ch38/test_vpi_put_value_net_deposit` |
| 38.34 | 名前付きイベントに vpi_put_value を行ってもイベントが発火しません。 | `ch38/test_vpi_put_value_event_vector_scaled` |

### Verilator 5.052 が受理した規格違反の設計

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 6.5 | モジュール変数の宣言より前の行で、その変数への手続き的な書き込みを行っても受理します。 | `ch6/test_illegal_variable_used_before_declaration` |
| 6.5, 23.3.3 | インスタンスの inout ポートに変数を接続しても受理します。 | `ch6/test_illegal_variable_actual_on_inout_port` |
| 6.5, 23.2.2.3 | `inout var logic p` を受理します。 | `ch6/test_illegal_inout_port_declared_as_variable` |
| 6.5, 11.5.3 | `assign v[0] = ...` と `initial v[i] = ...` の組み合わせを受理します。i は変数です。 | `ch6/test_illegal_variable_index_prefix_mixed_writers` |
| 6.6.2 | uwire ベクトルのビット 1 を共有する 2 つの連続代入を受理します。 | `ch6/test_illegal_uwire_overlapping_bit_drivers` |
| 6.12, 11.3.1 | `r` が real 型でも、`r & 1` と `r << 1` を警告だけで受理します。 | `ch6/test_illegal_real_operand_bitwise_and`, `ch6/test_illegal_real_operand_shift` |
| 6.19 | インスタンスのlocalparamを指す階層名`A = u.BASE`をenumの列挙値に使う記述を受理し、Aの値を4とします。規格では列挙値に階層名を使えません。 | `ch6/test_illegal_enum_value_hierarchical_name` |
| 6.19 | `enum logic signed [3:0] {LO = -7, HI = 8}` を受理し、HI を -8 に切り詰めます。8 は 4 ビットの符号付き基底型の範囲外であり、切り捨てるビットの 0 は結果の符号ビット 1 と異なるため、エラーです。 | `ch6/test_illegal_enum_signed_value_out_of_range` |
| 6.21 | 宣言 `int count;` より前の行にある `initial count = 5;` を受理します。単純名で変数を参照するときは、先に変数を宣言する必要があります。 | `ch6/test_illegal_variable_referenced_before_declaration` |
| 6.21 | static タスク内と initial ブロック内で、static キーワードを付けずに初期値を指定した静的変数宣言を受理します。 | `ch6/test_illegal_static_task_variable_initializer_no_keyword`, `ch6/test_illegal_initial_block_variable_initializer_no_keyword` |
| 6.21 | 手続きブロックの外でクラスオブジェクトのメンバーを読む `assign w = h.value;` を受理します。 | `ch6/test_illegal_continuous_assign_reads_class_member` |
| 6.21 | 自動タスクの変数に対する `force av = 1;` を受理します。 | `ch6/test_illegal_force_automatic_variable` |
| 7.12.3, 11.4.8 | int 配列に対する `a.and with (real'(item))` を受理します。with 式が real 型のため、and() で使うビット単位 AND は定義されていません。 | `ch7/test_illegal_reduction_and_with_real_expression` |
| 8.19 | コンストラクタ内でインスタンス定数（`const int k;`）に 2 回目の代入を行っても受理します。 | `ch8/test_illegal_instance_constant_assigned_twice` |
| 8.19 | static として宣言されたインスタンス定数 `const static int limit;` にコンストラクタで代入しても受理します。 | `ch8/test_illegal_const_static_instance_constant` |
| 11.5.1 | `logic [7:0] v`に対する`v[0:3]`を受理し、設計を実行します。非インデックス形式の部分選択では、最初の式は2番目より上位のビットを指す必要があり、この設計は違法です。 | `ch11/test_illegal_part_select_reversed_bounds` |
| 19.5.2 | `bins others[] = default sequence;` を受理します。 | `ch19/test_illegal_cg_default_sequence_array` |
| 19.8.1 | `w` がオーバーライドした sample メソッドの仮引数である場合も、`option.weight = w;` を受理します。 | `ch19/test_illegal_cg_sample_arg_in_option` |
| 28.3.5 | 同じゲートインスタンス配列名に 2 つの範囲を指定する宣言（`t_nand[0:1] (...), t_nand[2:3] (...)`）をエラーを出さずに受理します。1 つのインスタンス名に指定できる範囲は 1 つだけです。 | `ch28/test_illegal_gate_array_split_range` |
| 26.3 | 同じソースファイル内で後から宣言するpackageを、先行するmoduleがimportする記述を受理します。規格ではimportするスコープより先にpackageをコンパイルする必要があります。 | `ch26/test_illegal_package_imported_before_compiled` |
| 26.3 | 同じスコープで 2 つの異なるパッケージから `width` を明示的に import しても受理します。 | `ch26/test_illegal_package_explicit_import_two_packages` |
| 26.3 | スコープ自体が `width` を宣言していても、そこに `width` を明示的に import する宣言を受理します。 | `ch26/test_illegal_package_explicit_import_local_name` |
| 24.3, 3.14.2.2 | program 内で先の宣言と一致しない timeunit を再び宣言するケースと、program の他の要素の間で先行する宣言のない timeprecision を指定するケースを受理します。 | `ch24/test_illegal_program_timeunit_mismatch`, `ch24/test_illegal_program_timeprecision_after_item` |
| 29.3.6 | 組み合わせ回路 UDP のテーブルにある `-` を受理します。29.3.6 では、これは順序回路 UDP の出力欄だけに許されます。Icarus Verilog 13.0 では内部アサーションで停止します。 | `ch29/test_illegal_udp_hyphen_combinational` |
| 29.7 | 2 つの代入を含む begin-end ブロックを、UDP の initial 文として受理します。 | `ch29/test_illegal_udp_initial_block` |
| 35.5.4 | ref 仮引数を持つ import 宣言を受理します。対応する C 関数が見つからないため、リンクの段階でのみ失敗します。 | `ch35/test_illegal_dpi_import_ref_formal` |
| 35.5.4（脚注 25） | モジュール内の `import "DPI-C" function :initial int c_f();` を受理します。 | `ch35/test_illegal_dpi_import_override_specifier` |
| 35.5.2 | 出力引数を持つ純粋関数の import を受理します。 | `ch35/test_illegal_dpi_pure_function_output` |

### 両リリースの実行結果

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 26.3 | `import lv::y;`より前に書いた`y`への参照が、コンパイル単位の`y`（400）ではなく`lv::y`（7）になります。明示的なimportによりその名前がローカルに見えるのは記述位置の後からです。Verilatorは`w_first`も、後続のローカル宣言`w`に束縛します（300ではなく30）。 | `ch26/test_package_local_visibility` |

### 両リリースが受理した規格違反の設計

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 6.12, 11.3.1 | `r` が real 型でも `r % 2.0` を受理します。Verilator は警告だけを出します。 | `ch6/test_illegal_real_operand_modulus` |
| 6.20.5 | 両リリースとも、モジュール本体の specparam を宣言前の行から参照する記述（initial ブロックの `$display("%0d", tHold)`）を受理し、5 を出力します。specify ブロックの外の specparam は、参照の前に宣言する必要があります。 | `ch6/test_illegal_specparam_used_before_declaration` |
| 6.21 | 両リリースとも、動的配列の要素を読む連続代入 `assign w = da[0];` を受理します。この参照が許されるのは手続きブロック内だけです。 | `ch6/test_illegal_continuous_assign_reads_dynamic_element` |
| 27.4, 27.6 | 両リリースとも、モジュールから名前のないループ generate ブロックへの階層参照 `genblk1[1].x` を受理します。そのブロックでの宣言を参照できるのはブロックの階層内に限られ、genblk<n> は外部インターフェースでのみ使う名前です。 | `ch27/test_illegal_generate_unnamed_loop_block_reference` |
| 29.3.4 | 入力がすべて x で出力が x でない組み合わせ回路 UDP の行 `x x : 1;` を受理します。29.3.4 は、この場合の出力を x と定めています。 | `ch29/test_illegal_udp_all_x_entry_not_x` |
| 29.3.6 | 順序回路 UDP の行の現在状態欄に、値の変化 (01) を書いても受理します。表 29-1 で (vw) を書けるのは入力欄だけです。 | `ch29/test_illegal_udp_value_change_in_state_field` |
| 29.7, 29.3 | UDP 内の `initial q = 2;` を受理します。init_val に許されるのは 1'b0、1'b1、1'bx（およびその大文字表記）、1、0 だけです。 | `ch29/test_illegal_udp_initial_value_two` |
| 30.4.1 | `input var logic a` と宣言した入力ポート（変数）を始点にするモジュールパスを受理します。30.4.1 では始点はネットでなければなりません。 | `ch30/test_illegal_specify_path_source_variable_port` |
| 33.4.1.1 | 両リリースとも、design 文で別の config を指定した config を受理します。Icarus は config 宣言を読み飛ばします。 | `ch33/test_illegal_config_design_is_config` |

<a id="cases-added-by-the-2026-10-24-gap-tests-second-run"></a>

## 2026-10-24 に未検証の要求を対象に追加したケース（第 2 回）

未対応要求に対する2回目のテスト（[実行結果の報告](gap-tests-2-20261024.ja.md)を参照）では、作成者の記録と独立したレビューから以下の差異が分かりました。違法な設計を扱うテストが多く、表の大半はリリース版が受理した違法例です。前掲の一覧と同じく、構文の拒否・未対応、意図した違反とは別の理由による拒否、内部エラー、ヘッダにない定数、Verilatorの2状態モデルによる値は除いています。

### Icarus Verilog 13.0 の実行結果（第 2 回）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 6.16 | k = 32'h0000_4142 に対する String'(k) は 2 つのゼロバイトを残し、AB の前に空白を 2 つ出力します。6.16 では "\0" 文字を取り除くため、結果は "AB" です。 | `ch6/test_illegal_string_assigned_int_without_cast` |
| 8.14, 8.20 | 派生クラスのオブジェクトを保持する基底クラスのハンドルを介して仮想メソッドを呼ぶと、基底クラスの実装が実行されます。b.virt_get() は期待値 54 でなく 12 です。既出の test_typed_constructor_into_base_handle と同種の差異です。 | `ch8/test_base_handle_redeclared_members_and_virtual_dispatch` |
| 16.3 | 即時 `cover` 文を読み飛ばし、その式を評価しません。式内の関数は呼ばれず、式が真であっても成功時の文は実行されません。 | `ch16/test_immediate_cover_pass_statement` |
| 24.2, 4.4 | モジュールと同じ時刻に再開する program の initial 手続きを、そのモジュールの Active 領域の文や NBA 更新より先に実行し、最初に b=0 を出力します | `ch24/test_program_reactive_region_after_nba` |
| 28.5 | buf または not の入力が定数 1'bz または未駆動のネットの場合、結果は z になります。表 28-4 の結果は x です。z を保持する変数を入力にすると x となるため、テストには変数を使っています | `ch3/test_builtin_primitive_categories` |
| 38.37 | vpi_user.hがt_vpi_systf_dataのtfnameフィールドをconst char *として宣言しています。規格上の型はPLI_BYTE8 *です。 | `ch38/test_vpi_systf_data_structure` |

### Icarus Verilog 13.0 が受理した規格違反の設計（第 2 回）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 3.12.1 | `import $unit::*;` を受理して設計を実行します。コンパイル単位のスコープには名前がなく、import できません。 | `ch3/test_illegal_unit_scope_import` |
| 5.9.1 | "\x4z" を受理し、\x4 とそれに続く z として読み取ります。z はエスケープシーケンスの数字としても、1 桁の \x エスケープの直後の文字としても使用できません。 | `ch5/test_illegal_string_hex_escape_z_digit` |
| 5.12 | 値を指定する式 `1 + (* inner *) 2` が別の属性インスタンスを含む属性を受理します。 | `ch5/test_illegal_attribute_value_contains_attribute` |
| 6.9.1 | x のビットを含む値をベクトルの範囲の境界として受理します。 | `ch6/test_illegal_vector_range_x_bound` |
| 6.9.1 | z のビットを含む値をベクトルの範囲の境界として受理します。 | `ch6/test_illegal_vector_range_z_bound` |
| 6.9.1 | real 型のパラメータをベクトルの範囲の境界として受理します。 | `ch6/test_illegal_vector_range_real_bound` |
| 6.20.2, 6.22.3 | 列挙型のパラメータに int リテラルを指定しても受理します。この値には代入互換性がありません。 | `ch6/test_illegal_enum_parameter_assigned_int` |
| 6.20.2, 6.22.3 | 列挙型のパラメータを int リテラルで上書きしても受理します。 | `ch6/test_illegal_enum_parameter_overridden_with_int` |
| 7.4.2 | x のビットを含む値を非パック次元の境界として受理します。 | `ch7/test_illegal_unpacked_range_x_bound` |
| 7.4.2 | z のビットを含む値を非パック次元の境界として受理します。 | `ch7/test_illegal_unpacked_range_z_bound` |
| 8.4 | 無関係なクラスのハンドル同士の == 比較と、クラスハンドルのインクリメント b++ を受理します。 | `ch8/test_illegal_class_handle_equality_unrelated_classes`, `ch8/test_illegal_class_handle_increment` |
| 8.7 | `static function new()`と宣言したコンストラクターを受理します。対照として置いた合法な呼び出しを取り除いて確認しました。 | `ch8/test_illegal_static_constructor` |
| 8.7 | `virtual function new()` と宣言したコンストラクタを受理します。 | `ch8/test_illegal_virtual_constructor` |
| 12.5 | 1 つの case 文に 2 つの default 項目を書いても受理します。 | `ch12/test_illegal_case_two_default_items` |
| 13.4.3 | generate ブロック内で宣言した関数を定数式の中で呼んでも受理します。 | `ch13/test_illegal_constant_function_in_generate_block` |
| 22.2、22.7 | 精度を次の行に記述した `` `timescale `` ディレクティブを受理します。 | `ch22/test_illegal_directive_split_across_lines` |
| 22.14 | 認識できない `` `begin_keywords `` のバージョン指定に対し、警告だけを出して受理します。 | `ch22/test_illegal_begin_keywords_unknown_version` |
| 23.3.2.4 | 1 つのポートリストに .* を 2 回書いても受理します。 | `ch23/test_illegal_wildcard_port_connection_twice` |
| 23.10.2.2 | 1 つのパラメータ値の割り当てで、同じパラメータに名前で 2 回値を割り当てても受理します。 | `ch23/test_illegal_named_parameter_assigned_twice` |
| 26.4 | program のヘッダーでも同じ記述を受理します。 | `ch26/test_illegal_program_header_import_without_port_list` |
| 26.6 | export 元のパッケージが import していない別のパッケージから、特定の名前を export する宣言を受理します。 | `ch26/test_illegal_export_named_from_package_not_imported` |
| 30.4.4.3 | 終点を部分選択とビット選択の両方で参照するエッジ依存パスを受理します。 | `ch30/test_illegal_specify_edge_path_part_and_bit_select` |
| 30.4.4.4 | エッジ依存の ifnone パスを受理します。 | `ch30/test_illegal_ifnone_edge_sensitive_path` |

### Verilator 5.052 の実行結果（第 2 回）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 3.3, 30.4.1, 30.5.1 | specifyブロックのmodule path遅延を無視するため、バッファの出力がすぐ入力に追従します。規格どおりなら、立ち上がりに3、立ち下がりに5の遅延が入ります。 | `ch3/test_module_contains_specify_block` |
| 3.14, 3.14.1 | 遅延をモジュールの時間精度に丸めません。#1.26 は 1ns/1ns で 1.26 ns（期待値 1 ns）、10ns/1ns で 12.6 ns（13 ns）待ちます。1us/10ns での #0.0237 と #0.0251 はそれぞれ 23.7 ns と 25.1 ns（20 ns と 30 ns）です | `ch3/test_delay_scaled_by_unit_rounded_by_precision` |
| 3.14.3、37.10（詳細 7）、38.6 | vpi_get(vpiTimeUnit, NULL)が、シミュレーション時間単位（-13、-14、-15）ではなく、トップmoduleの時間精度-9を返します。NULLに対するvpiTimePrecisionは正しい値です。 | `ch3/test_global_precision_from_timeprecision`, `ch3/test_global_precision_from_timescale`, `ch3/test_global_precision_from_timeunit_slash` |
| H.9.3 | DPI の import と export を宣言する generate ブロックのスコープ名（gb[0]、または if-generate の gb）を渡すと、svGetScopeFromName は NULL を返します。 | `ch35/test_dpi_context_scope_of_declaration` |
| H.9.3 | ユーザーデータポインターがNULLの場合と、スコープがNULLの場合に、svPutUserDataが規定の-1ではなく0を返します。 | `ch35/test_dpi_put_user_data_error_result` |
| H.12.3, H.12.4, H.12.5 | 4 次元のオープン配列に 4 個の添字を渡すと、svGetArrElemPtr と svPutBitArrElemVecVal は要素にアクセスできません。戻り値は NULL、警告が出て、書き込みは行われません。添字が 1〜3 個なら動作します。 | `ch35/test_dpi_open_array_variadic_indexing` |
| 12.4.2 | 関数内の unique if で条件が 2 つとも真の場合、どの分岐も実行しません。f_if(1,1) は 0 を返します | `ch12/test_unique_violation_in_function_comb_callers` |
| 12.5.4, 12.5, 12.5.3 | case insideが項目式を複数回評価し、一致した項目の後も評価を続けます。期待するトレースEabに対してEabcabになります。unique caseでは項目を2～3回評価します。 | `ch12/test_case_inside_evaluation_order_by_qualifier` |
| 16.5, 16.12 | a_disのdisable条件は、クロックが刻まれた時刻にノンブロッキング代入で更新したdを観測しません。更新はObserved領域より前のNBA領域で起きるため、時刻10の試行は無効化されるはずですが、不合格になります。サンプル値、クロックのゲート、および即時アサーションと並行アサーションの違いは規格に合っています。 | `ch16/test_assertion_observed_region_values` |
| 16.9.2, 16.7 | cover シーケンスの start ##1 a[*] ##1 b と a[*0:$] は、反復 0 回でのマッチ（25）を捉えません。start ##[*] b と ##[0:$] b は一度もマッチしません（期待値 15 25 45）。[+]、[*2]、##[+] は規格と一致します。 | `ch16/test_sequence_repetition_and_delay_shorthands` |
| 16.9.3, 16.14.6, 16.14.1 | clk2にdefault clockingがあると、always @(posedge clk)内の$past(v)が、手続きから推論されるclkではなくdefault clockingを使います。期待する1、3、5に対し、2、4、6を表示します。また同じ時刻のalways手続きの表示より先にaction blockの出力が現れます。 | `ch16/test_sampled_function_clock_inference` |
| 16.12 | クロックの刻みの間でのみ真になる disable iff が試行を無効にしません。225 から 245 までの試行中、238 と 239 で rst が High になりますが、245 で失敗します。Verilator がこの条件を調べるのはクロックの刻みでのみです。 | `ch16/test_disable_iff_attempt_interval` |
| 24.2, 4.4 | program の文をモジュールの文と同様に実行するため、program からは NBA 更新前の b=0 が見えます | `ch24/test_program_reactive_region_after_nba` |
| 25.3.2, 6.6.3 | 2 つのモジュールがインターフェースポート経由で連続代入するインターフェース内の wor ネットで、片方のドライバしか反映されません。時刻 31、d1=0、d0=1 のとき、w=0 です（期待値 1）。 | `ch25/test_interface_port_default_ref_and_inout_access` |
| 33.2, 33.4.1.3 | top.m2.u_leaf に対するインスタンス規則を、同じ親モジュールの他のインスタンスにも適用します。m1.u_leaf も対象になります | `ch33/test_config_binding_descends_through_children` |
| 35.5.3, H.9.2 | トップmoduleからu2.c_where()を呼ぶ例など、階層名を介してimportした関数を呼ぶと、宣言元ではなく呼び出し元のスコープで実行されます。interfaceやgenerateブロック内のimportも同様です。そのためsvSetScopeを呼ばなければ、宣言元スコープのexportを見つけられません。 | `ch35/test_dpi_context_scope_of_declaration` |
| 38.36.2 | vpi_register_cb は、cbAfterDelay の時間型が vpiSuppressTime の場合も、時間を指すポインタが NULL の場合もハンドルを返します（'failed registrations: 0 of 2'）。規格ではどちらもエラーとなり、コールバックは作成されません。 | `ch38/test_vpi_pli_error_callback_counts_failed_calls` |

### Verilator 5.052 が受理した規格違反の設計（第 2 回）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 3.11, 29.3 | ユーザー定義プリミティブの本体内にあるゲートインスタンスを受理します。 | `ch3/test_illegal_udp_contains_gate_instance` |
| 3.12.1 | 参照元のモジュールより後に宣言されたコンパイル単位の変数を、単純名で参照する記述を受理します。 | `ch3/test_illegal_unit_scope_forward_reference` |
| 3.14 | 時間精度が時間単位より粗い `timeunit 10ps; timeprecision 100ps;` を受理し、設計を実行します。 | `ch3/test_illegal_timeprecision_coarser_than_timeunit` |
| 5.13, 13.4.1 | 組み込みメソッドを括弧なしで呼び出し、暗黙の変数として使用する `s.toupper[0]` を受理します。 | `ch5/test_illegal_method_implicit_variable_without_parentheses` |
| 6.3.2 | 連続代入を伴わないネット宣言での駆動強度の指定を受理します。 | `ch6/test_illegal_drive_strength_without_assignment` |
| 6.7 | パック次元を持たない wire scalared を受理します。 | `ch6/test_illegal_scalared_net_without_packed_dimension` |
| 6.7 | パック次元を持たない wire vectored を受理します。 | `ch6/test_illegal_vectored_net_without_packed_dimension` |
| 6.16 | 文字列反復の回数にreal変数を使う記述を受理します。規格上、反復回数は整数型でなければなりません。 | `ch6/test_illegal_string_replication_real_multiplier` |
| 6.18 | box_c が前方宣言だけの不完全型の段階で、box_c::item_t を使った変数宣言を受理します。 | `ch6/test_illegal_forward_type_scope_prefix_in_variable` |
| 6.19.2 | 列挙名の範囲をdead[0]とする宣言を受理します。指定する個数は正の値でなければなりません。 | `ch6/test_illegal_enum_name_range_zero_count` |
| 6.20.3 | 型パラメータ C を通じて選択する C::item_t でクラスのプロパティを宣言しても受理します。 | `ch6/test_illegal_type_parameter_scope_prefix_in_variable` |
| 6.20.7 | 値が $ のパラメータをキューの選択 q[P] に使う場合と、P + 1 のオペランドに使う場合を受理します。 | `ch6/test_illegal_dollar_parameter_in_ordinary_expression`, `ch6/test_illegal_dollar_parameter_in_queue_select` |
| 6.24.1 | real変数rへのサイズキャスト4'(r)を受理します。サイズキャストの対象式は整数型でなければなりません。 | `ch6/test_illegal_size_cast_of_real` |
| 7.2, 6.8 | packed 指定のない struct に続けてパック次元を指定しても受理します。 | `ch7/test_illegal_unpacked_struct_packed_dimension` |
| 7.2, 6.8 | packed も soft も指定していない union に続けてパック次元を指定しても受理します。 | `ch7/test_illegal_union_packed_dimension_without_qualifier` |
| 7.2 | パック構造体および非パック共用体のメンバーに rand 修飾子を付けても受理します。 | `ch7/test_illegal_rand_member_in_packed_struct`, `ch7/test_illegal_rand_member_in_union` |
| 7.2.2 | 共用体のメンバーを持つ非パック構造体で、メンバーのデフォルト値を指定しても受理します。 | `ch7/test_illegal_union_holding_struct_member_default` |
| 7.3 | タグなし共用体のメンバーに string を指定しても受理します。 | `ch7/test_illegal_string_in_untagged_union` |
| 7.4.6 | 非パック配列を + のオペランドに使っても受理します。 | `ch7/test_illegal_unpacked_array_in_integer_expression` |
| 7.8, 7.8.2, 7.8.4 | 文字列をキーとする配列に int の添字を、int をキーとする配列に real または shortreal の添字を渡しても受理します。添字型の指定に列挙型やパック構造体を宣言する記述も受理します。 | `ch7/test_illegal_string_index_with_int` |
| 7.10 | キューの上限に -1 を指定しても受理します。 | `ch7/test_illegal_queue_bound_negative` |
| 7.12.2 | 非パック構造体の配列に対し、with 節なしの sort() と、with 式の item が非パック構造体型である sort() の両方を受理します。 | `ch7/test_illegal_sort_with_struct_expression`, `ch7/test_illegal_sort_without_with` |
| 8.3 | virtual virtual の重複、純粋仮想メソッドへの :final、インターフェースクラスのメソッドへの :initial、クラス外の関数への :final を受理します。 | `ch8/test_illegal_class_method_virtual_twice`, `ch8/test_illegal_override_specifier_in_interface_class`, `ch8/test_illegal_override_specifier_outside_class`, `ch8/test_illegal_pure_virtual_method_final`, `ch9/test_illegal_override_specifier_in_interface_class` |
| 8.4 | クラスハンドルと int を == で比較する式、ハンドル同士を < で比較する式、および chandle のインクリメントを受理します。 | `ch8/test_illegal_chandle_increment`, `ch8/test_illegal_class_handle_equality_with_int`, `ch8/test_illegal_class_handle_relational_operator` |
| 8.23 | 型パラメータ T を通じて選択する T::nib_t でクラスのプロパティを宣言しても受理します。 | `ch8/test_illegal_type_parameter_scope_prefix_in_variable_declaration` |
| 8.24 | クラス外に置いたメソッド定義のヘッダーで引数のデフォルト値を追加しても受理します。 | `ch8/test_illegal_extern_default_not_in_prototype` |
| 8.24 | クラス外の定義で、クラス内で宣言した戻り値の型をクラスのスコープ修飾子なしで参照しても受理します。 | `ch8/test_illegal_extern_return_type_without_class_scope` |
| 8.26 | インターフェースクラスの内部でクラスを宣言しても受理します。 | `ch8/test_illegal_interface_class_nested_class` |
| 8.26.2 | `interface class bad_if implements a_if;` を受理します。 | `ch8/test_illegal_interface_class_implements_interface` |
| 8.26.2 | インターフェースクラスが通常のクラスを継承する宣言を受理します。 | `ch8/test_illegal_interface_class_extends_class` |
| 8.26.6.1 | 名前が同じで戻り値の型が異なる 2 つのインターフェースメソッドを、単一のメソッドで実装しても受理します。 | `ch8/test_illegal_interface_method_conflict_return_types` |
| 8.26.6.1, 8.20 | 実装したインターフェースメソッドが、継承した同名の仮想メソッドのオーバーライドとして無効でも受理します。 | `ch8/test_illegal_interface_method_conflict_with_inherited` |
| 8.26.7 | インターフェースクラスを implements した仮想クラスが、そのメソッドの 1 つを実装も再宣言もしなくても受理します。 | `ch8/test_illegal_virtual_class_leaves_interface_method_undeclared` |
| 8.26.8 | インターフェースクラスのメソッドの引数に、定数でないデフォルト値（コンパイル単位の変数）を指定しても受理します。 | `ch8/test_illegal_interface_method_default_not_constant` |
| 9.7 | 組み込みクラス process を継承するクラスを受理します。 | `ch9/test_illegal_class_extends_process` |
| 9.7 | 組み込みクラス process 型の変数に対する new を受理します。 | `ch9/test_illegal_new_process_object` |
| 10.2 | 変数を添字としてネットの 1 ビットを選択し、そこへ連続代入する記述を受理します。 | `ch10/test_illegal_continuous_assign_nonconstant_bit_select` |
| 10.3.2 | 対象となる変数の宣言より前に連続代入を書いても受理します。 | `ch10/test_illegal_continuous_assign_variable_declared_after` |
| 10.3.2, 6.5 | 同じ変数に対する 2 つの連続代入を受理します。 | `ch10/test_illegal_variable_two_continuous_assignments` |
| 10.6.2 | 変数のビット選択への force を受理します。 | `ch10/test_illegal_force_variable_bit_select` |
| 10.10.3, 10.8 | 代入パターンの default 項目として非パック配列の連接 {a1, b} を受理します。 | `ch10/test_illegal_unpacked_concat_in_default_pattern_item` |
| 10.11 | wand ネットと wor ネットを alias で結び付けても受理します。 | `ch10/test_illegal_alias_wand_to_wor` |
| 11.3.6 | イベント式の中や手続き的連続代入の右辺に代入演算子を書いても受理します。 | `ch11/test_illegal_assignment_operator_in_event_expression`, `ch11/test_illegal_assignment_operator_in_procedural_assign` |
| 11.4.12 | 連接内にサイズ指定のない定数を含めても、WIDTHCONCAT の警告だけを出します。 | `ch11/test_illegal_unsized_constant_in_concatenation` |
| 11.4.12.1 | 代入の左辺や出力ポートの接続に反復連接を使っても受理します。 | `ch11/test_illegal_replication_on_assignment_lhs`, `ch11/test_illegal_replication_to_output_port` |
| 11.4.13 | inside の範囲の境界にクラスハンドルを指定しても受理します。 | `ch11/test_illegal_inside_range_of_class_handles` |
| 11.4.14 | 24 ビットのストリームを 16 ビットの shortint に代入する記述、およびストリームを real 型の変数に代入する記述を受理します。 | `ch11/test_illegal_stream_into_narrower_fixed_target`, `ch11/test_illegal_stream_into_real_target` |
| 11.4.14.3 | アンパックの元データに real を使う場合と、24 ビットのアンパック先に 16 ビットの元データを使う場合を受理します。 | `ch11/test_illegal_unpack_from_real_source`, `ch11/test_illegal_unpack_source_too_short` |
| 12.4.2 | 修飾された if-else-if の列で、else の後に unique、unique0、priority のいずれかを書いても受理します。 | `ch12/test_illegal_priority_if_second_else_unique_if`, `ch12/test_illegal_unique0_if_else_priority_if`, `ch12/test_illegal_unique_if_else_unique0_if` |
| 12.7.1 | for ループの初期化で、既存の変数に代入してからローカル変数を宣言しても受理します。 | `ch12/test_illegal_for_init_declares_after_existing` |
| 12.7（脚注 18）、6.23 | 型参照を使う for ループ変数の宣言で、var を省略しても受理します。 | `ch12/test_illegal_for_type_reference_without_var` |
| 12.7（脚注 18）、6.23 | モジュールレベルで型参照を使った宣言に、ネット型のキーワードも var もなくても受理します。 | `ch12/test_illegal_net_type_reference_without_net_type` |
| 13.3.2 | 自動タスクの変数を式から読み取る force を受理します。 | `ch13/test_illegal_automatic_task_variable_in_force_expression` |
| 13.3.2 | ノンブロッキング代入の代入内イベント制御に、タスクの自動変数を使っても受理します。 | `ch13/test_illegal_automatic_task_variable_in_nonblocking_event` |
| 14.5 | クロッキングブロックの output または inout 信号に、左辺値にならない式（a + b、a & b）を指定しても受理します。 | `ch14/test_illegal_clocking_inout_expression_not_lvalue`, `ch14/test_illegal_clocking_output_expression_not_lvalue` |
| 14.5, 11.3.6 | クロッキングブロックの入力式に代入演算子を使うと ASSIGNEQEXPR の警告を出しますが、受理します。 | `ch14/test_illegal_clocking_input_expression_with_assignment` |
| 14.16.2 | クロッキングブロックの出力 clockvar に関連付けた変数への手続き的連続代入 assign を受理します。 | `ch14/test_illegal_clocking_output_variable_procedural_assign` |
| 14.16.2 | クロッキングブロックの出力 clockvar に関連付けた変数への force を受理します。 | `ch14/test_illegal_clocking_output_variable_force` |
| 16.8 | あるシーケンスの実引数が別のシーケンスをインスタンス化し、その本体が元のシーケンスをインスタンス化する循環を受理します。 | `ch16/test_illegal_sequence_cycle_through_instance_actual` |
| 16.9.2 | マッチ項目を伴うブール式に goto 反復を適用しても受理します。 | `ch16/test_illegal_repetition_goto_on_match_item` |
| 16.9.4 | グローバルクロッキングを持たない設計で $rising_gclk を受理します。 | `ch16/test_illegal_global_clock_future_function_without_global_clocking` |
| 16.12 | プロパティのローカル変数を参照する無効化条件（int v = 0; disable iff (v != 0)）を受理します。 | `ch16/test_illegal_property_disable_iff_local_variable` |
| 16.12.2, 16.12.22 | 空のマッチを許す b[*0:2] を後件のシーケンスプロパティとして受理します。 | `ch16/test_illegal_plain_sequence_property_empty_match` |
| 22.4 | `` `include `` 行のファイル名に続けて宣言を書いても受理します。 | `ch22/test_illegal_include_line_trailing_code` |
| 22.7 | モジュール内の `` `timescale `` を受理します。 | `ch22/test_illegal_timescale_inside_module` |
| 22.8 | モジュール内の `` `default_nettype `` を受理します。 | `ch22/test_illegal_default_nettype_inside_module` |
| 23.2.2.2 | ネット型の出力ポートに初期値を指定しても受理します。 | `ch23/test_illegal_ansi_output_net_port_initialized` |
| 23.2.2.2 | 非 ANSI 形式と ANSI 形式のポート宣言が混在するポートリストを受理します。 | `ch23/test_illegal_mixed_ansi_and_nonansi_ports` |
| 23.2.2.4 | 非 ANSI 形式の入力ポート宣言にデフォルト値を指定しても受理します。 | `ch23/test_illegal_nonansi_input_port_default` |
| 23.2.4 | 最初の宣言と値が異なる 2 回目の timeprecision 宣言を受理します。 | `ch23/test_illegal_interface_timeprecision_repeat_mismatch` |
| 23.2.4 | 最初の宣言と値が異なる 2 回目の timeunit 宣言を受理します。 | `ch23/test_illegal_module_timeunit_repeat_mismatch` |
| 23.2.4 | パッケージの先頭以外の位置に置いた timeunit を受理します。 | `ch23/test_illegal_package_timeunit_item_without_previous` |
| 23.2.4 | program の先頭以外の位置に置いた timeunit を受理します。 | `ch23/test_illegal_program_timeunit_item_without_previous` |
| 23.3.2.3 | モジュール内で後から宣言する変数への .name 接続を受理します。 | `ch23/test_illegal_implicit_name_port_declared_later` |
| 23.3.3.2 | 変数として宣言した出力ポートに接続された変数への手続き的代入を受理します。 | `ch23/test_illegal_output_port_variable_procedural_write` |
| 23.3.3.2 | 変数として宣言した出力ポートに連接を接続し、その連接に含まれる変数へ連続代入しても受理します。 | `ch23/test_illegal_output_port_concat_continuous_write` |
| 23.9 | 出力ネット名と同じインスタンス名を持つ buf を受理します。 | `ch23/test_illegal_scope_gate_named_as_output_net` |
| 23.10.2.2 | 名前による指定と位置による指定を混在させたパラメータ値の割り当て #(.A(5), 6) を受理します。 | `ch23/test_illegal_parameter_assignment_named_then_ordered` |
| 23.10.2.2 | 括弧を省略した名前によるパラメータ指定 .D を受理します。 | `ch23/test_illegal_named_parameter_without_parentheses` |
| 23.11 | インターフェース内にモジュールを bind しても受理します。許されているのはインターフェースまたはチェッカーのインスタンス化だけです | `ch23/test_illegal_bind_module_into_interface` |
| 23.11 | 型名が bind 文のスコープと対象側のスコープとで異なる型を指す場合も、その型による型パラメータの上書きを受理します。 | `ch23/test_illegal_bind_type_override_not_matching` |
| 25.3 | インスタンス配列の要素または generate ブロックを通る階層参照を、インターフェースポートの実引数として受理します。 | `ch25/test_illegal_interface_port_actual_through_instance_array` |
| 25.7 | タスクを名前だけで import した modport 経由で、引数のデフォルト値を使う呼び出しを受理します。この呼び出しには完全なプロトタイプが必要です | `ch25/test_illegal_modport_import_default_argument_without_prototype` |
| 25.7 | タスクを名前だけで import した modport 経由で、引数を名前で対応付ける呼び出しを受理します。この呼び出しには完全なプロトタイプが必要です | `ch25/test_illegal_modport_import_named_binding_without_prototype` |
| 25.7, 6.22.1 | modport の import プロトタイプで、元の宣言より引数が 1 個少ないものと、引数型 bit signed [0:31] が元の int と一致しないものを受理します。 | `ch25/test_illegal_modport_prototype_argument_count` |
| 25.9 | インターフェース本体の外への階層参照やインターフェースポートを持つインターフェースに対し、仮想インターフェースを宣言しても受理します。 | `ch25/test_illegal_virtual_interface_with_outside_reference` |
| 25.9 | 仮想インターフェース経由で構成要素を読む連続代入、および仮想インターフェース経由でインターフェース内のネットへ書く手続き的代入を受理します。 | `ch25/test_illegal_virtual_interface_component_in_continuous_assign` |
| 26.2 | パッケージ内のネット宣言に伴う代入を受理します。 | `ch26/test_illegal_package_net_declaration_assignment` |
| 26.5, 26.6 | 表 26-1 の import の衝突を受理します。別パッケージから取り込んだ名前やローカル宣言済みの名前の明示的 import、ワイルドカード経由で参照した後のローカル宣言や明示的 import が該当します。名前指定の export で取り込んだ名前を後からローカルに宣言する記述も受理します。 | `ch26/test_illegal_export_named_imports_candidate`, `ch26/test_illegal_search_order_explicit_import_from_second_package` |
| 27.3 | インターフェースの generate ブロック内にある buf ゲートインスタンスを受理します。 | `ch27/test_illegal_generate_interface_block_gate` |
| 30.4.3, 30.4.4.4 | ベクトルまたは部分選択を終点とするエッジ依存の並列パス、およびエッジ依存の ifnone パスを受理します。 | `ch30/test_illegal_edge_parallel_path_vector_destination`, `ch30/test_illegal_ifnone_edge_sensitive_path` |
| 30.4.4.3 | エッジと条件が同一のエッジ依存パスの重複、および終点を部分選択とビット選択で参照するパスを受理します。 | `ch30/test_illegal_specify_edge_path_part_and_bit_select`, `ch30/test_illegal_specify_edge_path_same_edge_and_condition` |
| 31.2 | specify ブロック内での $display 呼び出しを受理します。 | `ch31/test_illegal_system_task_in_specify_block` |

### 両リリースの実行結果（第 2 回）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 38.36.3, 20.10 | vlog_startup_routines から登録した cbError コールバックは、$error が発生させた実行時エラーでも一度も呼ばれません（'cbError calls: 0'）。両リリースともコールバックの登録自体は受理します。 | `ch38/test_vpi_error_callback_runtime_errors` |

### 両リリースが受理した規格違反の設計（第 2 回）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 3.12.1 | どちらも、参照より後に宣言したコンパイル単位の変数に対する `$unit::name` を受理します。`$unit::` は前方参照を許可する記述ではありません。 | `ch3/test_illegal_unit_prefix_forward_reference` |
| 3.14.2.3 | あるモジュールが timeunit または timeprecision を宣言し、別のモジュールにはどの経路からも時間単位が与えられない場合に、警告しか出しません。3.14.2.3 ではエラーです。 | `ch3/test_illegal_time_unit_specified_only_in_some_elements` |
| 5.9.1 | "\1z" を受理し、\1 とそれに続く z として読み取ります。z は 8 進エスケープの数字としても、桁数を省略した 8 進エスケープの直後の文字としても使用できません。 | `ch5/test_illegal_string_octal_escape_z_digit` |
| 6.16 | int 変数の値をキャストせずに string 変数に代入しても受理します。 | `ch6/test_illegal_string_assigned_int_without_cast` |
| 6.16 | 文字列の反復連接 {2{s, k}} に int オペランドを含めても受理します。 | `ch6/test_illegal_string_replication_int_operand` |
| 6.18 | enum の前方 typedef の実体を構造体として定義する場合、generate ブロック内だけで定義する前方 typedef、および最後まで定義しない前方 typedef を受理します。 | `ch6/test_illegal_forward_enum_defined_as_struct`, `ch6/test_illegal_forward_typedef_defined_in_generate_block`, `ch6/test_illegal_forward_typedef_never_defined` |
| 7.10 | 両リリースとも、正の値でなければならないキューの上限に 0 を指定しても受理します。 | `ch7/test_illegal_queue_bound_zero` |
| 8.3 | 1 つのプロパティ宣言に protected local、rand randc、static static の組み合わせを指定しても受理します。 | `ch8/test_illegal_class_property_protected_and_local`, `ch8/test_illegal_class_property_rand_and_randc`, `ch8/test_illegal_class_property_static_twice` |
| 10.6.2 | 両リリースとも、ビットごとに連続代入と手続き的代入が混在する変数に対して force を受理します。 | `ch10/test_illegal_force_mixed_driven_variable` |
| 13.3.2 | 自動タスクの変数を対象とする $dumpvars を受理します。 | `ch13/test_illegal_automatic_task_variable_dumped` |
| 13.4.3 | ローカル宣言の範囲指定の中で別の定数関数を呼ぶ定数関数を受理します。 | `ch13/test_illegal_constant_function_call_in_constant_context` |
| 13.4.3 | 呼び出しより後に宣言されたパラメータを使って定数関数を評価しても受理します。 | `ch13/test_illegal_constant_function_parameter_after_call` |
| 13.4.3 | 空の fork-join_none を含む関数を localparam の初期値で呼び出しても受理します。 | `ch13/test_illegal_constant_function_contains_fork` |
| 13.5 | 出力引数の実引数に a + b を指定しても受理します。Icarus は "I give up on task port" と出力しますが、最後まで実行します | `ch13/test_illegal_output_argument_not_lvalue` |
| 22.12 | `` `line `` と同じ行に行コメントを書いても受理します。 | `ch22/test_illegal_line_directive_trailing_comment` |
| 22.14 | 対応する `` `end_keywords `` を伴わない `` `begin_keywords `` を受理します。 | `ch22/test_illegal_begin_keywords_without_end` |
| 22.14 | 対応する `` `begin_keywords `` を伴わない `` `end_keywords `` を受理します。Icarus Verilog は警告だけを出します。 | `ch22/test_illegal_end_keywords_without_begin` |
| 22.14 | モジュール項目の間の `` `begin_keywords `` を受理します。 | `ch22/test_illegal_begin_keywords_inside_module` |
| 23.3.2.3, 23.3.3.7 | wor ネットと wand ポートを .name で接続しても受理します。表 23-1 で警告に分類されるこの組み合わせは、.name 接続ではエラーになります。 | `ch23/test_illegal_implicit_name_port_dissimilar_net_types` |
| 25.3, 26.4 | ANSI 形式のヘッダーで、パッケージ import の後にパラメータポートリストもポートリストもない宣言を受理します。 | `ch25/test_illegal_interface_header_import_without_port_list`, `ch26/test_illegal_module_header_import_without_port_list` |
| 26.2 | パッケージ内の関数が階層名を使ってモジュールの変数を読む場合や、コンパイル単位のスコープにある項目を読む場合を受理します。 | `ch26/test_illegal_package_hierarchical_reference_to_module`, `ch26/test_illegal_package_refers_to_unit_scope_item` |
| 30.4.4.4 | 同じモジュールパスに ifnone パスと条件なしの単純パスの両方を指定しても受理します。 | `ch30/test_illegal_specify_ifnone_with_unconditional_path` |
| 30.7.4.1 | 既にパス宣言に現れた出力に対して、後でパルス方式を宣言しても受理します。 | `ch30/test_illegal_pulsestyle_ondetect_after_path`, `ch30/test_illegal_pulsestyle_onevent_after_path` |
| 31.7 | specify ブロック内で 2 つの条件信号を組み合わせたタイミングチェック条件を受理します。 | `ch31/test_illegal_timing_condition_two_signals` |

<a id="expected-outputs-that-may-follow-both-releases-rather-than-the-standard"></a>

## 両リリースとは一致するものの規格との整合に疑問が残る期待出力

2026-10-24 に nvc と Lyra と比較したところ、両リリースの実行結果を期待値として記録していたテストが 1 件見つかりました。その期待値は、引用した規格の節とも、期待値の根拠にしていない他のシミュレーターの結果とも整合しないようです。期待値はまだ変更していません。Icarus Verilog または Verilator 独自の挙動から期待値を定めたテストは除外する方針で、このテストはその候補です。

| 規格の節 | テストの期待値と規格の規定 | 出力 | テスト |
| --- | --- | --- | --- |
| 21.4, 21.4.3 | `logic [7:0] m[0:1][0:2]` に対する `$readmemh(file, m, 2, 5)` は、行優先順で 2 番から 5 番まで（`m[0][2]` から `m[1][2]`）のワードを読み込むことを期待値にしています。21.4 では start_addr と finish_addr は非パック配列の最上位次元のアドレスを表し、21.4.3 ではアドレス指定の対象はその次元のワードに限られます。したがって 2 と 5 は `[0:1]` の範囲外です。 | Icarus Verilog 13.0 と Verilator 5.052 の出力は `m[0][2]=11 ... m[1][2]=44`（記録された期待値）です。kirimasim は範囲中のアドレス 2 がメモリの範囲外であると警告し、すべてのワードを `ee` のままにします。Lyra 7e2c604b9ab2 の出力は `m[0][2]=ee` です。nvc はこのテストを構文解析できません。 | `ch21/test_readmemh_address_range` |

2026-10-25に、`:oracle: spec`付きでLyraの結果が一致しなかった194本を再レビューしました。当時は期待出力の新たな誤りは見つからず、診断の正規表現がIcarus VerilogとVerilatorの書式に限定されていた2本を特定し、修正しました（[レビュー](lyra-disagreement-review-20261025.ja.md)）。ただし、そのレビューでの`ch4/test_reactive_region_set_order`の判断には誤りがありました。期待出力は4.5（M111）に反しており、2026-10-31に上流で修正されています（`f0908394`）。

## 2026-10-25 に取り込んだテストで追加したケース

### Icarus Verilog 13.0 の実行結果（取り込んだテスト）

| 規格の節 | 観測した動作 | テスト |
| --- | --- | --- |
| 23.3.3.7（表 23-1）、28.12.4 | ポートで wand または wor ネットと supply ネットを接続すると、強度が異なっても wand または wor のワイヤード論理を適用します。また、supply0 と supply1 を接続すると両方の駆動を残し結果は x になります。表 23-1 では外側のネットと同じ種類の 1 本のネットに統合します。テストで統合した組のうち 6 組で差異がありました。 | `imported/ch23/test_net_port_merge_kinds` |
