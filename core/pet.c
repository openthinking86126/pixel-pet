#include "pet.h"
#include <stdio.h>
#include <string.h>
#include "sprites.inc"

const char *pet_state(Pet *p, uint32_t now) {
    uint32_t age = now - p->since;
    if ((p->mood == ARRIVING && age >= 950) || (p->mood == PLAYING && age >= 1800)) {
        p->mood = IDLE;
        p->since = now;
    }
    static const char *names[] = {"EMPTY","ARRIVING","IDLE","PLAYING","NAPPING"};
    return names[p->mood];
}

int pet_byte(Pet *p, Receiver *rx, char c, uint32_t now, char *reply) {
    if (c != '\n') {
        if (rx->used >= PET_LINE-1 || (c < 32 && c != '\r') || c > 126) rx->overflow=1;
        else rx->line[rx->used++]=c;
        return 0;
    }
    // Accept LF or a single trailing CRLF. Require both spaces.
    if (rx->used && rx->line[rx->used-1]=='\r') --rx->used;
    char id[10]={0}, cmd[12]={0}, extra;
    char space1,space2;
    rx->line[rx->used]=0;
    int good = !rx->overflow && sscanf(rx->line,"PP1%c%8[0-9]%c%10[A-Z]%c",
        &space1,id,&space2,cmd,&extra)==4 && space1==' ' && space2==' ';
    rx->used=0; rx->overflow=0;
    if (!good) return 0;
    pet_state(p,now);
    const char *result="OK";
    if (!strcmp(cmd,"HOME")) *p=(Pet){EMPTY,now};
    else if (!strcmp(cmd,"DOCK")) {
        if (p->mood==EMPTY) *p=(Pet){ARRIVING,now};
    } else if (strcmp(cmd,"STATUS")) {
        if (strcmp(cmd,"PLAY") && strcmp(cmd,"NAP") && strcmp(cmd,"WAKE")) result="UNKNOWN";
        else if (p->mood==EMPTY) result="ABSENT";
        else *p=(Pet){!strcmp(cmd,"PLAY")?PLAYING:!strcmp(cmd,"NAP")?NAPPING:IDLE,now};
    }
    snprintf(reply,PET_LINE,"PP1 %s %s %s\n",id,result,pet_state(p,now));
    return 1;
}

static uint16_t rgb(int r,int g,int b) { return (uint16_t)((r>>3)<<11|(g>>2)<<5|(b>>3)); }
static void pixel(uint16_t *f,int x,int y,uint16_t col) {
    if ((unsigned)x<240 && (unsigned)y<240) f[240*y+x]=col;
}
static void box(uint16_t *f,int x,int y,int w,int h,uint16_t color) {
    for(int i=0;i<h;i++) for(int j=0;j<w;j++) pixel(f,x+j,y+i,color);
}
static void heart(uint16_t *f,int x,int y,int k) {
    static const int rows[]={54,127,127,62,28,8};
    for(int i=0;i<6;i++) for(int j=0;j<7;j++)
        if(rows[i]&(1<<j)) box(f,x+k*j,y+k*i,k,k,rgb(255,115,132));
}
static int arc(uint32_t t,int period,int height) {
    int a=(int)(t%(unsigned)period)*100/period;
    return height*a*(100-a)/2500;
}
static void star(uint16_t *f,int x,int y,int r) {
    box(f,x-r,y,2*r+1,1,rgb(130,236,213));
    box(f,x,y-r,1,2*r+1,rgb(255,236,178));
}
void pet_frame(Pet *p,uint32_t now,uint16_t *f) {
    pet_state(p,now);
    uint32_t age=now-p->since;
    for(int y=0;y<240;y++) {
        uint16_t c=rgb(9+y/24,19+y/9,37+y/11);
        for(int x=0;x<240;x++) f[240*y+x]=c;
    }
    for(int k=0;k<19;k++) star(f,10+k*79%222,12+k*37%183,1+((now/440+k)%6==0)*2);
    for(int y=-11;y<=11;y++) for(int x=-87;x<=87;x++)
        if(x*x+62*y*y<7520) pixel(f,x+120,y+198,rgb(5,17,28));
    if(p->mood==EMPTY){
        for(int i=0;i<3;i++) box(f,98+i*18,121-arc(now+i*190,980,9),8,8,rgb(106,242,203));
        return;
    }
    int dx=40,dy=41+arc(now,2350,3);
    int pose=now%3680<128 ? 1 : now%2310<300 ? 2 : 0;
    if(p->mood==ARRIVING){
        if(age<510) dx-=201*(510-(int)age)/510;
        dy-=arc(age,475,24);
    }
    if(p->mood==PLAYING){
        dy-=arc(age,450,33);
        pose=(age/225)%2 ? 2:1;
        for(int j=0;j<3;j++) heart(f,14+91*j,48-(age/14+j*16)%48,3);
    }
    if(p->mood==NAPPING) {
        pose=1; dy+=4;
        for(int i=0;i<3;i++){
            int x=174+i*15,y=35-i*10-arc(now,1900,5);
            for(int j=0;j<9;j++){
                pixel(f,x+j,y,0xffff);pixel(f,x+8-j,y+j,0xffff);pixel(f,x+j,y+8,0xffff);
            }
        }
    }
    for(int y=0;y<160;y++) for(int x=0;x<160;x++){
        uint8_t index=atlas[pose*25600+y*160+x];
        if(index)pixel(f,x+dx,y+dy,palette[index]);
    }
    for(int i=0;i<3;i++)heart(f,98+17*i,217,1);
}
