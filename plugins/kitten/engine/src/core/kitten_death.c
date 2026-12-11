#pragma bank 255
#include <gbdk/platform.h>
static const char * const names[]={"A PACKAGE","A SOFA","A FRIDGE","A PIANO","A CAR","A VENDING MACHINE","A PLANT","A CRATE","A TOASTER","A TV","A FISH TANK","A GRANDFATHER CLOCK","A PICKUP TRUCK"};
static const char * const verbs[]={"SQUISHED BY","CRUSHED BY","BLUDGEONED BY","FLATTENED BY","SMASHED BY","SQUASHED BY"};
static void line(UBYTE y,const char *s){UBYTE b[20],n=0;const char *a=" ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!-+/";while(*s&&n<20){UBYTE g=0;while(a[g]&&a[g]!=*s)g++;b[n++]=a[g]?g:0;s++;}set_win_tiles((20-n)/2,y,n,1,b);}
void ck_death_menu(UBYTE item,UBYTE word) BANKED {
 line(3,"GAME OVER");
 if(item<13){line(6,"YOU WERE");line(7,verbs[word%6]);line(9,names[item]);}
 else {line(6,"YOU FELL");line(7,"TO YOUR DEATH");}
}

void ck_death_name(UBYTE row, UBYTE item) BANKED {
 line(row,item<13?names[item]:"FELL OFF SCREEN");
}
