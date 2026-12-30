// Report Linux isolation properties from inside the same launcher as the CLI.
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <sys/resource.h>
#include <net/if.h>
#include <string.h>
#include <errno.h>
int main(void) {
    struct if_nameindex *ifs=if_nameindex();
    if (!ifs) return 1;
    for (int i=0; ifs[i].if_index; i++)
        if (strcmp(ifs[i].if_name,"lo")) return 2;
    if_freenameindex(ifs);
    if (getenv("JMAX_TEST_MARKER") || !access("/etc/passwd",F_OK) ||
        !access("/project/sibling.csv",F_OK) || access("/project/table.csv",R_OK)) return 3;
    if (fopen("/project/extra","w") || errno!=EROFS) return 4;
    struct rlimit cpu,as,files;
    if(getrlimit(RLIMIT_CPU,&cpu)||getrlimit(RLIMIT_AS,&as)||getrlimit(RLIMIT_FSIZE,&files))return 5;
    if(cpu.rlim_max!=20||as.rlim_max!=1073741824||files.rlim_max!=8388608)return 6;
    puts("loopback-only, private environment, read-only selection, CPU, address space and file limits");
    return 0;
}
