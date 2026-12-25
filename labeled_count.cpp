#include <bits/stdc++.h>
using namespace std;
int main(int argc,char**argv){
 int n=atoi(argv[1]);
 int eid[16][16]; int m=0;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)eid[i][j]=m++;
 vector<unsigned long long> tri;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int k=j+1;k<n;k++)
   tri.push_back((1ULL<<eid[i][j])|(1ULL<<eid[i][k])|(1ULL<<eid[j][k]));
 unsigned long long full=(m==64?~0ULL:((1ULL<<m)-1));
 unordered_set<unsigned long long> cur,next;
 cur.reserve(1<<20); cur.insert(full);
 long long total=0;
 for(int depth=0;;depth++){
   total+=cur.size();
   long long terminal=0;
   next.clear();
   for(auto g:cur){
     bool any=false;
     for(auto t:tri) if((g&t)==t){any=true; next.insert(g&~t);}
     if(!any) terminal++;
   }
   printf("depth %d states %zu terminal %lld next %zu\n",depth,cur.size(),terminal,next.size()); fflush(stdout);
   if(next.empty()) break;
   cur.swap(next);
 }
 printf("total states %lld\n",total);
}
