// Host-only encoder adapter for mksquashfs. Keep standard XZ, same dictionary
// and integrity check. Try MIPS word-aligned contexts per block.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <lzma.h>
#include <stdlib.h>
#include <string.h>
lzma_ret lzma_stream_buffer_encode(lzma_filter *filters, lzma_check check,
 const lzma_allocator *alloc,const uint8_t *in,size_t len,uint8_t *out,
 size_t *pos,size_t cap) {
    __typeof__(&lzma_stream_buffer_encode) encode=dlsym(RTLD_NEXT,"lzma_stream_buffer_encode");
    if (!encode) abort();
    size_t start=*pos;
    lzma_ret result=encode(filters,check,alloc,in,len,out,pos,cap);
    if(filters[0].id!=LZMA_FILTER_LZMA2 || filters[1].id!=LZMA_VLI_UNKNOWN || len<4096) return result;
    uint8_t *tmp=malloc(cap);
    if(!tmp) return result;
    lzma_options_lzma options=*(lzma_options_lzma*)filters[0].options;
    lzma_filter chain[]={{LZMA_FILTER_LZMA2,&options},{LZMA_VLI_UNKNOWN,NULL}};
    for(int pass=0;pass<4;pass++){
        size_t used=start;
        options.lc=pass==0?2:pass==1?0:pass==2?1:3;
        options.lp=pass==3?0:2;
        options.pb=2;
        if(pass>=2) { options.nice_len=273; options.depth=512; }
        if(encode(chain,check,alloc,in,len,tmp,&used,cap)==LZMA_OK &&
            (result!=LZMA_OK || used<*pos)){
            memcpy(out+start,tmp+start,used-start);
            *pos=used;
            result=LZMA_OK;
        }
    }
    free(tmp);
    return result;
}
