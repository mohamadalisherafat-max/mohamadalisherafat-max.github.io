library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity counter_updown is
  port (clk, incr, reset, dir : in std_logic;
        output : out std_logic_vector(7 downto 0));
end entity;

architecture rtl of counter_updown is
  signal count : unsigned(7 downto 0) := (others => '0');
begin
  process(clk, reset)
  begin
    if reset = '1' then
      count <= (others => '0');
    elsif rising_edge(clk) then
      if incr = '1' then
        if dir = '1' then
          count <= count + 1;
        else
          count <= count - 1;
        end if;
      end if;
    end if;
  end process;
  output <= std_logic_vector(count);
end architecture;
