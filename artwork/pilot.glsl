const float span=4.04;
void placeCamera(inout vec3 ro,inout vec3 rd){
    ro.y+=.15-.091*sin(t);
    ro.x-=.06*sin(t);
    float yaw=.32+.19*sin(t+.23),pitch=.082+.155*cos(t+.75);
    ro.xy*=rot(.073*sin(t+.6));rd.xy*=rot(.073*sin(t+.6));
    ro.yz*=rot(pitch);rd.yz*=rot(pitch);
    ro.xz*=rot(yaw);rd.xz*=rot(yaw);
}
vec3 localHead(vec3 p){
    p.y-=.59+.035*sin(2.*t);
    p.xy*=rot(.09*sin(t+.52));
    p.xz*=rot(.045+.19*cos(t+.47));
    p.yz*=rot(.20+.056*cos(t));
    return p;
}
vec2 helmet(vec3 q){
    vec2 d=vec2(sdBox(q,vec3(.925,.751,.745),.575),1.);
    vec3 f=q-vec3(0.,-.038,.641);
    f.z+=.182*q.x*q.x+.14*q.y*q.y;
    d=paint(d,panel(f,vec2(.848,.636),.155,.48,.12),6.);
    d=paint(d,panel(f,vec2(.825,.606),.191,.468,.126),2.);
    d=paint(d,panel(f,vec2(.784,.568),.207,.446,.11),3.);
    vec3 ear=vec3(q.z+.025,q.y+.035,abs(q.x)-.921);
    d=paint(d,disk(ear,.396,.115,.068),4.);
    ear.z-=.094;
    d=paint(d,disk(ear,.373,.079,.058),5.);
    d=paint(d,disk(ear-vec3(0.,0.,.052),.274,.052,.042),6.);
    d=paint(d,torus(ear-vec3(0.,0.,.108),.199,.028),7.);
    d=paint(d,disk(ear-vec3(0.,0.,.106),.149,.038,.032),2.);
    d=paint(d,capsule(ear,vec3(-.039,-.066,.147),vec3(.039,.066,.147),.029),8.);
    // Hinged triangular ears with illuminated interiors.
    vec3 h=vec3(abs(q.x)-.616,q.y-.736,q.z-.012);
    h.xy*=rot(-.346+.085*cos(2.*t));
    h.yz*=rot(-.18);
    float wedge=max(h.y*.536+abs(h.x)*.845-.206,-h.y-.201);
    d=paint(d,extrude(wedge,h.z,.155,.071),1.);
    d=paint(d,extrude(wedge+.052,h.z-.147,.047,.024),6.);
    d=paint(d,extrude(wedge+.103,h.z-.193,.018,.011),9.);
    return d;
}
vec3 face(vec3 p,vec3 ref){
    vec3 q=localHead(p);
    vec2 uv=q.xy+vec2(0.,.023);
    float wink=1.-.95*pow(max(cos(t-1.34),0.),190.);
    float joy=smoothstep(.57,.97,cos(t-4.14));
    vec2 e=vec2(abs(uv.x+.033*cos(t))-.309,uv.y-.062);
    float blink=uv.x>0.?wink:1.;
    e.y-=clamp(e.y,-.079*blink,.079*blink);
    e.y/=max(.18,blink);
    float d=length(e)-.077;
    vec2 arch=vec2(abs(uv.x+.033*cos(t))-.309,uv.y-.042);
    d=mix(d,capsule(vec3(abs(arch.x),arch.y,0.),vec3(0.,.101,0.),vec3(.116,-.028,0.),.039),joy);
    vec2 smile=uv+vec2(0.,.088);
    float a=clamp(atan(smile.x,-smile.y),-1.09,1.09);
    d=min(d,length(smile-vec2(sin(a),-cos(a))*.124)-.022);
    vec3 c=vec3(.005,.004,.028)+vec3(.059,.024,.167)*max(0.,-uv.y);
    c+=vec3(.036,.062,.118)*smoothstep(.31,.39,ref.y-.3*ref.x);
    c+=vec3(.002,.003,.007)*(1.+sin(uv.y*197.));
    c+=vec3(.003,.529,.77)*exp(-max(d,0.)*17.)*.65;
    c=mix(c,vec3(.31,1.28,1.48),1.-smoothstep(0.,.009,d));
    vec2 pink=vec2(abs(uv.x)-.475,uv.y+.123);
    float blush=rounded(pink,vec2(.081,.026),.026);
    c+=vec3(1.2,.032,.219)*(1.-smoothstep(.0,.012,blush)+.36*exp(-max(blush,0.)*16.));
    return c;
}
vec2 vessel(vec3 p){
    vec3 u=p-vec3(0.,-.743,0.);
    float r=length(u.xz);
    vec2 d=vec2(disk(u.xzy,1.51,.27,.248),6.);
    d=paint(d,torus(u.xzy,1.478,.094),2.);
    d=paint(d,torus(u.xzy,1.567,.023),7.);
    d=paint(d,torus(u.xzy-vec3(0.,0.,.151),1.344,.148),1.);
    d=paint(d,disk(u.xzy-vec3(0.,0.,.216),1.207,.112,.081),5.);
    d=paint(d,torus(u.xzy-vec3(0.,0.,.324),1.015,.104),2.);
    d=paint(d,torus(u.xzy-vec3(0.,0.,.373),1.108,.025),9.);
    d=paint(d,disk(u.xzy-vec3(0.,0.,.301),1.038,.052,.033),4.);
    vec3 blip=repeatPolar(u,14.,t*2./7.);
    d=paint(d,disk((blip-vec3(1.465,.17,0.)).zyx,.072,.046,.019),4.);
    d=paint(d,disk((blip-vec3(1.494,.17,0.)).zyx,.047,.026,.017),8.);
    d=paint(d,disk(u.xzy+vec3(0.,0.,.234),1.19,.176,.14),11.);
    d=paint(d,disk(u.xzy+vec3(0.,0.,.353),.915,.162,.111),4.);
    d=paint(d,torus(u.xzy+vec3(0.,0.,.412),.921,.049),9.);
    d=paint(d,disk(u.xzy+vec3(0.,0.,.505),.669,.095,.066),7.);
    // A pair of engine pods close to the hull.
    vec3 wing=vec3(abs(u.x)-1.356,u.y-.153,u.z+.324);
    wing.xy*=rot(-.334);
    d=paint(d,sdBox(wing,vec3(.221,.236,.466),.218),5.);
    d=paint(d,disk(wing-vec3(0.,0.,.387),.156,.066,.033),4.);
    d=paint(d,disk(wing-vec3(0.,0.,.449),.115,.042,.038),7.);
    return d;
}
vec2 scene(vec3 p){
    vec2 d=helmet(localHead(p));
    vec2 craft=vessel(p);
    if(craft.x<d.x)d=craft;
    // A little suit, an orange scarf, and two mitts on the cockpit rim.
    d=paint(d,sdBox(p-vec3(0.,-.328,0.),vec3(.603,.364,.536),.303),11.);
    d=paint(d,torus((p+vec3(0.,.173,0.)).xzy,.525,.117),5.);
    vec3 hand=vec3(abs(p.x)-.63,p.y+.28,p.z-.887);
    hand.xy*=rot(.18);
    d=paint(d,sdBox(hand,vec3(.203,.151,.18),.139),1.);
    d=paint(d,capsule(hand,vec3(-.124,-.018,.015),vec3(-.208,.018,.055),.077),17.);
    return d;
}
