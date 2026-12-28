#version 330
// Offscreen orthographic SDF renderer. MODE is supplied by scene.py.
uniform vec2 resolution;
uniform float t;
out vec4 fragColor;
const float PI=3.14159265;
const float TAU=6.28318531;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sdBox(vec3 p,vec3 b,float r){
    vec3 d=abs(p)-b+r;
    return length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.)-r;
}
float rounded(vec2 p,vec2 b,float r){
    vec2 d=abs(p)-b+r;
    return length(max(d,0.))+min(max(d.x,d.y),0.)-r;
}
float extrude(float dist,float z,float h,float r){
    vec2 d=vec2(dist,abs(z)-h)+r;
    return length(max(d,0.))+min(max(d.x,d.y),0.)-r;
}
float panel(vec3 p,vec2 size,float h,float corner,float fillet){
    return extrude(rounded(p.xy,size,corner),p.z,h,fillet);
}
float disk(vec3 p,float r,float h,float edge){
    return rounded(vec2(length(p.xy),p.z),vec2(r,h),edge);
}
float torus(vec3 p,float r,float w){return length(vec2(length(p.xy)-r,p.z))-w;}
float capsule(vec3 p,vec3 a,vec3 b,float w){
    vec3 d=b-a;
    return length(p-a-clamp(dot(p-a,d)/dot(d,d),0.,1.)*d)-w;
}
vec2 paint(vec2 a,float d,float m){return d<a.x?vec2(d,m):a;}
vec3 repeatPolar(vec3 p,float count,float phase){
    float da=TAU/count;
    p.xz*=rot(da*floor(.5+(atan(p.z,p.x)-phase)/da)+phase);
    return p;
}
// Material IDs: 1 ceramic, 2 ink, 3 face, 4 gunmetal, 5 tangerine,
// 6 violet, 7 cyan LED, 8 gold LED, 9 pink LED, 10 chrome, 11 blue,
// 12 candy pink, 13 mint, 14 gold, 15 teal, 16 screen, 17 pearl, 18 lime.
#if MODE==0
#include "pilot.glsl"
#else
#include "models.glsl"
#endif

vec3 normalAt(vec3 p){
    vec2 e=vec2(.0012,0.);
    return normalize(vec3(scene(p+e.xyy).x-scene(p-e.xyy).x,scene(p+e.yxy).x-scene(p-e.yxy).x,scene(p+e.yyx).x-scene(p-e.yyx).x));
}
float softShadow(vec3 p,vec3 light){
    float travel=.025,vis=1.;
    for(int i=0;i<16;i++){
        float d=scene(p+travel*light).x;
        vis=min(vis,6.*d/travel);
        travel+=clamp(d,.024,.28);
        if(vis<.025||travel>1.9)break;
    }
    return clamp(vis,0.,1.);
}
float ambient(vec3 p,vec3 n){
    float total=0.,w=1.;
    for(int j=1;j<=5;j++){
        float h=.045*float(j);
        total+=w*max(0.,h-scene(p+h*n).x);
        w*=.7;
    }
    return clamp(1.-2.35*total,.11,1.);
}
vec3 pigment(float m){
    if(m==2.)return vec3(.008,.009,.032);
    if(m==4.)return vec3(.048,.046,.13);
    if(m==5.)return vec3(1.,.135,.006);
    if(m==6.)return vec3(.225,.032,.91);
    if(m==10.)return vec3(.38,.46,.66);
    if(m==11.)return vec3(.018,.134,.99);
    if(m==12.)return vec3(.99,.012,.19);
    if(m==13.)return vec3(.006,.87,.51);
    if(m==14.)return vec3(1.,.49,.017);
    if(m==15.)return vec3(.005,.51,.85);
    if(m==16.)return vec3(.016,.012,.10);
    if(m==17.)return vec3(.56,.48,1.);
    if(m==18.)return vec3(.32,1.,.043);
    return vec3(.95,.928,1.);
}
vec3 shade(vec3 p,vec3 v,float m){
    if(m==7.)return vec3(.13,1.58,1.74);
    if(m==8.)return vec3(1.8,.68,.074);
    if(m==9.)return vec3(1.52,.081,.52);
    vec3 n=normalAt(p),refl=reflect(-v,n);
    float oc=ambient(p,n);
    float fres=pow(1.-max(0.,dot(n,v)),3.);
    vec3 key=normalize(vec3(-.55,.91,.63));
    vec3 light=vec3(.144,.119,.30)+vec3(.12,.162,.22)*max(0.,n.y);
    light+=vec3(1.16,.99,.91)*max(0.,dot(n,key))*(.10+.90*softShadow(p+n*.004,key));
    light+=vec3(1.76,.069,.455)*pow(max(0.,dot(n,normalize(vec3(.95,.18,-.44)))),2.);
    light+=vec3(.036,.423,.99)*pow(max(0.,dot(n,normalize(vec3(-.81,-.45,-.33)))),2.);
    vec3 rim=mix(vec3(.03,.87,1.44),vec3(1.57,.10,.48),smoothstep(-.35,.62,n.x));
    vec3 c=pigment(m)*light*oc;
    c+=vec3(.035,.15,.32)*max(0.,-n.y)*oc;
    c+=.07*rim*pow(abs(n.x),4.)*oc;
    #if MODE==0
    if(m==3.)c=face(p,refl);
    #endif
    float shine= m==10.?1.5:(m==2.?.32:.67);
    vec3 shineDir=normalize(vec3(.65,.6,-.43));
    c+=vec3(.94,.939,1.)*pow(max(0.,dot(refl,key)),42.)*shine*oc;
    c+=vec3(1.,.51,.71)*pow(max(0.,dot(refl,shineDir)),52.)*shine*oc;
    c+=vec3(.36,.85,1.)*pow(max(0.,dot(refl,normalize(vec3(-.91,.11,-.29)))),64.)*.72*oc;
    c+=rim*fres*oc;
    if(m==10.)c+=vec3(.65,.41,.66)*smoothstep(.13,.24,refl.y);
    return c;
}
void main(){
    vec2 uv=(gl_FragCoord.xy-.5*resolution)/resolution.y;
    vec3 ro=vec3(uv*span,5.);
    vec3 rd=vec3(0.,0.,-1.);
    placeCamera(ro,rd);
    float travel=2.55;
    for(int j=0;j<108;j++){
        vec3 p=ro+rd*travel;
        vec2 s=scene(p);
        if(s.x<.00072){
            vec3 color=shade(p,-rd,s.y);
            fragColor=vec4(pow(max(vec3(0.),color),vec3(.45455)),1.);
            return;
        }
        travel+=s.x*.79;
        if(travel>7.9)break;
    }
    fragColor=vec4(0.);
}
