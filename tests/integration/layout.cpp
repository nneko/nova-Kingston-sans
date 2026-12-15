#include <CoreText/CoreText.h>
#include <cassert>
#include <cmath>
#include <iostream>
#include <string>
#include <vector>
int main(int argc,char**argv){
 assert(argc==2);
 auto url=CFURLCreateFromFileSystemRepresentation(nullptr,(const UInt8*)argv[1],strlen(argv[1]),false);
 auto provider=CGDataProviderCreateWithURL(url);
 auto cg=CGFontCreateWithDataProvider(provider);
 auto font=CTFontCreateWithGraphicsFont(cg,2000,nullptr,nullptr);
 const void*key=kCTFontAttributeName;const void*val=font;
 auto attrs=CFDictionaryCreate(nullptr,&key,&val,1,&kCFTypeDictionaryKeyCallBacks,&kCFTypeDictionaryValueCallBacks);
 std::string word;int count=0,errors=0;
 while(std::cin>>word){
  auto str=CFStringCreateWithCString(nullptr,word.c_str(),kCFStringEncodingUTF8);
  auto rich=CFAttributedStringCreate(nullptr,str,attrs);
  auto line=CTLineCreateWithAttributedString(rich);
  auto runs=CTLineGetGlyphRuns(line);
  int n=CFStringGetLength(str);
  assert(CTLineGetGlyphCount(line)==n);
  int i=0;
  for(int j=0;j<CFArrayGetCount(runs);j++){
   auto run=(CTRunRef)CFArrayGetValueAtIndex(runs,j);
   int m=CTRunGetGlyphCount(run);
   std::vector<CGPoint> positions(m);
   CTRunGetPositions(run,CFRangeMake(0,0),positions.data());
   for(auto point:positions){
    double expected;assert(std::cin>>expected);
    if(fabs(point.x-expected)>1.1){
     if(errors<10)std::cerr<<word<<" "<<i<<" expected "<<expected<<" got "<<point.x<<"\n";
     errors++;
    }
    i++;
   }
  }
  count++;CFRelease(line);CFRelease(rich);CFRelease(str);
 }
 std::cout<<argv[1]<<" "<<count<<" strings "<<errors<<" placement mismatches\n";
 return errors?1:0;
}
