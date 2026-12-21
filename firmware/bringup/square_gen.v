// Custom Module

module square_gen #(
    parameter D = 8
)(
    input wire clk,
    input wire logic_level,
    output wire [D-1:0] square_out
);
	reg [D-1:0] sq_out;
	always @(posedge clk) begin
		case(logic_level)
			1'b1: sq_out <= {D{1'b1}};
			1'b0: sq_out <= {D{1'b0}};
			default: sq_out <= {D{1'b0}};
		endcase
	end
	assign square_out = sq_out;

endmodule
