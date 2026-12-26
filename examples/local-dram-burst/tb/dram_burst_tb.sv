`timescale 1ns/1ps
// The device and the rules are written from the README, with absolute clock numbers.
// They share neither timers nor code with the controller.
module dram_burst_tb;
    parameter TRCD = 4, TRP = 3, TRAS = 10, TWR = 4, TRTP = 3, TRRD_S = 2, TRRD_L = 4, TFAW = 14;
    parameter TCCD_S = 4, TCCD_L = 6, TWTR_S = 2, TWTR_L = 4, TURN = 1, TRFC = 12, TREFI = 160;
    parameter TPWR = 12, TXPR = 6, TMRD = 3, TMOD = 6, TZQ = 8, CL = 4, CWL = 3, MUTATION = 0;
    // What the controller is told.  The self-tests make one of them smaller than its limit.
    parameter D_TRCD = TRCD, D_TRP = TRP, D_TRAS = TRAS, D_TWR = TWR, D_TRTP = TRTP, D_TRRD_S = TRRD_S;
    parameter D_TRRD_L = TRRD_L, D_TFAW = TFAW, D_TCCD_S = TCCD_S, D_TCCD_L = TCCD_L, D_TWTR_S = TWTR_S;
    parameter D_TWTR_L = TWTR_L, D_TURN = TURN, D_TRFC = TRFC, D_TPWR = TPWR, D_TXPR = TXPR, D_TMRD = TMRD;
    parameter D_TMOD = TMOD, D_TZQ = TZQ;
    // For the self-tests: without the comparison of the place, and with a list of the commands
    parameter CHECK_PLACE = 1, TRACE = 0;

    localparam [3:0] NOP = 4'd0, ACT = 4'd1, READ = 4'd2, WRITE = 4'd3, PRE = 4'd4, PREA = 4'd5,
                     REF = 4'd6, MRS = 4'd7, ZQCAL = 4'd8;
    localparam integer BURST = 4, NEVER = -100000;
    localparam integer LATE = TRAS + CWL + BURST + TWR + TRP + 2;                       // how late a refresh may be
    localparam integer SLOW = 4 * (TRAS + TRP + TRCD + TWR + CWL + CL + 8) + TRFC;      // how long a request may wait

    reg clk = 0, rst_n = 0, req_valid = 0, req_write = 0, resp_ready = 1;
    reg [5:0] req_addr = 0;
    reg [31:0] req_data = 0;
    reg [3:0] req_mask = 0;
    reg [7:0] dq_i = 0;
    wire req_ready, resp_valid, idle, cke, cmd_group, dq_oe, dq_mask;
    wire [31:0] resp_data;
    wire [3:0] cmd, cmd_addr;
    wire [1:0] cmd_bank;
    wire [7:0] dq_o;
    dram_burst_controller #(
        .TRCD(D_TRCD), .TRP(D_TRP), .TRAS(D_TRAS), .TWR(D_TWR), .TRTP(D_TRTP), .TRRD_S(D_TRRD_S), .TRRD_L(D_TRRD_L),
        .TFAW(D_TFAW), .TCCD_S(D_TCCD_S), .TCCD_L(D_TCCD_L), .TWTR_S(D_TWTR_S), .TWTR_L(D_TWTR_L), .TURN(D_TURN),
        .TRFC(D_TRFC), .TREFI(TREFI), .TPWR(D_TPWR), .TXPR(D_TXPR), .TMRD(D_TMRD), .TMOD(D_TMOD), .TZQ(D_TZQ),
        .CL(CL), .CWL(CWL), .MUTATION(MUTATION)) dut(.*);
    always #5 clk = ~clk;

    string vectors, wave;
    reg [63:0] v [0:7];
    integer fd, n, now = 0, rows = 0, requests = 0;
    reg failed = 0;
    task fail(input string label);
        if (!failed) begin failed = 1; $display("CHECK_FAIL %s", label); $fatal(1, "row=%0d clock=%0d", rows, now); end
    endtask
    task goal(input string name); if (!failed) $display("COVER %s", name); endtask
    // Two commands `least` clocks apart or more.  The goal says that the limit itself was reached.
    task limit(input string label, input string name, input integer since, input integer least);
        if (now - since < least) fail(label);
        else if (now - since == least) goal({"limit/", name});
    endtask

    // The device: mode registers, open rows, storage, and the data it drives or expects in each clock
    integer dev_cl, dev_cwl, open_row [0:7], opens;
    reg [7:0] mem [0:255];              // {row, bank, group, column, beat}
    reg [7:0] drive [0:63], take_at [0:63];
    reg [63:0] driving, taking;
    // The times of the commands
    integer release_at, cke_at, mrs_at, mrs_count, zq_at, ref_at, ref_count;
    integer act_at [0:7], pre_at [0:7], rd_at [0:7], wr_at [0:7];
    integer act_group [0:1], col_group [0:1], wr_group [0:1], read_at, acts [0:3];
    // Requests that wait for their command, and reads that wait for their answer
    reg [6:0] wait_req [0:7];           // {write, address}
    reg [31:0] want_data [0:15];
    integer want_hold [0:15], req_in, req_out, want_in, want_out, waited, hold_left;
    reg hold_known;

    integer b, g, o, s, i, k;
    task clear;                         // what a reset does to the device and to the books
        begin
            release_at = now + 1; cke_at = NEVER; mrs_at = NEVER; zq_at = NEVER; ref_at = NEVER;
            mrs_count = 0; ref_count = 0; dev_cl = -1; dev_cwl = -1; read_at = NEVER; opens = 0;
            driving = 0; taking = 0; req_in = 0; req_out = 0; want_in = 0; want_out = 0; waited = 0; hold_known = 0;
            for (i = 0; i < 8; i = i + 1) begin
                open_row[i] = -1; act_at[i] = NEVER; pre_at[i] = NEVER; rd_at[i] = NEVER; wr_at[i] = NEVER;
            end
            for (i = 0; i < 2; i = i + 1) begin act_group[i] = NEVER; col_group[i] = NEVER; wr_group[i] = NEVER; end
            for (i = 0; i < 4; i = i + 1) acts[i] = NEVER;
            for (i = 0; i < 256; i = i + 1) mem[i] = 0;
        end
    endtask

    task check_start_up;
        begin
            if (cke === 1'b1 && cke_at == NEVER) begin
                cke_at = now;
                limit("DRAM_INIT", "power", release_at, TPWR);
            end
            if (cke_at != NEVER && cke !== 1'b1) fail("DRAM_INIT");
            if (cmd != NOP && cke_at == NEVER) fail("DRAM_INIT");
            // Until the calibration is over there are no requests, and only these three commands in this order
            if (cmd == MRS) begin
                if (opens != 0 || zq_at != NEVER) fail("DRAM_INIT");
                if (mrs_count == 0) limit("DRAM_INIT", "xpr", cke_at, TXPR); else limit("DRAM_INIT", "mrd", mrs_at, TMRD);
                if (mrs_count == 0 && cmd_bank != 2'd2 || mrs_count == 1 && cmd_bank != 2'd0 || mrs_count > 1) fail("DRAM_INIT");
                if (cmd_bank == 2'd2) dev_cwl = int'(cmd_addr);
                if (cmd_bank == 2'd0) dev_cl = int'(cmd_addr);
                mrs_count = mrs_count + 1; mrs_at = now;
            end else if (cmd == ZQCAL) begin
                if (mrs_count != 2 || zq_at != NEVER) fail("DRAM_INIT");
                limit("DRAM_INIT", "mod", mrs_at, TMOD);
                zq_at = now; goal("init/order");
            end else if (cmd != NOP || req_ready === 1'b1) begin
                if (zq_at == NEVER) fail("DRAM_INIT"); else limit("DRAM_INIT", "zq", zq_at, TZQ);
            end
        end
    endtask

    task check_column;                  // READ and WRITE
        begin
            if (open_row[b] < 0) fail("DRAM_STATE");
            limit("LIMIT_RCD", "rcd", act_at[b], TRCD);
            limit("LIMIT_CCD", "ccd-l", col_group[g], TCCD_L);
            limit("LIMIT_CCD", "ccd-s", col_group[o], TCCD_S);
            if (req_in == req_out) fail("DRAM_PLACE");
            else begin
                // The commands for the data keep the order of the requests, so each one has to stand for the oldest.
                s = int'(wait_req[req_out % 8]);
                if (cmd != (s / 64 != 0 ? WRITE : READ)) fail("DRAM_PLACE");
                if (CHECK_PLACE != 0 && (open_row[b] != (s / 16) % 4 || b != ((s / 4) % 4) * 2 + s % 2 || int'(cmd_addr) != (s / 2) % 2))
                    fail("DRAM_PLACE");
                req_out = req_out + 1; waited = 0;
            end
            col_group[g] = now;
            k = open_row[b] * 64 + b * 8 + int'(cmd_addr[0]) * 4;
            if (cmd == READ) begin
                limit("LIMIT_WTR", "wtr-l", wr_group[g] + CWL + BURST, TWTR_L);
                limit("LIMIT_WTR", "wtr-s", wr_group[o] + CWL + BURST, TWTR_S);
                if (dev_cl < 1) fail("DRAM_INIT");
                else for (i = 0; i < BURST; i = i + 1) begin
                    driving[(now + dev_cl + i) % 64] = 1; drive[(now + dev_cl + i) % 64] = mem[k + i];
                end
                rd_at[b] = now; read_at = now;
            end else begin
                limit("LIMIT_RTW", "rtw", read_at, CL + BURST + TURN - CWL);
                if (dev_cwl < 1) fail("DRAM_INIT");
                else for (i = 0; i < BURST; i = i + 1) begin
                    taking[(now + dev_cwl + i) % 64] = 1; take_at[(now + dev_cwl + i) % 64] = 8'(k + i);
                end
                wr_at[b] = now; wr_group[g] = now;
            end
        end
    endtask

    task check_command;
        begin
            b = int'({cmd_bank, cmd_group}); g = int'(cmd_group); o = 1 - g;
            if (^{cke, cmd} === 1'bx) fail("DRAM_STATE");
            if (TRACE != 0 && cmd != NOP) $display("TRACE %0d %0d %0d %0d", now, cmd, b, cmd_addr);
            check_start_up;
            if (cmd != NOP && cmd != MRS && cmd != ZQCAL) limit("LIMIT_RFC", "rfc", ref_at, TRFC);
            case (cmd)
                NOP, MRS, ZQCAL: ;
                ACT: begin
                    if (open_row[b] >= 0) fail("DRAM_STATE");
                    limit("LIMIT_RP", "rp", pre_at[b], TRP);
                    limit("LIMIT_RRD", "rrd-l", act_group[g], TRRD_L);
                    limit("LIMIT_RRD", "rrd-s", act_group[o], TRRD_S);
                    limit("LIMIT_FAW", "faw", acts[0], TFAW);
                    for (i = 0; i < 3; i = i + 1) acts[i] = acts[i + 1];
                    acts[3] = now; act_at[b] = now; act_group[g] = now;
                    if (req_in != req_out && b != (int'(wait_req[req_out % 8][3:2]) * 2 + int'(wait_req[req_out % 8][0]))) goal("bank/ahead");
                    goal("row/closed");
                    open_row[b] = int'(cmd_addr[1:0]); opens = opens + 1;
                end
                READ, WRITE: begin
                    if (rd_at[b] > act_at[b] || wr_at[b] > act_at[b]) goal("row/hit");
                    check_column;
                end
                PRE, PREA: for (k = 0; k < 8; k = k + 1) if (open_row[k] >= 0 && (cmd == PREA || k == b)) begin
                    limit("LIMIT_RAS", "ras", act_at[k], TRAS);
                    limit("LIMIT_RTP", "rtp", rd_at[k], TRTP);
                    limit("LIMIT_WR", "wr", wr_at[k] + CWL + BURST, TWR);
                    open_row[k] = -1; opens = opens - 1; pre_at[k] = now;
                    if (cmd == PREA) goal("refresh/close-all"); else goal("row/conflict");
                end
                REF: begin
                    if (opens != 0) fail("DRAM_STATE");
                    for (k = 0; k < 8; k = k + 1) if (now - pre_at[k] < TRP) fail("LIMIT_RP");
                    ref_at = now; ref_count = ref_count + 1;
                    if (req_in != req_out) goal("refresh/with-requests"); else goal("refresh/quiet");
                    if (resp_valid && !resp_ready) goal("refresh/held-response");
                    if (ref_count == 8) goal("refresh/eight");
                end
                default: fail("DRAM_STATE");
            endcase
            // The n-th refresh belongs to the n-th interval since the start.  A distance alone would hide a drift.
            if (zq_at != NEVER && now > zq_at + TZQ + (ref_count + 1) * TREFI + LATE) fail("DRAM_REFRESH");
        end
    endtask

    task check_data;
        begin
            i = now % 64;
            if (dq_oe !== taking[i]) fail("DRAM_BUS");
            if (dq_oe && driving[i]) fail("DRAM_BUS");
            if (taking[i] && !failed) begin
                if (^{dq_mask, dq_o} === 1'bx) fail("DRAM_BUS");
                if (!dq_mask) mem[take_at[i]] = dq_o;
            end
            driving[i] = 0; taking[i] = 0;
        end
    endtask

    task check_response;
        if (resp_valid !== 1'b0) begin
            if (want_in == want_out || resp_data !== want_data[want_out % 16]) fail("DRAM_DATA");
            if (!resp_ready) goal("response/hold");
            else begin want_out = want_out + 1; hold_known = 0; end
        end
    endtask

    // One clock with the inputs that the caller has set
    task cycle;
        begin
            dq_i = driving[now % 64] ? drive[now % 64] : 8'hxx;
            #1;
            // The answer at the front waits for the clocks that its request has asked for.
            if (resp_valid === 1'b1 && !hold_known && want_in != want_out) begin hold_left = want_hold[want_out % 16]; hold_known = 1; end
            resp_ready = !(hold_known && hold_left > 0);
            if (hold_known && hold_left > 0) hold_left = hold_left - 1;
            #1;
            if (!rst_n) clear;
            else begin
                check_data;
                check_command;
                check_response;
                waited = req_in == req_out || (resp_valid && !resp_ready) ? 0 : waited + 1;
                if (waited > SLOW) fail("DRAM_PROGRESS");
                if (req_valid && !req_ready && zq_at != NEVER) goal("queue/full");
                if (want_in - want_out > 3 && resp_valid && !resp_ready) goal("response/full");
            end
            @(posedge clk); #1; now = now + 1;
            @(negedge clk);
        end
    endtask

    task request;
        begin
            req_valid = 1; req_write = v[1][0]; req_addr = v[2][5:0]; req_data = v[3][31:0]; req_mask = v[4][3:0];
            #1;
            while (req_ready !== 1'b1 && !failed) cycle;
            wait_req[req_in % 8] = {req_write, req_addr}; req_in = req_in + 1; requests = requests + 1;
            if (!req_write) begin want_data[want_in % 16] = v[7][31:0]; want_hold[want_in % 16] = int'(v[6]); want_in = want_in + 1; end
            else if (req_mask == 0) goal("mask/none"); else if (req_mask == 4'hf) goal("mask/all"); else goal("mask/part");
            cycle;
            req_valid = 0;
            repeat (int'(v[5])) cycle;
        end
    endtask

    task drain;
        begin
            i = 0; #1;
            for (n = 0; n < 4 * SLOW && !(idle === 1'b1 && want_in == want_out && req_in == req_out) && !failed; n = n + 1) cycle;
            if (idle !== 1'b1 || want_in != want_out || req_in != req_out || taking != 0) fail("DRAM_PROGRESS");
        end
    endtask

    initial begin
        if (!$value$plusargs("VECTORS=%s", vectors) || !$value$plusargs("WAVE=%s", wave)) $fatal(1, "arguments required");
        fd = $fopen(vectors, "r"); if (fd == 0) $fatal(1, "missing input");
        $dumpfile(wave); $dumpvars(0, dram_burst_tb);
        clear; @(negedge clk);
        while (!$feof(fd) && !failed) begin
            n = $fscanf(fd, "%h %h %h %h %h %h %h %h\n", v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]);
            if (n != 8) $fatal(1, "bad row");
            case (v[0])
                0: request;
                1: repeat (int'(v[5])) cycle;
                2: begin                    // a reset of two clocks
                    if (zq_at == NEVER && cke_at != NEVER) goal("reset/start-up");
                    if (req_in != req_out || want_in != want_out) goal("reset/traffic");
                    rst_n = 0; req_valid = 0; cycle; cycle; rst_n = 1;
                end
                3: drain;
                default: $fatal(1, "bad row");
            endcase
            rows = rows + 1;
        end
        $fclose(fd);
        if (!failed) begin
            $display("COUNT requests=%0d", requests); $display("COUNT steps=%0d", rows);
            $display("RESULT PASS checks=%0d", rows); $finish;
        end
    end
endmodule
