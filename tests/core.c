#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pet.h"
static Pet pet;
static Receiver r;
static char reply[PET_LINE];
static int send_line(const char *s,uint32_t now) {
    int count=0;
    while(*s)count+=pet_byte(&pet,&r,*s++,now,reply);
    return count;
}
int main(void){
    assert(!send_line("PP11DOCK\nPP1 123456789 DOCK\nPP1 1 DO\rCK\n",0));
    assert(pet.mood==EMPTY);
    assert(!send_line("PP1 1 DO",0));
    assert(send_line("CK\r\n",1)==1 && !strcmp(reply,"PP1 1 OK ARRIVING\n"));
    assert(!strcmp(pet_state(&pet,951),"IDLE"));
    assert(send_line("PP1 2 PLAY\nPP1 3 STATUS\n",1000)==2 && !strcmp(reply,"PP1 3 OK PLAYING\n"));
    assert(!strcmp(pet_state(&pet,2800),"IDLE"));
    assert(send_line("PP1 4 NAP\n",2900) && pet.mood==NAPPING);
    assert(send_line("PP1 5 WAKE\n",3000) && pet.mood==IDLE);
    assert(send_line("PP1 6 HOME\n",3100) && pet.mood==EMPTY);
    assert(send_line("PP1 7 NAP\n",3300) && strstr(reply,"ABSENT"));
    assert(send_line("PP1 8 FAKE\n",3400) && strstr(reply,"UNKNOWN"));
    for(int i=0;i<500;i++)assert(!send_line("x",0));
    assert(!send_line("PP1 9 DOCK\n",0) && pet.mood==EMPTY);
    assert(send_line("PP1 10 DOCK\n",UINT32_MAX-500));
    assert(!strcmp(pet_state(&pet,500),"IDLE"));
    uint16_t screen[240*240];
    for(int mode=0;mode<5;mode++){
        Pet p={(Mood)mode,0};
        for(int ms=0;ms<4000;ms+=33)pet_frame(&p,ms,screen);
    }
    puts("PASS protocol, state machine, rollover and all five render states");
}
