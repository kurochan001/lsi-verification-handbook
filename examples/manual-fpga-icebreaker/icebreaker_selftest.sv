// SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
// Board adapter for examples/local-synth-testbench; BTN_N and the main LEDs are active low.
module icebreaker_selftest #(parameter MUTATION = 0) (
    input wire CLK, BTN_N,
    output wire LEDR_N, LEDG_N
);
    // iCE40 configuration initializes these FFs to zero.
    // Assert asynchronously, release through two clocked stages.
    (* async_reg = "true" *) reg [1:0] reset_pipe = 2'b00;
    always @(posedge CLK or negedge BTN_N) begin
        if (!BTN_N) reset_pipe <= 2'b00;
        else reset_pipe <= {reset_pipe[0], 1'b1};
    end
    wire rst_n = reset_pipe[1];

    // Launch exactly once after each reset; the button is not a clock.
    reg started;
    always @(posedge CLK) begin
        if (!rst_n) started <= 1'b0;
        else started <= 1'b1;
    end

    wire busy, done, pass;
    wire [15:0] lfsr, signature;
    wire [8:0] response;
    selftest_harness #(
        .PATTERNS(64), .SEED(16'hace1), .GOLDEN(16'hdca2), .MUTATION(MUTATION)
    ) harness (
        .clk(CLK), .rst_n(rst_n), .start(rst_n && !started),
        .fault_xor(9'd0), .busy(busy), .done(done), .pass(pass),
        .lfsr(lfsr), .response(response), .signature(signature)
    );

    // Both off during reset or execution; a completed verdict persists until reset.
    assign LEDG_N = !(rst_n && done && pass);
    assign LEDR_N = !(rst_n && done && !pass);
endmodule
