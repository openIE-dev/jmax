#include "cpu.c"
#include <CoreFoundation/CoreFoundation.h>
#include <stdio.h>
#include <time.h>
#include <string.h>
#include <unistd.h>
typedef CFDictionaryRef D;
extern D IOReportCopyAllChannels(uint64_t,uint64_t);
extern D IOReportCopyChannelsInGroup(CFStringRef,CFStringRef,uint64_t,uint64_t,uint64_t);
extern CFTypeRef IOReportCreateSubscription(void*,D,D*,uint64_t,void*);
extern D IOReportCreateSamples(CFTypeRef,D,void*);
extern D IOReportCreateSamplesDelta(D,D,void*);
extern CFStringRef IOReportChannelGetGroup(CFTypeRef);
extern CFStringRef IOReportChannelGetChannelName(CFTypeRef);
extern CFStringRef IOReportChannelGetUnitLabel(CFTypeRef);
extern long IOReportSimpleGetIntegerValue(CFTypeRef,int);
static void str(CFStringRef s,char *dst){dst[0]=0;if(s)CFStringGetCString(s,dst,256,kCFStringEncodingUTF8);}
int main(int argc, char **argv){
D d=argc>1?IOReportCopyChannelsInGroup(CFSTR("Energy Model"),NULL,0,0,0):IOReportCopyAllChannels(0,0),sub=NULL;
if(!d)return 1;
D extra=jmax_cpu_channels(d);if(!extra)return 8; d=extra;
CFTypeRef h=IOReportCreateSubscription(NULL,d,&sub,0,NULL);if(!h||!sub)return 2;
D a=IOReportCreateSamples(h,sub,NULL);if(!a)return 3;
for(int k=0;k<24;k++){
clock_t start=clock();while(clock()-start<CLOCKS_PER_SEC/4){}
D b=IOReportCreateSamples(h,sub,NULL);if(!b)return 4;
D delta=IOReportCreateSamplesDelta(a,b,NULL);if(!delta)return 5;
CFArrayRef arr=CFDictionaryGetValue(delta,CFSTR("IOReportChannels"));if(!arr)return 6;
for(int i=0;i<CFArrayGetCount(arr);i++){
CFTypeRef item=CFArrayGetValueAtIndex(arr,i);char group[256],name[256],unit[256];
str(IOReportChannelGetGroup(item),group);str(IOReportChannelGetChannelName(item),name);str(IOReportChannelGetUnitLabel(item),unit);
if(!strstr(unit,"J")&&!strstr(group,"Energy"))continue;
printf("%d\t%s\t%s\t%s\t%ld\n",k,group,name,unit,IOReportSimpleGetIntegerValue(item,0));}
CFRelease(a);CFRelease(delta);a=b;}
return 0;}
