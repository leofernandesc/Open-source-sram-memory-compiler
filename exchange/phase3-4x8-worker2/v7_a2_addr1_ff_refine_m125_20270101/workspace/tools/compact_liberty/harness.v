module harness(input CLK, CSb, OEb, WEb, input [1:0] ADDR, inout [7:0] DATA,
               inout VDD, VSS);
  sram_4x8_wrapper U (.CLK(CLK), .CSb(CSb), .OEb(OEb), .WEb(WEb), .ADDR(ADDR),
                      .DATA(DATA), .VDD(VDD), .VSS(VSS));
endmodule
