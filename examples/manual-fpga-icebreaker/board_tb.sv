`timescale 1ns/1ps
// SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
// Black-box check of the board interface, reusable with a mapped netlist.
module board_tb #(parameter MUTATION = 0, parameter EXPECT_PASS = 1);
    reg CLK = 0;
    reg BTN_N = 1;
    wire LEDR_N, LEDG_N;
    always #5 CLK = ~CLK; // Functional timing only, not the physical 12 MHz clock.
`ifdef MAPPED_NETLIST
    icebreaker_selftest dut (.CLK(CLK), .BTN_N(BTN_N), .LEDR_N(LEDR_N), .LEDG_N(LEDG_N));
`else
    icebreaker_selftest #(.MUTATION(MUTATION)) dut (
        .CLK(CLK), .BTN_N(BTN_N), .LEDR_N(LEDR_N), .LEDG_N(LEDG_N));
`endif

    task check_leds(input [1:0] expected);
        begin
            if ({LEDR_N, LEDG_N} !== expected)
                $fatal(1, "FPGA_LED expected=%b actual=%b", expected, {LEDR_N, LEDG_N});
        end
    endtask

    task press_reset;
        begin
            @(negedge CLK); BTN_N = 0;
            repeat (4) begin
                @(posedge CLK); #1; check_leds(2'b11);
            end
            @(negedge CLK); BTN_N = 1;
        end
    endtask

    task check_run;
        integer i;
        reg [1:0] verdict;
        begin
            verdict = EXPECT_PASS ? 2'b10 : 2'b01;
            // Two reset-release edges, one start edge, 64 issued patterns,
            // then the final response is absorbed on edge 68.
            for (i = 1; i <= 67; i = i + 1) begin
                @(posedge CLK); #1; check_leds(2'b11);
            end
            @(posedge CLK); #1; check_leds(verdict);
            // Verify that the result persists without an unintended restart.
            repeat (80) begin
                @(posedge CLK); #1; check_leds(verdict);
            end
        end
    endtask

    initial begin
        press_reset;
        check_run;
        // Restart after completion, then interrupt an in-progress run.
        press_reset;
        repeat (10) begin
            @(posedge CLK); #1; check_leds(2'b11);
        end
        press_reset;
        check_run;
        $display("PASS FPGA_BOARD expected_pass=%0d", EXPECT_PASS);
        $finish;
    end

    initial begin
        #10000;
        $fatal(1, "FPGA_TIMEOUT");
    end
endmodule
