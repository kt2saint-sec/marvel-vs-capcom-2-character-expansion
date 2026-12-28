/* Included by the private Linux guest compositor, inside its Dante branch.
 * All effects die with the owning action. No detached screen-space sprites. */
switch (a) {
case 37: /* Rain Storm */
    if (t>=5 && t<22) {
        for (int i=0;i<2;++i) {
            float x=i ? 23 : 5, y=18-((t*21+i*41)%110);
            dv_burst(c,x,16,8,t+i,fire);
            dv_lance(c,x,y,x+5,y-38,1.5f,fire);
        }
    }
    return;
case 38: case 62: /* held shots */
    dv_curve(c,57,61,8+.25f*t,.41f*t,.11f*t,a==38 ? amethyst : ice);
    return;
case 39: case 63:
    if (f->attack) {
        float x=46+12*(a==39 ? (t-4)%6 : (t-4));
        dv_lance(c,x-18,55,x+19,55,4,amethyst);
        dv_burst(c,x,55,9,t,ice);
    }
    return;
case 40: /* Acid Rain */
    if (t<12) dv_lance(c,38,87,55,87+12*t,3,amethyst);
    else if (t<33) for (int i=0;i<4;++i) {
        float x=18+18*i, y=166-((t*15+i*41)%155);
        dv_lance(c,x+8,y+37,x,y,3,amethyst);
        if (y<42) dv_burst(c,x,9,12,t,ice);
    }
    return;
case 43: case 44: /* rocket salvo, cable */
    if (a==44 && t>=6 && t<18) {
        float tip=48+8*(t<12 ? t-6 : 18-t);
        dv_lance(c,42,56,tip,52,2,ice);
        dv_lance(c,tip,52,tip-8,60,3,fire);
    } else if (a==43 && t>=12 && t<30) {
        for (int i=0;i<3;++i) {
            float x=58+((t*9+i*13)%48), y=56+(i-1)*(x-58)*.26f;
            dv_lance(c,x-26,y,x,y,3.5f,hot);
            dv_burst(c,x,y,5,t,fire);
        }
    }
    return;
case 45: /* Drive */
    if (f->attack) dv_curve(c,34+(t-14)*12,55,48,-1.47f,0,hot);
    return;
case 46: case 50: /* shotgun */
    if (f->attack) {
        dv_burst(c,54,58,13,t,fire);
        for (int i=-2;i<=2;++i) dv_lance(c,54,57,88,57+i*7,2,fire);
    }
    return;
case 48: case 49:
    if (f->attack) dv_curve(c,28,56,47,.39f*t,.83f,ice);
    return;
case 52: case 53:
    if (t>=8 && t<(a==52 ? 24 : 31))
        for (int i=0;i<4;++i) dv_curve(c,32,20+i*28,23+i*6,.45f*t+i,-.2f,i%2 ? ice : hot);
    return;
case 55: case 56: case 57:
    if (f->attack) {
        dv_burst(c,32,14,22,t,hot);
        for (int i=0;i<4;++i) dv_lance(c,21+i*8,4,26+i*9,45+(i%3)*19,6,i%2 ? fire : hot);
    }
    return;
case 66:
    if (t<20) for (int i=0;i<2;++i)
        dv_curve(c,0,51,19+3*t,.27f*t+i*3.14f,1.1f,hot);
    return;
case 69:
    if (f->attack) {
        float x=52,y=60;
        for (int i=0;i<8;++i) {
            float next=56+8*sinf(t*1.4f+i*2.1f);
            dv_lance(c,x,y,x+16,next,2.6f,amethyst);
            x+=16; y=next;
        }
        dv_burst(c,52,60,13,t,ice);
    }
    return;
case 70:
    if (t>=5 && t<30)
        for (int i=0;i<3;++i) dv_curve(c,30-i*23,48,33+i*5,.58f*t+i,1.57f,hot);
    return;
case 71:
    if (t>=66 && t<70) dv_burst(c,34,53,8+(t-66)*4,t,hot);
    if (f->attack) {
        dv_lance(c,34,52,110,51,t>=70 ? 6 : 2,hot);
        if (t>=70) dv_burst(c,78,50,28,t,fire);
    } else if (t>=12 && t<66)
        for (int i=0;i<3;++i) dv_lance(c,0,23+i*21,-78,30+i*19,2,hot);
    return;
}
