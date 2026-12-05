`timescale 1ps/1ps
// Closes the SAR logic of local-rnm-sar-adc through a kirimaspice circuit with the kirimasim-ams
// VPI bridge, and checks every pin and the comparator answer on every clock.
//
// The bridge connects objects directly inside this module by name:
//   d5..d0, sample  one-bit D/A inputs (the DAC code and the sampling switch)
//   above           the A/D output of the comparator, written by the bridge
//   vin_v           drives the independent source Vin (+ams_drive)
//   dac_v, hold_v   receive the DAC output and the held input (+ams_probe)
// kirimasim has no command-line parameter override, so the clock period and the mutation of the
// SAR logic are macros, defined the same way for both hosts.
`ifndef AMS_PERIOD_PS
`define AMS_PERIOD_PS 20000
`endif
`ifndef AMS_MUTATION
`define AMS_MUTATION 0
`endif
module ams_sar_tb;
    localparam integer BITS = 6;
    localparam integer HALF = `AMS_PERIOD_PS / 2;

    reg clk = 1'b0;
    always #HALF clk = ~clk;

    reg rst_n = 1'b0, start = 1'b0;
    reg above;
    real vin_v = 0.0;
    real dac_v = 0.0, hold_v = 0.0;
    wire start_ready, sample, busy, done;
    wire [BITS-1:0] dac_code, result;
    wire d5 = dac_code[5];
    wire d4 = dac_code[4];
    wire d3 = dac_code[3];
    wire d2 = dac_code[2];
    wire d1 = dac_code[1];
    wire d0 = dac_code[0];

    sar_logic #(.BITS(BITS), .MUTATION(`AMS_MUTATION)) dut(
        .clk(clk), .rst_n(rst_n), .start(start), .cmp(above), .start_ready(start_ready),
        .sample(sample), .dac_code(dac_code), .busy(busy), .done(done), .result(result));

    string vector_path, trace_path, probe_path, wave_path;
    integer input_fd, output_fd, fields, cycles = 0, planned;
    integer probe_fd = 0;
    reg [31:0] row [0:10];

    // Each value the bridge writes, with its time, as exact bits for the independent check.
    always @(dac_v) if (probe_fd != 0) $fdisplay(probe_fd, "dac %0d %h", $time, $realtobits(dac_v));
    always @(hold_v) if (probe_fd != 0) $fdisplay(probe_fd, "hold %0d %h", $time, $realtobits(hold_v));

    task fail(input string label);
        begin
            $display("CHECK_FAIL %s", label);
            $fatal(1, "cycle %0d", cycles);
        end
    endtask

    initial begin
        if (!$value$plusargs("VECTORS=%s", vector_path) ||
            !$value$plusargs("CSV=%s", trace_path) ||
            !$value$plusargs("PROBES=%s", probe_path) ||
            !$value$plusargs("CHECKS=%d", planned))
            $fatal(1, "missing run arguments");
        if ($value$plusargs("WAVE=%s", wave_path)) begin
            $dumpfile(wave_path);
            $dumpvars(0, ams_sar_tb);
        end
        input_fd = $fopen(vector_path, "r");
        output_fd = $fopen(trace_path, "w");
        probe_fd = $fopen(probe_path, "w");
        if (!input_fd || !output_fd || !probe_fd) $fatal(1, "cannot open run files");
        $fdisplay(output_fd, "cycle,ready,sample,dac,busy,done,result,cmp");
        while (!$feof(input_fd)) begin
            fields = $fscanf(input_fd, "%h %h %h %h %h %h %h %h %h %h %h\n",
                row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9],
                row[10]);
            if (fields != 11) $fatal(1, "bad vector row");
            @(negedge clk);
            rst_n = row[0][0];
            start = row[1][0];
            vin_v = $itor($signed(row[2])) * 1.0e-6;
            @(posedge clk);
            #1;
            // The comparator answer first: it was formed before this edge, so a difference here
            // is analog. A logic error shows in the pins that follow from a matching answer.
            if (row[10][0] && above !== row[9][0]) fail("AMS_CMP");
            if (^{start_ready, sample, dac_code, busy, done, result} === 1'bx) fail("SAR_UNKNOWN");
            if (start_ready !== row[3][0]) fail("SAR_READY");
            if (sample !== row[4][0]) fail("SAR_SAMPLE");
            if (busy !== row[6][0]) fail("SAR_BUSY");
            if (dac_code !== row[5][BITS-1:0]) fail("SAR_DAC");
            if (done !== row[7][0]) fail("SAR_DONE");
            if (result !== row[8][BITS-1:0]) fail("SAR_RESULT");
            $fdisplay(output_fd, "%0d,%b,%b,%0d,%b,%b,%0d,%b", cycles, start_ready, sample,
                dac_code, busy, done, result, above);
            cycles = cycles + 1;
        end
        if (cycles != planned) $fatal(1, "completion count differs");
        $fclose(input_fd);
        $fclose(output_fd);
        $fclose(probe_fd);
        probe_fd = 0;
        $display("COUNT steps=%0d", cycles);
        $display("RESULT PASS checks=%0d", cycles);
        $finish;
    end
endmodule
