`timescale 1ns/1ps
`default_nettype none

// Logical candidate for the 8-, 16- and 32-row decoders. The selected 4-row
// electrical cell, predecode gates, wordline loads and physical timing are
// deliberately outside this view.
module row_decoder_hier #(
    parameter integer ADDR_BITS = 3,
    parameter integer ROWS = (1 << ADDR_BITS)
) (
    input wire [ADDR_BITS-1:0] ADDR_Q,
    input wire EVAL_EN,
    output wire [ROWS-1:0] DEC
);
    wire [3:0] low_dec;
    wire [(ROWS/4)-1:0] high_dec;

    row_decoder_2to4 low_bank (
        .ADDR_Q(ADDR_Q[1:0]),
        .EVAL_EN(EVAL_EN),
        .DEC(low_dec)
    );

    genvar group, lane;
    generate
        for (group = 0; group < ROWS/4; group = group + 1) begin : upper
            assign high_dec[group] = (ADDR_Q[ADDR_BITS-1:2] == group);
            for (lane = 0; lane < 4; lane = lane + 1) begin : lower
                assign DEC[4*group+lane] = high_dec[group] & low_dec[lane];
            end
        end
    endgenerate
endmodule
`default_nettype wire
