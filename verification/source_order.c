/* A single invented question. Six renderings are not six independent trials. */
#include <stdio.h>
#include <string.h>
int main(void) {
    const char *depot[] = {"North","South","West"};
    const int count[] = {28,28,9};
    int numeric=0, grounded=0, tracked=0;
    puts("first,second,third,first_count_ok,first_source_ok,north_slot");
    for(int a=0;a<3;a++) for(int b=0;b<3;b++) {
        if(a==b) continue;
        int order[]={a,b,3-a-b};
        int k=0;
        while(k<3 && strcmp(depot[order[k]],"North")) k++;
        if(k==3) return 1;
        int match=count[a]==28;
        numeric+=match;
        grounded+=match && k==0;
        tracked+=count[order[k]]==28;
        printf("%s,%s,%s,%d,%d,%c\n",depot[a],depot[b],depot[order[2]],match,match&&k==0,'A'+k);
    }
    return !(numeric==4 && grounded==2 && tracked==6);
}
