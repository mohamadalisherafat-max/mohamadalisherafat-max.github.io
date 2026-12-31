library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity tb is end entity;
architecture verify of tb is
  signal clk, incr, reset, dir : std_logic := '0';
  signal q : std_logic_vector(7 downto 0);
begin
  clk <= not clk after 5 ns;
  dut: entity work.counter_updown port map(clk, incr, reset, dir, q);
  process
    variable expected : integer := 0;
    procedure tick(enable, upward : std_logic; delta : integer) is
    begin
      incr <= enable;
      dir <= upward;
      wait until rising_edge(clk);
      wait for 1 ns;
      expected := (expected + delta) mod 256;
      assert q = std_logic_vector(to_unsigned(expected,8))
        report "Expected " & integer'image(expected) & ", got " & to_hstring(q) severity failure;
    end procedure;
  begin
    reset <= '1';
    tick('1','1',0);
    reset <= '0';
    for i in 0 to 255 loop
      tick('0','1',0);
      tick('1','1',1);
    end loop;
    for i in 0 to 255 loop
      tick('0','0',0);
      tick('1','0',-1);
    end loop;
    tick('1','1',1);
    reset <= '1';
    wait for 1 ns;
    assert q = x"00" report "Asynchronous reset failed" severity failure;
    report "PASS: both directions, both wraps, hold, reset priority and asynchronous reset";
    std.env.finish;
  end process;
end architecture;
