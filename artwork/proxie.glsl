#version 330
uniform vec2 resolution;
uniform float time;

out vec4 fragColor;
const float pi=3.14159265359;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}

float box(vec3 p,vec3 size,float r){
    vec3 q=abs(p)-(size-r);
    return length(max(q,0.))+min(0.,max(q.x,max(q.y,q.z)))-r;
}
float rrect(vec2 p,vec2 size,float r) {
    vec2 q=abs(p)-(size-r);
    return length(max(q,0.))+min(0.,max(q.x,q.y))-r;
}
float cylinder(vec3 p,float r,float h,float fillet){
    return rrect(vec2(length(p.xy),p.z),vec2(r,h),fillet);
}
float rod(vec3 p,vec3 a,vec3 b,float r){
    vec3 d=b-a;return length(p-a-clamp(dot(p-a,d)/dot(d,d),0.,1.)*d)-r;
}
float ring(vec3 p,float r,float w){return length(vec2(length(p.xy)-r,p.z))-w;}
vec2 add(vec2 a,float d,float m){return d<a.x?vec2(d,m):a;}
vec3 headPos(vec3 p){
    p.y-=.405;
    p.xy*=rot(.09-.085*sin(time));
    p.xz*=rot(.115+.18*cos(time));
    p.yz*=rot(.035+.07*cos(time));
    return p;
}
float screen(vec3 f,vec2 size,float h,float fillet){
    vec2 q=vec2(rrect(f.xy,size,.302),abs(f.z)-h)+fillet;
    return length(max(q,0.))+min(0.,max(q.x,q.y))-fillet;
}
// Each pair contains a distance to the nearest surface and its material ID.
vec2 robot(vec3 p){
    vec2 d=vec2(5.,0.);
    vec3 q=headPos(p);
    if(q.y>-.82){
        float seam=1.-smoothstep(.003,.018,abs(q.z+.14));
        float hull=box(q,vec3(.966,.723,.687),.405)+seam*.009;
        d=add(d,hull,seam>.7?4.:1.);
        vec3 f=q-vec3(0.,-.014,.635);
        f.z+=q.x*q.x*.078+q.y*q.y*.05;
        d=add(d,screen(f,vec2(.842,.59),.13,.072),4.);
        d=add(d,screen(f,vec2(.822,.569),.153,.069),2.);
        d=add(d,screen(f,vec2(.797,.543),.166,.064),3.);
        vec3 ear=vec3(abs(q.x)-.988,q.y+.006,q.z+.026);
        ear=ear.zyx;
        d=add(d,cylinder(ear+vec3(0.,0.,.052),.392,.102,.055),2.);
        d=add(d,cylinder(ear-vec3(0.,0.,.072),.342,.108,.061),5.);
        d=add(d,cylinder(ear-vec3(0.,0.,.172),.217,.025,.018),6.);
        d=add(d,cylinder(ear-vec3(0.,0.,.19),.186,.03,.02),5.);
        d=add(d,cylinder(ear-vec3(0.,0.,.221),.077,.009,.007),7.);
        vec3 base=vec3(.534,.635,-.192),tip=vec3(.744,1.15,-.2);
        d=add(d,rod(q,base,tip,.034),4.);
        d=add(d,rod(q,base,mix(base,tip,.22),.088),6.);
        d=add(d,length(q-tip)-.121,5.);
        d=add(d,length(q-tip-vec3(0.,.004,.052))-.087,8.);
    }
    if(p.y<.13){
        d=add(d,cylinder((p-vec3(0.,-.318,0.)).xzy,.33,.146,.048),2.);
        vec3 b=p-vec3(0.,-.762,-.018);
        b.xz*=1.-.16*b.y;
        d=add(d,box(b,vec3(.61,.404,.474),.326),1.);
        d=add(d,cylinder((p-vec3(0.,-1.14,-.025)).xzy,.31,.096,.062),4.);
        d=add(d,cylinder((p-vec3(0.,-1.216,-.025)).xzy,.226,.034,.019),7.);
        vec3 s=b-vec3(0.,.003,.454);
        d=add(d,cylinder(s,.172,.039,.026),4.);
        d=add(d,cylinder(s-vec3(0.,0.,.027),.126,.027,.021),2.);
        d=add(d,ring(s-vec3(0.,0.,.053),.084,.018),7.);
        vec3 l=p-vec3(-.711,-.693,.015);
        l.xy*=rot(.42+.10*sin(time));
        d=add(d,box(l,vec3(.188,.358,.236),.179),1.);
        d=add(d,cylinder((l+vec3(0.,.312,0.)).xzy,.117,.068,.045),5.);
    }
    vec3 v=p-vec3(.528,-.607,0.);
    vec3 joint=vec3(.54,-.088,.212);
    d=add(d,rod(v,vec3(0.),joint,.132),2.);
    d=add(d,rod(v,vec3(.115,-.039,.038),.865*joint,.184),1.);
    vec3 h=v-joint;
    h.xy*=rot(-.62+.29*sin(2.*time+.32));
    h.yz*=rot(-.22);
    d=add(d,cylinder(h.xzy,.163,.114,.04),5.);
    h.y-=.327;
    d=add(d,box(h,vec3(.232,.227,.136),.124),1.);
    d=add(d,rod(h,vec3(-.155,.005,0.),vec3(-.264,.116,.083),.086),1.);
    for(int i=-1;i<=1;i++){
        float j=float(i);
        d=add(d,rod(h,vec3(j*.142,.138,0.),vec3(j*.185,.374-.057*abs(j),.037),.074),1.);
    }
    return d;
}
vec2 scene(vec3 p){return robot(p);}
vec3 normal(vec3 p){
    vec2 e=vec2(.0011,0.);
    return normalize(vec3(scene(p+e.xyy).x-scene(p-e.xyy).x,scene(p+e.yxy).x-scene(p-e.yxy).x,scene(p+e.yyx).x-scene(p-e.yyx).x));
}
float shadow(vec3 p,vec3 dir){
    float t=.023,v=1.;
    for(int i=0;i<18;i++){
        float d=scene(p+dir*t).x;
        v=min(v,6.*d/t);
        t+=clamp(d,.021,.32);
        if(v<.03||t>1.8)break;
    }
    return clamp(v,0.,1.);
}
float ao(vec3 p,vec3 n){
    float total=0.,weight=1.;
    for(int i=1;i<=5;i++){
        float h=.052*float(i);
        total+=weight*(h-scene(p+h*n).x);
        weight*=.74;
    }
    return clamp(1.-2.14*total,.13,1.);
}
// Emissive details in head-local coordinates, including CRT scanlines.
vec3 face(vec3 p,vec3 ref){
    vec3 q=headPos(p);
    vec2 uv=q.xy;uv.y+=.014;
    float blink=1.-.94*pow(max(cos(2.*time-2.39),0.),105.);
    vec2 eye=vec2(abs(uv.x-.015*sin(time))-.303,uv.y-.051);
    vec2 e=eye;
    e.y-=clamp(eye.y,-.076*blink,.076*blink);
    e.y/=max(.18,blink);
    float d=length(e)-.071;
    vec2 smile=uv+vec2(0.,.082);
    float a=clamp(atan(smile.x,-smile.y),-.97,.97);
    float m=length(smile-vec2(sin(a),-cos(a))*.123)-.019;
    d=min(d,m);
    vec3 c=vec3(.004,.011,.033)+vec3(.03,.08,.105)*max(0.,-uv.y);
    c+=vec3(.052,.075,.115)*smoothstep(.28,.39,ref.y+.34*ref.x);
    c+=vec3(.012,.028,.042)*(1.+sin(uv.y*199.))*.18;
    c+=vec3(.008,.45,.58)*exp(-max(d,0.)*15.)*.68;
    c=mix(c,vec3(.37,1.48,1.57),1.-smoothstep(.0,.008,d));
    vec2 cheek=vec2(abs(uv.x)-.476,uv.y+.112);
    c+=vec3(1.,.177,.056)*(.94-smoothstep(.0,.012,rrect(cheek,vec2(.07,.023),.023))+.06);
    return c;
}
vec3 shade(vec3 p,vec3 v,float material){
    vec3 n=normal(p),r=reflect(-v,n);
    vec3 albedo=vec3(.89,.87,.81);
    if(material==2.)albedo=vec3(.014,.022,.043);
    if(material==4.)albedo=vec3(.085,.111,.161);
    if(material==5.)albedo=vec3(1.,.197,.043);
    if(material==6.)albedo=vec3(.42,.059,.012);
    if(material==7.)return vec3(.067,.98,1.18);
    if(material==8.)return vec3(1.71,.585,.084);
    float occ=ao(p,n);
    vec3 key=normalize(vec3(-.58,.87,.5));
    vec3 light=vec3(.174,.231,.38)+vec3(.156,.19,.20)*max(n.y,0.);
    light+=vec3(.98,.88,.79)*max(dot(n,key),0.)*(.09+.91*shadow(p+n*.004,key));
    vec3 edge=normalize(vec3(.76,-.27,-.426));
    light+=vec3(1.58,.405,.174)*pow(max(dot(n,edge),0.),2.);
    light+=vec3(.046,.211,.366)*max(dot(n,normalize(vec3(-.87,-.48,-.13))),0.);
    vec3 c=albedo*light*occ;
    float fres=pow(1.-clamp(dot(n,v),0.,1.),3.);
    if(material==3.)c=face(p,r);
    c+=vec3(.89,.923,1.)*pow(max(dot(r,key),0.),36.)*.51*occ;
    c+=vec3(.82,.916,.977)*pow(max(dot(r,normalize(vec3(.8,.78,-.22))),0.),52.)*.37*occ;
    c+=mix(vec3(.16,.82,1.),vec3(1.,.528,.193),smoothstep(-.15,.62,n.x))*fres*occ*.87;
    return c;
}
// Trace one orthographic ray per fragment. Empty pixels stay transparent.
void main(){
    vec2 uv=(gl_FragCoord.xy-.5*resolution)/resolution.y;
    vec3 ro=vec3(uv*3.78,4.8);
    ro.y+=.29-.10*sin(time);
    ro.x+=.047-.05*sin(time);
    vec3 rd=vec3(0.,0.,-1.);
    ro.xz*=rot(.32);rd.xz*=rot(.32);
    ro.yz*=rot(-.087);rd.yz*=rot(-.087);
    float t=2.78;
    for(int i=0;i<100;i++){
        vec3 p=ro+rd*t;
        vec2 hit=scene(p);
        if(hit.x<.00074){
            vec3 c=shade(p,-rd,hit.y);
            fragColor=vec4(pow(max(vec3(0.),c),vec3(.4545)),1.);
            return;
        }
        t+=.86*hit.x;
        if(t>6.9)break;
    }
    fragColor=vec4(0.);
}
