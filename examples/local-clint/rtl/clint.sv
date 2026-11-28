// SiFive CLINT compatible layout: MSIP at 0x0000+4h, MTIMECMP at 0x4000+8h,
// MTIME at 0xBFF8.  32-bit APB accesses only.  Teaching model: MTIMECMP is
// reset to all ones (the ACLINT specification leaves it unknown).
module clint #(parameter HARTS=1, MUTATION=0)(
    input  wire        clk, rst_n,
    input  wire        psel, penable, pwrite,
    input  wire [15:0] paddr,
    input  wire [31:0] pwdata,
    output reg  [31:0] prdata,
    output wire        pready,
    output reg         pslverr,
    input  wire        tick,
    output wire [63:0] mtime_o,
    output reg  [1:0]  mtip,
    output wire [1:0]  msip
);
    reg [63:0] mtime;
    reg [63:0] mtimecmp [0:1];
    reg [31:0] msip_r [0:1];
    wire access = psel && penable;
    wire is_msip = paddr[15:3] == 13'd0;
    wire is_cmp  = paddr[15:4] == 12'h400;
    wire is_time = paddr[15:3] == 13'h17ff;
    wire [0:0] msip_hart = paddr[2];
    wire [0:0] cmp_hart = paddr[3];
    wire aligned = paddr[1:0] == 2'b00;
    // Hart 1 exists only when HARTS is 2.
    wire hit = aligned && ((is_msip && (HARTS > 1 || !msip_hart)) ||
                           (is_cmp && (HARTS > 1 || !cmp_hart)) || is_time);
    wire time_write = access && pwrite && hit && is_time;

    assign pready = 1'b1;
    assign mtime_o = mtime;
    assign msip[0] = msip_r[0][0];
    assign msip[1] = HARTS > 1 ? msip_r[1][0] : 1'b0;

    always @* begin
        prdata = 32'd0;
        pslverr = access && !hit;
        if (access && !pwrite && hit) begin
            if (is_msip) prdata = msip_r[msip_hart];
            else if (is_cmp) prdata = paddr[2] ? mtimecmp[cmp_hart][63:32] : mtimecmp[cmp_hart][31:0];
            else prdata = paddr[2] ? mtime[63:32] : mtime[31:0];
        end
    end

    // MTIP is a level: it follows the current registers in the same cycle.
    always @* begin
        for (integer h = 0; h < 2; h = h + 1) begin
            if (h >= HARTS) mtip[h] = 1'b0;
            else if (MUTATION == 1) mtip[h] = $signed(mtime) >= $signed(mtimecmp[h]);
            else if (MUTATION == 3) mtip[h] = mtime > mtimecmp[h];
            else mtip[h] = mtime >= mtimecmp[h];
        end
    end

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            mtime <= 64'd0;
            mtimecmp[0] <= {64{1'b1}}; mtimecmp[1] <= {64{1'b1}};
            msip_r[0] <= 32'd0; msip_r[1] <= 32'd0;
        end else begin
            // A software write of either half wins over the same-cycle tick.
            if (time_write) begin
                if (paddr[2]) mtime[63:32] <= pwdata;
                else mtime[31:0] <= pwdata;
            end else if (tick) begin
                if (MUTATION == 2) mtime[31:0] <= mtime[31:0] + 32'd1;
                else mtime <= mtime + 64'd1;
            end
            if (access && pwrite && hit && is_cmp) begin
                if (paddr[2]) mtimecmp[cmp_hart][63:32] <= pwdata;
                else mtimecmp[cmp_hart][31:0] <= pwdata;
            end
            if (access && pwrite && hit && is_msip)
                msip_r[msip_hart] <= MUTATION == 4 ? pwdata : {31'd0, pwdata[0]};
        end
    end
endmodule
