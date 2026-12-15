#include "jmax.h"
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <string.h>

#define CHECK(x) do { if(!(x)){fprintf(stderr,"failed line %d: %s\n",__LINE__,#x);exit(2);} }while(0)

static uint64_t ok(jm_reply r){
    if(r.code){fprintf(stderr,"JMax %d %s\n",r.code,r.message);exit(1);}
    return r.value;
}

static void save(const char *path, const void *data, size_t len){
    FILE *out=fopen(path,"wb");
    CHECK(out && fwrite(data,1,len,out)==len && fclose(out)==0);
}

static jm_handle parse(const char *file, uint32_t op){
    uint8_t bytes[16384];
    FILE *in=fopen(file,"rb");
    CHECK(in!=NULL);
    size_t n=fread(bytes,1,sizeof(bytes),in);
    CHECK(feof(in) && fclose(in)==0);
    jm_handle id=ok(jm_parse(op,bytes,n));
    memset(bytes,0,sizeof(bytes));
    return id;
}

static void write_json(jm_handle id,const char *file){
    size_t len=(size_t)ok(jm_json(id,NULL,0));
    uint8_t *buf=malloc(len+1);
    CHECK(buf && len);
    memset(buf,0x41,len+1);
    CHECK(jm_json(id,buf,len-1).code==JM_BUFFER);
    for(size_t i=0;i<len+1;i++) CHECK(buf[i]==0x41);
    CHECK(ok(jm_json(id,buf,len))==len && buf[len]==0x41);
    ok(jm_release(id));
    save(file,buf,len);
    free(buf);
}

static void final_check(void){
    jm_handle table=parse("python.json",JM_TABLE);
    jm_handle values=ok(jm_column(table,1));
    ok(jm_release(table));
    double v[3];
    CHECK(ok(jm_values(values,v,3))==3);
    ok(jm_release(values));
    CHECK(v[0]==192 && v[1]==60 && v[2]==6);
    CHECK(ok(jm_live())==0);
    puts("PASS Python to C 192 60 6, 0 live handles");
}

int main(int argc,char **argv){
    CHECK(jm_abi()==1 && sizeof(jm_reply)==256 && ok(jm_live())==0);
    if(argc==2 && strcmp(argv[1],"finish")==0){final_check();return 0;}
    const size_t shape[2]={2,3},right[2]={3,2};
    double input[]={1,2,3,4,5,6},out[5]={-1,-1,-1,-1,99};
    jm_handle a=ok(jm_array(shape,2,input,6));
    jm_handle b=ok(jm_array(right,2,input,6));
    memset(input,0,sizeof(input));
    jm_handle held=ok(jm_clone(a));
    ok(jm_release(a));
    CHECK(jm_release(a).code==JM_CLOSED && jm_clone(a).code==JM_CLOSED);
    jm_handle p=ok(jm_binary(held,b,JM_MATMUL));
    jm_reply failure=jm_binary(held,held,JM_MATMUL);
    CHECK(failure.code==JM_SHAPE && failure.message[0]);
    ok(jm_release(held));ok(jm_release(b));
    CHECK(ok(jm_values(p,NULL,0))==4 && ok(jm_shape(p,NULL,0))==2);
    size_t dims[]={10,11};
    CHECK(jm_shape(p,dims,1).code==JM_BUFFER && dims[0]==10);
    CHECK(ok(jm_shape(p,dims,2))==2 && dims[0]==2 && dims[1]==2);
    CHECK(jm_values(p,out,3).code==JM_BUFFER && out[0]==-1 && out[3]==-1);
    CHECK(jm_values(p,NULL,4).code==JM_INVALID && jm_json(p,NULL,0).code==JM_TYPE);
    CHECK(ok(jm_values(p,out,4))==4 && out[4]==99);
    ok(jm_release(p));
    CHECK(out[0]==22 && out[1]==28 && out[2]==49 && out[3]==64);
    CHECK(failure.code==JM_SHAPE && failure.message[0]);
    save("c.bin",out,4*sizeof(double));
    jm_handle table=parse("data/solar.json",JM_TABLE);
    CHECK(jm_column(table,0).code==JM_TYPE && jm_column(table,3).code==JM_SHAPE);
    write_json(table,"c.json");
    write_json(parse("data/ridge.json",JM_LEARN),"c-fit.json");
    CHECK(jm_parse(JM_LEARN,(const uint8_t*)"{}",2).code==JM_MODEL);
    CHECK(jm_parse(JM_TABLE,(const uint8_t*)"[]",2).code==JM_SHAPE);
    CHECK(jm_parse(JM_TABLE,NULL,2).code==JM_INVALID);
    CHECK(jm_array(shape,2,NULL,6).code==JM_INVALID);
    const size_t huge[]={SIZE_MAX,0,3};
    CHECK(jm_array(huge,3,NULL,0).code==JM_LIMIT);
    for(int i=0;i<4096;i++){
        jm_handle fresh=ok(jm_array(NULL,0,out,1));
        CHECK(fresh!=a && jm_clone(a).code==JM_CLOSED);
        ok(jm_release(fresh));
    }
    CHECK(ok(jm_live())==0);
    puts("PASS C product 22 28 49 64, atomic buffers, stale handles, 4096 cycles, 0 live handles");
    return 0;
}
