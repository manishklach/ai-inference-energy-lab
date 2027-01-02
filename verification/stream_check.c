/* Standalone teaching fixture, integer milliseconds and joules. */
#include <stdio.h>
#include <string.h>
typedef struct { const char *field; int value, first, last; } Reply;
static const Reply reference[]={{"east",15,20,60},{"west",42,25,75},{"north",28,30,90}};
static const Reply candidate[]={{"east",15,15,50},{"west",42,20,60},{"south",28,25,70}};

static void score(int service,int repair,int first,int finish){
    int count=0;
    for(int i=0;i<3;i++){
        Reply x=service?candidate[i]:reference[i];
        if(service&&repair&&i==2)x.field="north";
        count+=!strcmp(x.field,reference[i].field)&&x.value==reference[i].value
               &&x.first<=first&&x.last<=finish;
    }
    printf("%d,%d,%d,%c,%d,%d\n",repair,first,finish,'A'+service,service?10:12,count);
}
int main(void){
    puts("repair,first_ms,finish_ms,service,joules,qualified");
    for(int repair=0;repair<=1;repair++)
        for(int first=10;first<=40;first+=5)
            for(int end=40;end<=100;end+=5)
                for(int service=0;service<=1;service++)
                    score(service,repair,first,end);
    return ferror(stdout)!=0;
}
