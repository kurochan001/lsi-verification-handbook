// LIN responder (slave) at the data-link level.  OS clocks per bit, mid-bit
// sampling after a two-flop synchronizer, break threshold of 11 bit times.
// Error codes: 1 sync value, 2 PID parity, 3 checksum, 4 framing, 5 bit error.
module lin_responder #(parameter OS=8, MUTATION=0)(
    input  wire        clk, rst_n,
    input  wire        rx,
    output reg         tx,
    input  wire [5:0]  pub_id, sub_id,
    input  wire [2:0]  pub_len, sub_len,
    input  wire [63:0] pub_data,
    input  wire        lin13,
    output reg         hdr_valid,
    output reg  [5:0]  hdr_id,
    output reg         rx_valid,
    output reg  [63:0] rx_data,
    output reg         tx_done,
    output reg         err,
    output reg  [2:0]  err_code
);
    localparam integer BRK = 11 * OS;
    localparam integer PW = $clog2(OS), DW = $clog2(BRK + 1);
    localparam [PW-1:0] PH_LAST = PW'(OS - 1), PH_HALF = PW'(OS / 2), PH_SYNCED = PW'(3);
    localparam [DW-1:0] DOM_FULL = DW'(BRK), DOM_HIT = DW'(BRK - 1);
    localparam [2:0] IDLE = 3'd0, DELIM = 3'd1, START = 3'd2, BYTE = 3'd3, PUB = 3'd4;
    localparam [1:0] F_SYNC = 2'd0, F_PID = 2'd1, F_DATA = 2'd2, F_CSUM = 2'd3;

    reg rx_s1, rx_s2;
    reg [2:0] state;
    reg [1:0] field;
    reg [PW-1:0] ph;
    reg [DW-1:0] dom;
    reg [3:0] bitn;
    reg [7:0] shreg, sum;
    reg [3:0] count;
    reg [63:0] buffer;
    reg space_pending, in_space;
    wire brk = !rx_s2 && dom == DOM_HIT;

    // Eight-bit sum with end-around carry, as used by both checksum models.
    function automatic [7:0] add(input [7:0] a, input [7:0] b);
        reg [8:0] s;
        begin
            s = a + b;
            add = MUTATION == 3 ? s[7:0] : s[7:0] + {7'd0, s[8]};
        end
    endfunction

    function automatic [7:0] pid_of(input [5:0] id);
        reg p0, p1;
        begin
            p0 = id[0] ^ id[1] ^ id[2] ^ id[4];
            p1 = MUTATION == 1 ? (id[1] ^ id[3] ^ id[4] ^ id[5]) : ~(id[1] ^ id[3] ^ id[4] ^ id[5]);
            pid_of = {p1, p0, id};
        end
    endfunction

    wire classic = lin13 || shreg[5:0] == 6'h3c || shreg[5:0] == 6'h3d;
    wire [7:0] init_sum = (classic || MUTATION == 2) ? 8'd0 : shreg;
    wire [7:0] tbyte_value = count <= {1'b0, pub_len} ? pub_data[8*count +: 8] : ~sum;
    wire tbit = bitn == 0 ? 1'b0 : bitn == 9 ? 1'b1 : tbyte_value[bitn - 1];

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            rx_s1 <= 1; rx_s2 <= 1; tx <= 1; state <= IDLE; field <= F_SYNC;
            ph <= 0; dom <= 0; bitn <= 0; shreg <= 0; sum <= 0; count <= 0;
            buffer <= 0; space_pending <= 0; in_space <= 0;
            hdr_valid <= 0; hdr_id <= 0; rx_valid <= 0; rx_data <= 0; tx_done <= 0;
            err <= 0; err_code <= 0;
        end else begin
            rx_s1 <= rx; rx_s2 <= rx_s1;
            hdr_valid <= 0; rx_valid <= 0; tx_done <= 0; err <= 0;
            dom <= rx_s2 ? 0 : (dom == DOM_FULL ? dom : dom + 1'b1);
            ph <= ph == PH_LAST ? 0 : ph + 1'b1;
            if (brk) begin
                // A break restarts the header from any state.
                state <= DELIM; tx <= 1;
            end else case (state)
                IDLE: ;
                DELIM: if (rx_s2) begin state <= START; field <= F_SYNC; end
                START: if (!rx_s2) begin
                    // The edge reached rx_s2 two clocks after the bit began.
                    state <= BYTE; bitn <= 0; ph <= PH_SYNCED;
                end
                BYTE: if (ph == PH_HALF) begin
                    if (bitn == 0 && rx_s2) state <= START;  // not a start bit
                    else if (bitn != 9) begin
                        if (bitn != 0) shreg <= {rx_s2, shreg[7:1]};
                        bitn <= bitn + 1'b1;
                    end else if (!rx_s2) begin
                        err <= 1; err_code <= 3'd4; state <= IDLE;
                    end else case (field)
                        F_SYNC: if (shreg != 8'h55) begin
                            err <= 1; err_code <= 3'd1; state <= IDLE;
                        end else begin field <= F_PID; state <= START; end
                        F_PID: if (shreg != pid_of(shreg[5:0])) begin
                            err <= 1; err_code <= 3'd2; state <= IDLE;
                        end else begin
                            hdr_valid <= 1; hdr_id <= shreg[5:0];
                            sum <= init_sum; count <= 0;
                            if (shreg[5:0] == pub_id) begin
                                state <= PUB; bitn <= 0; space_pending <= 1; in_space <= 1;
                            end else if (shreg[5:0] == sub_id) begin
                                state <= START; field <= F_DATA; buffer <= 0;
                            end else state <= IDLE;
                        end
                        F_DATA: begin
                            buffer[8*count +: 8] <= shreg; sum <= add(sum, shreg);
                            if (count == {1'b0, sub_len}) field <= F_CSUM;
                            count <= count + 1'b1; state <= START;
                        end
                        default: begin
                            if (shreg == ~sum) begin rx_valid <= 1; rx_data <= buffer; end
                            else begin err <= 1; err_code <= 3'd3; end
                            state <= IDLE;
                        end
                    endcase
                end
                PUB: begin
                    if (ph == 0) begin
                        // One recessive bit of response space, then the bytes back to back.
                        if (space_pending) begin space_pending <= 0; in_space <= 1; end
                        else begin in_space <= 0; tx <= tbit; end
                    end
                    if (ph == PH_HALF && !in_space) begin
                        if (rx_s2 != tx && MUTATION != 4) begin
                            err <= 1; err_code <= 3'd5; tx <= 1; state <= IDLE;
                        end else if (bitn != 9) bitn <= bitn + 1'b1;
                        else begin
                            bitn <= 0;
                            if (count <= {1'b0, pub_len}) sum <= add(sum, tbyte_value);
                            if (count == {1'b0, pub_len} + 4'd1) begin tx_done <= 1; state <= IDLE; end
                            count <= count + 1'b1;
                        end
                    end
                end
                default: state <= IDLE;
            endcase
        end
    end
endmodule
