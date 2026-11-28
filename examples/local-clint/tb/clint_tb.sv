`timescale 1ns/1ps
module clint_tb;
    parameter HARTS=1, MUTATION=0;
    reg clk=0, rst_n=1, psel=0, penable=0, pwrite=0, tick=0;
    reg [15:0] paddr=0;
    reg [31:0] pwdata=0;
    wire [31:0] prdata;
    wire pready, pslverr;
    wire [63:0] mtime_o;
    wire [1:0] mtip, msip;
    clint #(.HARTS(HARTS), .MUTATION(MUTATION)) dut(.*);
    always #5 clk = ~clk;
    // Goal names in the bit order of the last vector column (see run.py GOALS).
    string goals [0:18];
    integer n, fd, checks=0;
    reg [63:0] v[0:12];
    string vectors, wave;
    task fail(input string label);
        begin $display("CHECK_FAIL %s", label); $fatal(1, "row=%0d", checks); end
    endtask
    initial begin
        goals[0] = "time/tick"; goals[1] = "time/carry"; goals[2] = "time/write";
        goals[3] = "time/write-wins"; goals[4] = "time/wrap"; goals[5] = "cmp/equal";
        goals[6] = "cmp/unsigned"; goals[7] = "cmp/immediate"; goals[8] = "cmp/clear";
        goals[9] = "seq/naive-spurious"; goals[10] = "seq/safe"; goals[11] = "read/torn";
        goals[12] = "read/retry"; goals[13] = "swi/set-clear"; goals[14] = "swi/upper-zero";
        goals[15] = "bus/unmapped"; goals[16] = "bus/misaligned"; goals[17] = "bus/hart-range";
        goals[18] = "reset/values";
        if (!$value$plusargs("VECTORS=%s", vectors) || !$value$plusargs("WAVE=%s", wave)) $fatal(1);
        fd = $fopen(vectors, "r"); if (!fd) $fatal(1);
        $dumpfile(wave); $dumpvars(0, clint_tb);
        while (!$feof(fd)) begin
            n = $fscanf(fd, "%h %h %h %h %h %h %h %h %h %h %h %h %h\n",
                        v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9], v[10], v[11], v[12]);
            if (n != 13) $fatal(1, "bad row");
            @(negedge clk);
            rst_n = v[0]; psel = v[1]; penable = v[2]; pwrite = v[3];
            paddr = v[4]; pwdata = v[5]; tick = v[6];
            // The APB master samples PRDATA and PSLVERR at the end of the access phase.
            #1;
            if (pready !== 1'b1 || pslverr !== v[8][0] || prdata !== v[7][31:0]) fail("CLINT_BUS");
            @(posedge clk); #1;
            if (mtime_o !== v[9]) fail("CLINT_TIME");
            if (mtip !== v[10][1:0] || msip !== v[11][1:0]) fail("CLINT_IRQ");
            for (integer g = 0; g < 19; g = g + 1)
                if (v[12][g]) $display("COVER %s", goals[g]);
            checks = checks + 1;
        end
        $fclose(fd); $display("COUNT steps=%0d", checks); $display("RESULT PASS checks=%0d", checks); $finish;
    end
endmodule
