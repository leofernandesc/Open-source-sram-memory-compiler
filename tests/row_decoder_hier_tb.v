`timescale 1ns/1ps
`default_nettype none

module row_decoder_hier_tb;
    reg [2:0] addr8;
    reg [3:0] addr16;
    reg [4:0] addr32;
    reg enable;
    wire [7:0] dec8;
    wire [15:0] dec16;
    wire [31:0] dec32;
    integer i;

    row_decoder_hier #(.ADDR_BITS(3)) d8 (
        .ADDR_Q(addr8), .EVAL_EN(enable), .DEC(dec8));
    row_decoder_hier #(.ADDR_BITS(4)) d16 (
        .ADDR_Q(addr16), .EVAL_EN(enable), .DEC(dec16));
    row_decoder_hier #(.ADDR_BITS(5)) d32 (
        .ADDR_Q(addr32), .EVAL_EN(enable), .DEC(dec32));

    initial begin
        for (i = 0; i < 32; i = i + 1) begin
            addr8 = i % 8;
            addr16 = i % 16;
            addr32 = i;
            enable = 0;
            #1;
            if (dec8 !== 8'b0 || dec16 !== 16'b0 || dec32 !== 32'b0)
                $fatal(1, "precharge/disabled output at address %0d", i);
            enable = 1;
            #1;
            if (dec8 !== (8'b1 << addr8) ||
                dec16 !== (16'b1 << addr16) || dec32 !== (32'b1 << addr32))
                $fatal(1, "row mapping at address %0d", i);
        end
        $display("PASS: exhaustive logical 8x8, 16x8 and 32x8 row selection");
        $finish;
    end
endmodule
`default_nettype wire
