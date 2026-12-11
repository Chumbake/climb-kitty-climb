UBYTE ck_scenery_stage;
static UBYTE prepared,upload;
static UWORD current_colors[4];
static void scenery_tile(UBYTE stage,UBYTE i){
 UBYTE tile=i<7?(i<2?41+i:42+i):(i<32?224+i:201+i);
 VBK_REG=i<32?0:1;set_bkg_data(tile,1,scenery_data+(UINT16)stage*880+(UINT16)i*16);VBK_REG=0;
}
static void scenery_map(UBYTE stage){
 memcpy((void*)0xB840,scenery_maps+(UINT16)stage*448,448);
 memcpy((void*)0xBA00,scenery_attrs+(UINT16)stage*448,448);
}
void ck_load_scenery(UBYTE stage) BANKED {
 UBYTE i;ck_scenery_stage=prepared=stage;upload=55;
 for(i=0;i<55;i++)scenery_tile(stage,i);
 scenery_map(stage);memcpy(current_colors,scenery_colors+(UINT16)stage*4,8);
 memcpy((UBYTE*)BkgPalette+48,current_colors,8);set_bkg_palette(6,1,current_colors);
}
UBYTE ck_scenery_tick(UBYTE stage,UINT16 worldcam) BANKED {
 UBYTE changed=0,i,c,colors_changed=0;UWORD target,v,out;INT16 local=worldcam-(UINT16)ck_scenery_stage*400;
 // The old panorama has left the viewport. Prepare one 16-byte tile per
 // update in its now invisible slots, leaving collision and sprite art alone.
 if(ck_scenery_stage<7&&local>=256){
  if(prepared==ck_scenery_stage){prepared++;upload=0;}
  if(upload<55)scenery_tile(prepared,upload++);
  if(upload==55&&stage>ck_scenery_stage){ck_scenery_stage=prepared;scenery_map(prepared);for(i=1;i<4;i++)current_colors[i]=current_colors[0];changed=1;}
 }
 // Dissolve into the new sky in small RGB555 steps; never blank the LCD.
 for(i=0;i<4;i++){
  target=scenery_colors[(UINT16)ck_scenery_stage*4+i];out=0;
  for(c=0;c<3;c++){v=(current_colors[i]>>(c*5))&31;{UBYTE t=(target>>(c*5))&31;if(v<t)v++;else if(v>t)v--;}out|=v<<(c*5);}
  if(current_colors[i]!=out)colors_changed=1;current_colors[i]=out;
 }
 if(colors_changed||changed){memcpy((UBYTE*)BkgPalette+48,current_colors,8);set_bkg_palette(6,1,current_colors);
 // Match empty sky tiles to scenery, while preserving object/kitten colors.
 for(i=0;i<6;i++){((UWORD*)BkgPalette)[i*4]=current_colors[0];set_bkg_palette(i,1,(UWORD*)BkgPalette+i*4);}
 }return changed;
}
