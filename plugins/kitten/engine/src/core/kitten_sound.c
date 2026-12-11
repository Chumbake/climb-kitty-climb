#pragma bank 255
#include <gbdk/platform.h>
#include "music_manager.h"
static void claim_sfx_audio(void){music_global_mute_mask=MUSIC_CH_1|MUSIC_CH_4;music_effective_mute=driver_set_mute_mask(music_global_mute_mask);}
void ck_sfx(UBYTE kind,UBYTE *timer) BANKED {
 if(kind==5||kind==6){
  claim_sfx_audio();
  *timer=kind==6?24:10;
  NR10_REG=kind==6?0x16:0x29;
  NR11_REG=0x80;NR12_REG=0xB2;NR13_REG=kind==6?0x48:0xC8;NR14_REG=0x86;
  return;
 }
 if((*timer)>12&&kind!=2)return;
 if(kind==4){if((*timer))return;claim_sfx_audio();(*timer)=4;NR41_REG=0;NR42_REG=0x52;NR43_REG=0x24;NR44_REG=0x80;return;}
 claim_sfx_audio();(*timer)=kind==2?24:12;
 NR10_REG=kind==2?0x36:0x16;NR11_REG=kind==2?0x40:0x80;NR12_REG=kind==2?0xE2:0xC2;
 NR13_REG=kind==1?0xB0:(kind==2?0x40:0xE0);NR14_REG=kind==2?0x83:0x86;
 if(kind==2){NR41_REG=0;NR42_REG=0xC2;NR43_REG=0x35;NR44_REG=0x80;}
}

void ck_finish_sfx(UBYTE *timer) BANKED {
 if(*timer&&!--*timer){
  music_global_mute_mask=0;
  music_effective_mute=driver_set_mute_mask(0);
 }
}
