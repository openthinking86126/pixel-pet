#include "bridge.h"
#include "pet.h"
#include <unistd.h>
#include <termios.h>
#include <fcntl.h>
#include <poll.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <sys/ioctl.h>

static Pet mock, draw;
static unsigned sequence;
static uint32_t clock_ms(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC,&ts);
    return (uint32_t)(ts.tv_sec*1000ULL+ts.tv_nsec/1000000);
}
int pp_open(const char *path) {
    int fd=open(path,O_RDWR|O_NOCTTY|O_NONBLOCK);
    if(fd<0) return -1;
    struct termios t;
    if (ioctl(fd,TIOCEXCL)<0 || tcgetattr(fd,&t)<0) {close(fd); return -1;}
    cfmakeraw(&t);
    cfsetspeed(&t,B115200);
    t.c_cflag|=CLOCAL|CREAD;
    if(tcsetattr(fd,TCSANOW,&t)<0){close(fd);return -1;}
    tcflush(fd,TCIFLUSH);
    return fd;
}
void pp_close(int fd) {if(fd>=0) close(fd);}
static int parse(const char *line,unsigned seq) {
    unsigned received;char code[12],state[12],junk;
    if(sscanf(line,"PP1 %u %11s %11s %c",&received,code,state,&junk)!=3 ||
       received!=seq || strcmp(code,"OK")) return -1;
    const char *all[]={"EMPTY","ARRIVING","IDLE","PLAYING","NAPPING"};
    for(int i=0;i<5;i++) if(!strcmp(state,all[i])) return i;
    return -1;
}
int pp_call(int fd,const char *cmd) {
    char line[PET_LINE],reply[PET_LINE];
    sequence=sequence%99999999+1;
    int len=snprintf(line,sizeof(line),"PP1 %u %s\n",sequence,cmd);
    if(len<=0 || len>=PET_LINE)return -1;
    if(fd==-2) {
        Receiver r={0};
        for(int i=0;i<len;i++)
            if(pet_byte(&mock,&r,line[i],clock_ms(),reply))return parse(reply,sequence);
        return -1;
    }
    if(fd<0 || write(fd,line,len)!=len)return -1;
    uint32_t start=clock_ms();int count=0;
    while(clock_ms()-start<900){
        struct pollfd f={fd,POLLIN,0};
        if(poll(&f,1,40)<0 || (f.revents&(POLLHUP|POLLERR|POLLNVAL)))return -1;
        if(!(f.revents&POLLIN))continue;
        char buf[128];ssize_t n=read(fd,buf,sizeof(buf));
        if(n<=0)return -1;
        for(ssize_t i=0;i<n;i++){
            if(buf[i]=='\n'){
                reply[count]=0;count=0;
                int result=parse(reply,sequence);
                if(result>=0)return result;
            } else if(count<PET_LINE-1)reply[count++]=buf[i];
        }
    }
    return -1;
}
void pp_preview(uint32_t ms,int mood,uint8_t *rgba) {
    static uint16_t frame[240*240];
    static int last=-1;
    if(mood!=last){draw=(Pet){(Mood)mood,ms};last=mood;}
    pet_frame(&draw,ms,frame);
    for(int i=0;i<240*240;i++){
        unsigned v=frame[i];
        rgba[i*4]=(v>>11)*255/31;
        rgba[i*4+1]=((v>>5)&63)*255/63;
        rgba[i*4+2]=(v&31)*255/31;
        rgba[i*4+3]=255;
    }
}
