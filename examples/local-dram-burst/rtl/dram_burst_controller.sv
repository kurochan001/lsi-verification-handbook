// SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
// Teaching DRAM controller: start-up, mode registers, bursts of four beats, and limits that depend
// on the bank group.  One command and one beat of data per clock.  No PHY, strobe or training.
module dram_burst_controller #(
    parameter TRCD = 4, TRP = 3, TRAS = 10, TWR = 4, TRTP = 3, TRRD_S = 2, TRRD_L = 4, TFAW = 14,
    parameter TCCD_S = 4, TCCD_L = 6, TWTR_S = 2, TWTR_L = 4, TURN = 1, TRFC = 12, TREFI = 160,
    parameter TPWR = 12, TXPR = 6, TMRD = 3, TMOD = 6, TZQ = 8, CL = 4, CWL = 3, MUTATION = 0
)(
    input  wire        clk, rst_n,
    // Requests of one burst each.  The commands for the data keep their order.
    input  wire        req_valid, req_write,
    output wire        req_ready,
    input  wire [5:0]  req_addr,        // {row[1:0], bank[1:0], column, group}
    input  wire [31:0] req_data,
    input  wire [3:0]  req_mask,        // 1: this byte is not written
    output wire        resp_valid,
    input  wire        resp_ready,
    output wire [31:0] resp_data,
    output wire        idle,
    // The device
    output reg         cke,
    output reg  [3:0]  cmd,
    output reg         cmd_group,
    output reg  [1:0]  cmd_bank,
    output reg  [3:0]  cmd_addr,
    output wire        dq_oe,
    output wire [7:0]  dq_o,
    output wire        dq_mask,
    input  wire [7:0]  dq_i
);
    localparam [3:0] NOP = 4'd0, ACT = 4'd1, READ = 4'd2, WRITE = 4'd3, PRE = 4'd4, PREA = 4'd5,
                     REF = 4'd6, MRS = 4'd7, ZQCAL = 4'd8;
    localparam integer BURST = 4;

    // Distances from one command to the next.  A timer holds the clocks that are still missing.
    localparam integer D_RCD = MUTATION == 1 ? TRCD - 1 : TRCD;
    localparam integer D_CCD_L = MUTATION == 3 ? TCCD_S : TCCD_L;
    localparam integer D_WTR_S = CWL + BURST + TWTR_S;
    localparam integer D_WTR_L = MUTATION == 4 ? D_WTR_S : CWL + BURST + TWTR_L;
    localparam integer D_WR = MUTATION == 5 ? CWL + TWR : CWL + BURST + TWR;  // from the end of the data
    localparam integer D_RTW = CL + BURST + TURN - CWL;
    localparam integer MODE_CL = MUTATION == 7 ? CL + 1 : CL;

    function automatic [7:0] load(input integer distance);
        load = 8'(distance - 1);
    endfunction
    function automatic [7:0] less(input [7:0] value);
        less = value == 8'd0 ? 8'd0 : value - 8'd1;
    endfunction
    function automatic [7:0] later(input [7:0] a, input [7:0] b);
        later = a > b ? a : b;
    endfunction

    // Start-up: clock enable, mode register 2 (write latency), 0 (read latency), calibration.
    reg [2:0] step;
    reg [7:0] step_wait;
    wire run = step == 3'd4 && step_wait == 8'd0;

    // Requests that wait, the oldest one at 0
    reg [3:0]  q_valid, q_write, q_col;
    reg [1:0]  q_row [0:3];
    reg [2:0]  q_bank [0:3];            // {bank, group}
    reg [31:0] q_data [0:3];
    reg [3:0]  q_mask [0:3];
    wire [2:0] q_count = 3'(q_valid[0]) + 3'(q_valid[1]) + 3'(q_valid[2]) + 3'(q_valid[3]);

    // The state of the banks, and the timers
    reg [7:0] opened;
    reg [1:0] row [0:7];
    reg [7:0] rcd_wait [0:7], pre_wait [0:7], act_wait [0:7];
    reg [7:0] rrd_wait [0:1], ccd_wait [0:1], wtr_wait [0:1];
    reg [7:0] rtw_wait, quiet, faw_wait [0:3];
    reg [8:0] age;
    reg [1:0] owed;

    // Data on its way
    reg [31:0] rd_busy, wr_busy;
    reg [1:0]  rd_beat, wr_beat, wd_in, wd_out, fifo_in, fifo_out;
    reg [31:0] wd_data [0:3];
    reg [3:0]  wd_mask [0:3];
    reg [23:0] rd_part;
    reg [31:0] fifo [0:3];
    reg [2:0]  fifo_count, credit;

    // Which command may be given now
    wire [2:0] head = q_bank[0];
    wire head_open = q_valid[0] && opened[head] && row[head] == q_row[0];
    wire read_room = credit != 3'd0 || MUTATION == 10;
    wire column_ok = head_open && rcd_wait[head] == 0 && ccd_wait[head[0]] == 0 &&
                     (q_write[0] ? rtw_wait == 0 : wtr_wait[head[0]] == 0 && read_room);
    reg [3:0] act_ok, pre_ok;
    reg       taken, all_pre, all_act;
    always @* begin
        for (integer i = 0; i < 4; i = i + 1) begin
            taken = 1'b0;               // an older request still needs this bank
            for (integer j = 0; j < i; j = j + 1) if (q_bank[j] == q_bank[i]) taken = 1'b1;
            act_ok[i] = q_valid[i] && !taken && !opened[q_bank[i]] && act_wait[q_bank[i]] == 0 &&
                        rrd_wait[q_bank[i][0]] == 0 && (faw_wait[3] == 0 || MUTATION == 2);
            pre_ok[i] = q_valid[i] && !taken && opened[q_bank[i]] && row[q_bank[i]] != q_row[i] &&
                        pre_wait[q_bank[i]] == 0;
        end
        all_pre = 1'b1;
        all_act = 1'b1;
        for (integer b = 0; b < 8; b = b + 1) begin
            if (opened[b] && pre_wait[b] != 0) all_pre = 1'b0;
            if (act_wait[b] != 0) all_act = 1'b0;
        end
    end

    always @* begin
        cmd = NOP;
        {cmd_bank, cmd_group} = head;
        cmd_addr = 4'd0;
        if (step != 3'd4) begin
            if (step_wait == 0 && step != 3'd0) begin
                cmd = step == 3'd3 ? ZQCAL : MRS;
                cmd_group = 1'b0;
                cmd_bank = step == 3'd1 ? 2'd2 : 2'd0;
                cmd_addr = step == 3'd1 ? 4'(CWL) : step == 3'd2 ? 4'(MODE_CL) : 4'd0;
            end
        end else if (run && quiet == 0) begin
            if (owed != 0) begin        // a refresh is due: close every bank first
                if (opened != 0) cmd = all_pre ? PREA : NOP;
                else if (all_act) cmd = REF;
            end else if (column_ok) begin
                cmd = q_write[0] ? WRITE : READ;
                cmd_addr = {3'd0, q_col[0]};
            end else begin              // otherwise open or close a bank for the oldest that can use it
                for (integer i = 3; i >= 0; i = i - 1)
                    if (act_ok[i] || pre_ok[i]) begin
                        cmd = act_ok[i] ? ACT : PRE;
                        {cmd_bank, cmd_group} = q_bank[i];
                        cmd_addr = {2'd0, q_row[i]};
                    end
            end
        end
    end

    wire       pop = cmd == READ || cmd == WRITE;
    wire       push = req_valid && req_ready;
    wire [1:0] tail = 2'(q_count - 3'(pop));
    wire [2:0] at = {cmd_bank, cmd_group};
    wire       g = cmd_group;
    // The group is the lowest bit, so that consecutive addresses change it.
    wire [2:0] place = MUTATION == 8 ? {req_addr[2], req_addr[3], req_addr[0]} : {req_addr[3:2], req_addr[0]};
    wire       due = age == 9'(TREFI - 1);

    assign req_ready = run && !q_valid[3];
    assign idle = run && q_valid == 0 && credit == 3'd4 && wr_busy == 0;
    assign resp_valid = fifo_count != 0;
    assign resp_data = fifo[fifo_out];
    assign dq_oe = wr_busy[0];
    assign dq_o = wd_data[wd_out][8 * wr_beat +: 8];
    assign dq_mask = wd_mask[wd_out][wr_beat] && !(MUTATION == 6 && wr_beat == 2'd3);

    always @(posedge clk) begin
        if (!rst_n) begin
            step <= 0; step_wait <= load(TPWR); cke <= 0;
            q_valid <= 0; opened <= 0; age <= 0; owed <= 0; quiet <= 0; rtw_wait <= 0;
            rd_busy <= 0; wr_busy <= 0; rd_beat <= 0; wr_beat <= 0; wd_in <= 0; wd_out <= 0;
            fifo_in <= 0; fifo_out <= 0; fifo_count <= 0; credit <= 3'd4; rd_part <= 0;
            for (integer b = 0; b < 8; b = b + 1) begin rcd_wait[b] <= 0; pre_wait[b] <= 0; act_wait[b] <= 0; end
            for (integer b = 0; b < 2; b = b + 1) begin rrd_wait[b] <= 0; ccd_wait[b] <= 0; wtr_wait[b] <= 0; end
            for (integer b = 0; b < 4; b = b + 1) faw_wait[b] <= 0;
        end else begin
            // Start-up
            if (step_wait != 0) step_wait <= step_wait - 8'd1;
            else case (step)
                3'd0: begin cke <= 1; step <= 1; step_wait <= 8'(TXPR); end
                3'd1: begin step <= 2; step_wait <= load(TMRD); end
                3'd2: begin step <= 3; step_wait <= load(TMOD); end
                3'd3: begin step <= 4; step_wait <= load(TZQ); end
                default: ;
            endcase

            // Requests
            if (pop) begin
                q_valid <= {1'b0, q_valid[3:1]};
                q_write <= {1'b0, q_write[3:1]};
                q_col <= {1'b0, q_col[3:1]};
                for (integer i = 0; i < 3; i = i + 1) begin
                    q_row[i] <= q_row[i + 1]; q_bank[i] <= q_bank[i + 1];
                    q_data[i] <= q_data[i + 1]; q_mask[i] <= q_mask[i + 1];
                end
            end
            if (push) begin
                q_valid[tail] <= 1'b1; q_write[tail] <= req_write; q_col[tail] <= req_addr[1];
                q_row[tail] <= req_addr[5:4]; q_bank[tail] <= place;
                q_data[tail] <= req_data; q_mask[tail] <= req_mask;
            end

            // Timers: count down, then start those of this command
            quiet <= less(quiet);
            rtw_wait <= less(rtw_wait);
            for (integer b = 0; b < 8; b = b + 1) begin
                rcd_wait[b] <= less(rcd_wait[b]); pre_wait[b] <= less(pre_wait[b]); act_wait[b] <= less(act_wait[b]);
            end
            for (integer b = 0; b < 2; b = b + 1) begin
                rrd_wait[b] <= less(rrd_wait[b]); ccd_wait[b] <= less(ccd_wait[b]); wtr_wait[b] <= less(wtr_wait[b]);
            end
            for (integer b = 0; b < 4; b = b + 1) faw_wait[b] <= less(faw_wait[b]);
            case (cmd)
                ACT: begin
                    opened[at] <= 1'b1; row[at] <= cmd_addr[1:0];
                    rcd_wait[at] <= load(D_RCD); pre_wait[at] <= load(TRAS);
                    rrd_wait[g] <= load(TRRD_L); rrd_wait[!g] <= later(less(rrd_wait[!g]), load(TRRD_S));
                    faw_wait[0] <= load(TFAW);
                    for (integer b = 1; b < 4; b = b + 1) faw_wait[b] <= less(faw_wait[b - 1]);
                end
                READ: begin
                    ccd_wait[g] <= load(D_CCD_L); ccd_wait[!g] <= later(less(ccd_wait[!g]), load(TCCD_S));
                    pre_wait[at] <= later(less(pre_wait[at]), load(TRTP));
                    rtw_wait <= load(D_RTW);
                end
                WRITE: begin
                    ccd_wait[g] <= load(D_CCD_L); ccd_wait[!g] <= later(less(ccd_wait[!g]), load(TCCD_S));
                    pre_wait[at] <= later(less(pre_wait[at]), load(D_WR));
                    wtr_wait[g] <= load(D_WTR_L); wtr_wait[!g] <= later(less(wtr_wait[!g]), load(D_WTR_S));
                end
                PRE: begin opened[at] <= 1'b0; act_wait[at] <= load(TRP); end
                PREA: begin
                    opened <= 0;
                    for (integer b = 0; b < 8; b = b + 1) if (opened[b]) act_wait[b] <= load(TRP);
                end
                REF: quiet <= load(TRFC);
                default: ;
            endcase

            // Refresh: the due times keep their distance, however late a refresh was
            if (run) begin
                if (MUTATION == 9) begin
                    if (cmd == REF) begin age <= 0; owed <= 0; end
                    else if (due) owed <= 2'd1;
                    else age <= age + 9'd1;
                end else begin
                    age <= due ? 9'd0 : age + 9'd1;
                    owed <= owed + 2'(due) - 2'(cmd == REF);
                end
            end

            // Write data leaves CWL clocks after its command
            wr_busy <= (wr_busy >> 1) | (cmd == WRITE ? 32'hf << (CWL - 1) : 32'd0);
            if (cmd == WRITE) begin wd_data[wd_in] <= q_data[0]; wd_mask[wd_in] <= q_mask[0]; wd_in <= wd_in + 2'd1; end
            if (dq_oe) begin wr_beat <= wr_beat + 2'd1; if (wr_beat == 2'd3) wd_out <= wd_out + 2'd1; end

            // Read data arrives CL clocks after its command, and has a place kept for it
            rd_busy <= (rd_busy >> 1) | (cmd == READ ? 32'hf << (CL - 1) : 32'd0);
            if (rd_busy[0]) begin
                rd_beat <= rd_beat + 2'd1;
                rd_part <= {dq_i, rd_part[23:8]};
                if (rd_beat == 2'd3) begin fifo[fifo_in] <= {dq_i, rd_part}; fifo_in <= fifo_in + 2'd1; end
            end
            if (resp_valid && resp_ready) fifo_out <= fifo_out + 2'd1;
            fifo_count <= fifo_count + 3'(rd_busy[0] && rd_beat == 2'd3) - 3'(resp_valid && resp_ready);
            credit <= credit - 3'(cmd == READ) + 3'(resp_valid && resp_ready);
        end
    end
endmodule
