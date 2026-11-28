`timescale 1ns/1ps
module lin_tb;
    parameter OS=8, MUTATION=0;
    reg clk=0, rst_n=1, commander=1, lin13=0;
    reg [5:0] pub_id=6'h3f, sub_id=6'h3e;
    reg [2:0] pub_len=0, sub_len=0;
    reg [63:0] pub_data=0;
    wire tx, hdr_valid, rx_valid, tx_done, err;
    wire [5:0] hdr_id;
    wire [63:0] rx_data;
    wire [2:0] err_code;
    // Open-drain bus: dominant (0) wins.
    wire rx = commander & tx;
    lin_responder #(.OS(OS), .MUTATION(MUTATION)) dut(.*);
    always #5 clk = ~clk;
    // Goal names in the bit order of the last vector column (see run.py GOALS).
    string goals [0:18];
    integer n, fd, checks=0, hdr_seen, err_seen, rx_seen, done_seen;
    reg [5:0] id_seen;
    reg [2:0] code_seen;
    reg [63:0] v[0:9];
    string vectors, wave;
    task fail(input string label);
        begin $display("CHECK_FAIL %s", label); $fatal(1, "row=%0d", checks); end
    endtask
    initial begin
        goals[0] = "break/min"; goals[1] = "break/short-ignored"; goals[2] = "break/restart";
        goals[3] = "hdr/valid"; goals[4] = "hdr/sync"; goals[5] = "hdr/parity"; goals[6] = "hdr/other";
        goals[7] = "csum/enhanced"; goals[8] = "csum/classic-diag"; goals[9] = "csum/classic-lin13";
        goals[10] = "csum/carry"; goals[11] = "csum/error"; goals[12] = "resp/publish";
        goals[13] = "resp/subscribe"; goals[14] = "resp/len8"; goals[15] = "resp/interbyte";
        goals[16] = "resp/framing"; goals[17] = "resp/bit-error"; goals[18] = "reset/recovery";
        if (!$value$plusargs("VECTORS=%s", vectors) || !$value$plusargs("WAVE=%s", wave)) $fatal(1);
        fd = $fopen(vectors, "r"); if (!fd) $fatal(1);
        $dumpfile(wave); $dumpvars(0, lin_tb);
        while (!$feof(fd)) begin
            n = $fscanf(fd, "%h %h %h %h %h %h %h %h %h %h\n",
                        v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9]);
            if (n != 10) $fatal(1, "bad row");
            if (v[0] == 2) begin
                // Configuration changes between frames and takes no bit time.
                pub_id = v[1]; pub_len = v[2]; pub_data = v[3]; sub_id = v[4]; sub_len = v[5]; lin13 = v[6];
            end else begin
                @(negedge clk);
                rst_n = v[0] != 0; commander = v[0] == 0 ? 1'b1 : v[1][0];
                hdr_seen = 0; err_seen = 0; rx_seen = 0; done_seen = 0;
                // One row is one bit time: collect the single-cycle pulses over OS clocks.
                repeat (OS) begin
                    @(posedge clk); #1;
                    if (hdr_valid) begin hdr_seen = hdr_seen + 1; id_seen = hdr_id; end
                    if (err) begin err_seen = err_seen + 1; code_seen = err_code; end
                    if (rx_valid) rx_seen = rx_seen + 1;
                    if (tx_done) done_seen = done_seen + 1;
                end
                if (tx !== v[2][0]) fail("LIN_TX");
                if (hdr_seen != v[3] || (v[3] && id_seen !== v[4][5:0])) fail("LIN_HDR");
                if (err_seen != (v[5] != 0) || (v[5] != 0 && code_seen !== v[5][2:0])) begin
                    if (v[5] == 5 || (err_seen && code_seen == 5)) fail("LIN_BIT");
                    else if (v[5] == 3 || (err_seen && code_seen == 3)) fail("LIN_CSUM");
                    else fail("LIN_ERR");
                end
                if (rx_seen != v[6] || (v[6] && rx_data !== v[7]) || done_seen != v[8]) fail("LIN_DATA");
                for (integer g = 0; g < 19; g = g + 1)
                    if (v[9][g]) $display("COVER %s", goals[g]);
            end
            checks = checks + 1;
        end
        $fclose(fd); $display("COUNT steps=%0d", checks); $display("RESULT PASS checks=%0d", checks); $finish;
    end
endmodule
