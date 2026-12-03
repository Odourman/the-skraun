"""Add read-only frame/stack/TIA observations to upstream Stella libretro."""
from pathlib import Path
import sys
root=Path(sys.argv[1])
def substitute(path, needle, replacement):
    f=root/path
    content=f.read_text()
    assert content.count(needle)==1,(path,needle)
    f.write_text(content.replace(needle,replacement))
substitute('src/os/libretro/libretro.cxx','void retro_run()','''extern "C" unsigned retro_health_scanlines()
{
  return stella.osystem().console().tia().frameBufferScanlinesLastFrame();
}

void retro_run()''')
substitute('src/emucore/M6502.cxx','inline void M6502::poke(uInt16 address, uInt8 value, Device::AccessFlags flags)','''namespace {
unsigned healthStackFloor = 0x200;
}
extern "C" unsigned retro_health_stack_floor() { return healthStackFloor; }
extern "C" void retro_health_stack_clear() { healthStackFloor = 0x200; }
inline void M6502::poke(uInt16 address, uInt8 value, Device::AccessFlags flags)''')
substitute('src/emucore/M6502.cxx','  mySystem->poke(address, value, flags);','''  if(address >= 0x100 && address < healthStackFloor && address < 0x200)
    healthStackFloor = address;
  mySystem->poke(address, value, flags);''')
substitute('src/emucore/tia/TIA.cxx','bool TIA::poke(uInt16 address, uInt8 value)','''namespace {
  using HealthTrace = void (*)(unsigned long long,unsigned,unsigned,unsigned,unsigned);
  HealthTrace healthTrace{};
}
extern "C" void retro_health_tia_observe(HealthTrace trace) { healthTrace = trace; }
bool TIA::poke(uInt16 address, uInt8 value)''')
substitute('src/emucore/tia/TIA.cxx','''  address &= 0x3F;

  switch (address)''','''  address &= 0x3F;
  if(healthTrace)
    healthTrace(mySystem->cycles(),scanlines(),clocksThisLine(),address,value);

  switch (address)''')
substitute('src/emucore/M6502.cxx','inline uInt8 M6502::peek(uInt16 address, Device::AccessFlags flags)','''namespace {
using HealthBus = void (*)(unsigned long long,unsigned,unsigned,unsigned,unsigned,unsigned);
HealthBus healthBus{};
}
extern "C" void retro_health_riot_observe(HealthBus callback) { healthBus = callback; }
inline uInt8 M6502::peek(uInt16 address, Device::AccessFlags flags)''')
substitute('src/emucore/M6502.cxx','  myLastPeekAddress = address;','''  if(healthBus && ((address >= 0x284 && address <= 0x285) ||
                    ((address & 0x1fff) >= 0x1ff6 && (address & 0x1fff) <= 0x1ff9)))
    healthBus(mySystem->cycles(), PC, mySystem->cart().getBank(), address, result, 0);
  myLastPeekAddress = address;''')
substitute('src/emucore/M6502.cxx','  myLastPokeAddress = address;','''  if(healthBus && address >= 0x294 && address <= 0x297)
    healthBus(mySystem->cycles(), PC, mySystem->cart().getBank(), address, value, 1);
  myLastPokeAddress = address;''')
p=root/'src/os/libretro/libretro.cxx'
p.write_text('#include "M6502.hxx"\n'+p.read_text())
substitute('src/os/libretro/libretro.cxx','void retro_run()','''extern "C" unsigned retro_health_start_bank(unsigned bank)
{
  auto& console=stella.osystem().console();
  console.cartridge().bank(bank);
  const unsigned mapped=console.cartridge().getBank();
  console.system().m6502().reset();
  return mapped;
}

void retro_run()''')
