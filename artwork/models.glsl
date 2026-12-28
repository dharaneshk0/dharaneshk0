// Project still lifes. Model 1 is Proxie, 2 is Storage Reviewer,
// 3 is SmartSDLC and 4 is HDI Predictor.
const float span=3.64;
void placeCamera(inout vec3 ro,inout vec3 rd){
    float yaw=.38+.48*sin(t),pitch=.18+.11*cos(t);
    #if MODE==2
    pitch=.433+.09*cos(t);
    yaw=.49+.43*sin(t);
    #elif MODE==3
    pitch=.135+.12*cos(t+.81);
    yaw=-.38+.32*sin(t);
    #elif MODE==4
    pitch=.27+.124*cos(t-.5);
    yaw=.33+.24*sin(t);
    #endif
    ro.y-=.068*sin(t);
    ro.xy*=rot(.085*sin(t+.85));
    ro.yz*=rot(pitch);rd.yz*=rot(pitch);
    ro.xz*=rot(yaw);rd.xz*=rot(yaw);
}
vec2 scene(vec3 p){
    vec2 d=vec2(5.,0.);
    #if MODE==1
    // Studio microphone with a pivoting grille, a yoke and a live meter.
    vec3 m=p-vec3(0.,.426,0.);
    m.yz*=rot(-.149+.22*sin(t+.48));
    d=paint(d,disk(m.xzy,.586,.905,.414),1.);
    d=paint(d,disk(m.xzy,.61,.196,.066),15.);
    d=paint(d,torus(m.xzy-vec3(0.,0.,.173),.589,.028),7.);
    d=paint(d,torus(m.xzy+vec3(0.,0.,.173),.589,.028),7.);
    vec3 grille=vec3(m.x,m.y-.467,m.z-.367);
    grille.z+=.845*m.x*m.x;
    for(int i=-1;i<=1;i++){
        float k=float(i);
        d=paint(d,sdBox(grille-vec3(0.,.127*k,.183-.031*k),vec3(.363-.052*k,.043,.075),.039),2.);
    }
    d=paint(d,panel(m-vec3(0.,0.,.593),vec2(.398,.175),.052,.129,.028),2.);
    for(int i=-4;i<=4;i++){
        float k=float(i);
        float h=.034+.087*pow(.5+.5*sin(t*4.+k),2.);
        d=paint(d,sdBox(m-vec3(.073*k,0.,.648),vec3(.019,h,.017),.014),i>1?8.:7.);
    }
    vec3 u=vec3(abs(p.x),p.y-.241,p.z);
    d=paint(d,sdBox(u-vec3(.814,-.06,0.),vec3(.083,.589,.112),.077),6.);
    d=paint(d,disk((u-vec3(.75,.161,0.)).zyx,.196,.204,.065),5.);
    d=paint(d,disk((u-vec3(.953,.161,0.)).zyx,.113,.037,.023),14.);
    float a=clamp(atan(u.x,-u.y-.41),0.,PI*.5);
    d=paint(d,length(vec3(u.x-.816*sin(a),u.y+.407+.816*cos(a),u.z))-.088,6.);
    d=paint(d,disk((p+vec3(0.,1.13,0.)).xzy,.119,.224,.042),10.);
    d=paint(d,disk((p+vec3(0.,1.335,0.)).xzy,.71,.135,.109),11.);
    d=paint(d,torus((p+vec3(0.,1.362,0.)).xzy,.694,.027),7.);
    #elif MODE==2
    // Independently suspended layers with a spinning drive platter.
    for(int i=-1;i<=1;i++){
        float k=float(i);
        vec3 q=p-vec3(0.,k*(.638-.076*cos(t))+.044*sin(t+k),0.);
        q.xz*=rot(.14*k*sin(t+.97));
        d=paint(d,sdBox(q,vec3(1.02,.221,.879),.143),i==1?1.:i==0?17.:6.);
        d=paint(d,panel(q-vec3(0.,0.,.868),vec2(.885,.134),.049,.107,.03),2.);
        d=paint(d,sdBox(q-vec3(-.218,0.,.918),vec3(.512,.043,.018),.018),i==1?9.:7.);
        d=paint(d,disk(q-vec3(.674,0.,.92),.065,.021,.016),8.);
        d=paint(d,disk(q-vec3(.485,0.,.92),.065,.021,.016),sin(t*3.+k)>0.?13.:7.);
        if(i==1){
            vec3 r=q.xzy-vec3(0.,0.,.233);
            d=paint(d,disk(r,.738,.055,.032),2.);
            d=paint(d,disk(r-vec3(0.,0.,.055),.665,.033,.023),10.);
            d=paint(d,disk(r-vec3(0.,0.,.087),.247,.047,.026),5.);
            d=paint(d,torus(r-vec3(0.,0.,.091),.45,.016),11.);
            d=paint(d,torus(r-vec3(0.,0.,.091),.539,.016),6.);
            r.xy*=rot(2.*t);
            d=paint(d,disk(r-vec3(.485,0.,.093),.068,.016,.015),12.);
        }
    }
    #elif MODE==3
    // Three-dimensional code windows, brackets and a check emblem.
    vec3 back=p-vec3(-.18,.263,-.341);
    back.xy*=rot(.154);
    d=paint(d,panel(back,vec2(1.111,.862),.098,.164,.052),12.);
    d=paint(d,panel(p,vec2(1.165,.91),.149,.215,.081),6.);
    d=paint(d,panel(p-vec3(0.,0.,.093),vec2(1.136,.882),.103,.19,.071),17.);
    d=paint(d,panel(p-vec3(0.,-.128,.186),vec2(1.034,.675),.055,.148,.047),16.);
    for(int i=0;i<3;i++)d=paint(d,disk(p-vec3(-.872+float(i)*.212,.7,.205),.068,.051,.027),i==0?12.:i==1?14.:13.);
    vec3 m=p-vec3(-.064,-.114,.286);
    m.xy*=rot(.08*sin(t));
    d=paint(d,capsule(m,vec3(-.156,-.359,0.),vec3(.121,.374,0.),.079),9.);
    m.xy=abs(m.xy);
    d=paint(d,capsule(m,vec3(.407,.276,0.),vec3(.702,0.,0.),.081),7.);
    vec3 q=p-vec3(.894,-.703+.144*sin(t+.81),.56);
    q.xz*=rot(.274*cos(t));
    d=paint(d,disk(q,.467,.127,.086),13.);
    d=paint(d,torus(q-vec3(0.,0.,.094),.419,.032),7.);
    d=paint(d,capsule(q,vec3(-.224,.0,.132),vec3(-.06,-.154,.132),.056),2.);
    d=paint(d,capsule(q,vec3(-.06,-.154,.132),vec3(.214,.156,.132),.056),2.);
    #else
    // An axis-tilted globe behind three columns of changing height.
    vec3 q=p-vec3(-.14,.25,-.21);
    q.xy*=rot(-.322);
    q.xz*=rot(t);
    d=paint(d,length(q)-.988,15.);
    for(int i=-2;i<=2;i++){
        float h=float(i)*.361;
        d=paint(d,torus(q.xzy-vec3(0.,0.,h),sqrt(.98-h*h),.019),7.);
    }
    for(int i=0;i<6;i++){
        q.xz*=rot(PI/6.);
        d=paint(d,torus(q,.992,.017),13.);
    }
    d=paint(d,torus(q.xzy,1.173,.047),14.);
    d=paint(d,length(q-vec3(1.17,0.,0.))-.125,12.);
    for(int i=0;i<3;i++){
        float k=float(i),h=.26+.184*k+.079*sin(2.*t-k);
        vec3 b=p-vec3(-.204+k*.475,h-1.11,.866);
        d=paint(d,sdBox(b,vec3(.212,h,.213),.064),i==0?12.:i==1?5.:14.);
    }
    #endif
    return d;
}
