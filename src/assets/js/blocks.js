// 積み木を描く部品（WebGL2。外部のライブラリは使わない）
// 真上から見た机に、板・円柱・三角柱を並べる。影は、広がりのある光が部品にどれだけさえぎられるかを、画素ごとに計算している。

export const MAX = 16;

const HEAD = `#version 300 es
precision highp float;
precision highp int;
`;
// 部品1つぶんの頂点：aC=角の中心、aD=角の丸みの向き、aP=断面（内側へ入る量、天面からの深さ、面の向き）
const SOLID_V = HEAD + `
layout(location=0) in vec2 aC;
layout(location=1) in vec2 aD;
layout(location=2) in vec3 aP;
uniform vec4 uV, uA, uB; uniform vec3 uE, uC;
out vec3 vP; out vec3 vN;
void main(){
  vec2 q=aC*uB.xy+aD*(uB.z-uC.z*aP.x), r=uA.zw;
  float z=aP.y<0.?uC.x:uC.y-uC.z*aP.y, w=(uE.z-z)/uE.z;
  vP=vec3(uA.xy+vec2(r.x*q.x-r.y*q.y,r.y*q.x+r.x*q.y),z);
  vN=vec3(vec2(r.x*aD.x-r.y*aD.y,r.y*aD.x+r.x*aD.y)*sqrt(max(0.,1.-aP.z*aP.z)),aP.z);
  gl_Position=vec4((vP.xy-uE.xy*z/uE.z-uV.xy*w)/uV.zw,(.5-z*.02)*w,w);
}`;
const FLOOR_V = HEAD + `
layout(location=0) in vec2 aC;
uniform vec4 uV; out vec3 vP; out vec3 vN;
void main(){ vP=vec3(uV.xy+aC*uV.zw,0.); vN=vec3(0.,0.,1.); gl_Position=vec4(aC,.5,1.); }`;
const SHADE = HEAD + `
#define N ${MAX}
uniform int uN, uI;            // 部品の数、いま描いている部品（-1 は机）
uniform vec4 bA[N], bB[N], bC[N]; uniform vec3 bK[N]; // 位置と向き、形、底と天面の高さと大きさ、色
uniform vec3 uE, uL, uG, uK;   // 目の位置、光の向き、机の色、部品の色
uniform float uS, uPx, uAmb;   // 光の広がり、1画素の大きさ、まわりの明るさ
in vec3 vP; in vec3 vN; out vec4 o;
// 輪郭までの距離（内側は負）
float sd(int j, vec2 l){
  vec4 b=bB[j];
  if(b.w<.5){ vec2 e=abs(l)-b.xy; return length(max(e,0.))+min(max(e.x,e.y),0.)-b.z; }
  vec2 q=vec2(.55,-1.)*b.x, p=vec2(abs(l.x),l.y-.6667*b.x);
  vec2 u=p-q*clamp(dot(p,q)/dot(q,q),0.,1.), v=p-q*vec2(clamp(p.x/q.x,0.,1.),1.);
  vec2 d=min(vec2(dot(u,u),p.x*q.y-p.y*q.x),vec2(dot(v,v),p.y-q.y));
  return -sqrt(d.x)*sign(d.y)-b.z;
}
vec3 srgb(vec3 c){ c=clamp(c,0.,1.); return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c)); }
float noise(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
void main(){
  vec3 p=vP, n=normalize(vN), alb=uI<0?uG:uK, bounce=vec3(0.);
  vec2 m=uL.xy/uL.z; float V=1., A=1., ndl=max(dot(n,uL),0.);
  for(int j=0;j<uN;j++){
    if(j==uI) continue;
    float g=bC[j].x-p.z, h=bC[j].y-p.z; if(h<.004) continue;
    vec2 d=p.xy-bA[j].xy, r=bA[j].zw, l=vec2(dot(d,r),dot(d,vec2(-r.y,r.x))), k=vec2(dot(m,r),dot(m,vec2(-r.y,r.x)));
    float R=bC[j].z;
    // まわりの光が、部品のそばでどれだけ減るか。減ったぶん、その部品の色が少し映る
    float reach=min(2.4*h,3.2);
    if(length(l)-R<reach){
      float s=sd(j,l), q=s>0.?h:max(g,.015), oc=.5*(1.-s/sqrt(s*s+q*q)), S=R*.62;
      oc*=S/(S+.75*max(s,0.)+.45*max(g,0.))*(1.-smoothstep(.3,1.,s/reach));
      A*=1.-oc; bounce+=oc*bK[j];
    }
    // 光に向かう線の上で、いちばん深くさえぎられるところを探す（黄金分割）
    if(ndl>0.){
      float a=max(g,0.), b=h, c=clamp(-dot(l,k)/dot(k,k),a,b);
      if(length(l+k*c)-R<uS*b+.05){
        float x=b-.618034*(b-a), y=a+.618034*(b-a), f=sd(j,l+k*x)/(uS*x+uPx), e=sd(j,l+k*y)/(uS*y+uPx);
        for(int i=0;i<6;i++){
          if(f<e){ b=y; y=x; e=f; x=b-.618034*(b-a); f=sd(j,l+k*x)/(uS*x+uPx); }
          else{ a=x; x=y; f=e; y=a+.618034*(b-a); e=sd(j,l+k*y)/(uS*y+uPx); }
        }
        V*=smoothstep(-1.,1.,min(f,e));
      }
    }
  }
  float key=(1.-uAmb)/uL.z, side=1.-n.z, near=uI<0?1.:smoothstep(-.35,1.1,p.z);
  vec3 sun=vec3(1.035,1.,.95), sky=(vec3(1.)-sun*(1.-uAmb))/uAmb;
  vec3 e=sun*key*ndl*V+sky*uAmb*(.5+.5*n.z)*mix(A,A*near,side)+uG*uAmb*.275*side*near+bounce*uAmb*.42, c=alb*e;
  if(uI>=0){ float s=max(dot(n,normalize(uL+normalize(uE-p))),0.); c+=(pow(s,90.)*.5+pow(s,14.)*.045)*V; }
  o=vec4(srgb(c)+(noise(gl_FragCoord.xy)-.5)/255.,1.);
}`;

const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
/** '#rrggbb' を、計算に使う明るさに直す */
export const hex = (h) => [1, 3, 5].map((i) => lin(parseInt(h.slice(i, i + 2), 16)));

/** 角を面取りした柱。corners は [角の中心x, y, 丸みのはじまり, おわり] */
function solid(corners, seg, steps = 5) {
  const ring = [], v = [], ix = [];
  for (const [x, y, a, b] of corners) for (let i = 0; i <= seg; i++) { const t = a + ((b - a) * i) / seg; ring.push([x, y, Math.cos(t), Math.sin(t)]); }
  const lv = [[0, -1, 0], [0, 1, 0]], n = ring.length;
  for (let i = 1; i <= steps; i++) { const f = (i / steps) * Math.PI / 2; lv.push([1 - Math.cos(f), 1 - Math.sin(f), Math.sin(f)]); }
  for (const l of lv) for (const r of ring) v.push(...r, ...l);
  for (let k = 0; k < lv.length - 1; k++) for (let i = 0; i < n; i++) { const a = k * n + i, b = k * n + ((i + 1) % n); ix.push(a, b, b + n, a, b + n, a + n); }
  const top = (lv.length - 1) * n; for (let i = 1; i < n - 1; i++) ix.push(top, top + i, top + i + 1);
  return { v: new Float32Array(v), i: new Uint16Array(ix) };
}
const Q = Math.PI / 2, SL = Math.atan2(0.55, 1);
const BOX = [[1, 1, 0, Q], [-1, 1, Q, 2 * Q], [-1, -1, 2 * Q, 3 * Q], [1, -1, 3 * Q, 4 * Q]];
const TRI = [[0, 2 / 3, SL, 2 * Q - SL], [-0.55, -1 / 3, 2 * Q - SL, 3 * Q], [0.55, -1 / 3, 3 * Q, 4 * Q + SL]];
const FLOOR = { v: new Float32Array([-1, -1, 0, 0, 0, 0, 0, 1, -1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, -1, 1, 0, 0, 0, 0, 0]), i: new Uint16Array([0, 1, 2, 0, 2, 3]) };

const LIGHT = [-0.6, 0.66, 0.78], SOFT = 0.2, AMB = 0.52, BEVEL = 0.045;

export class Blocks {
  constructor() {
    // iOS の Safari は、つくってから数秒たった canvas だと WebGL を使えないことがある。つくったら、すぐに使いはじめる
    const c = this.canvas = document.createElement('canvas'); c.width = c.height = 4;
    const gl = this.gl = c.getContext('webgl2', { antialias: true, alpha: false });
    if (!gl) throw new Error('WebGL2 を使えません');
    this.par = gl.getExtension('KHR_parallel_shader_compile');
    this.progs = [this.compile(FLOOR_V, SHADE), this.compile(SOLID_V, SHADE)];
    this.mesh = [this.upload(solid(BOX, 14)), this.upload(solid(TRI, 10))]; this.quad = this.upload(FLOOR);
    this.a = new Float32Array(MAX * 4); this.b = new Float32Array(MAX * 4); this.c = new Float32Array(MAX * 4); this.k = new Float32Array(MAX * 3);
  }
  compile(vs, fs) {
    const gl = this.gl, p = gl.createProgram();
    for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); gl.attachShader(p, h); }
    gl.linkProgram(p);
    return { p, u: {} };
  }
  /** 描く準備ができたか（待っているあいだは、下に敷いた画像が見えている） */
  ready() {
    if (this.ok) return true;
    const gl = this.gl, { par } = this;
    if (par && !this.progs.every(({ p }) => gl.getProgramParameter(p, par.COMPLETION_STATUS_KHR))) return false;
    for (const { p, u } of this.progs) {
      if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('WebGL の準備に失敗しました ' + (gl.getProgramInfoLog(p) || ''));
      for (let i = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) - 1; i >= 0; i--) { const { name } = gl.getActiveUniform(p, i); u[name.replace('[0]', '')] = gl.getUniformLocation(p, name); }
    }
    return (this.ok = true);
  }
  upload({ v, i }) {
    const gl = this.gl, a = gl.createVertexArray(); gl.bindVertexArray(a);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, v, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, i, gl.STATIC_DRAW);
    [[0, 2, 0], [1, 2, 8], [2, 3, 16]].forEach(([l, n, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 28, o); });
    return { a, n: i.length };
  }
  /**
   * list：部品の並び {x, y, a(回転), w, h, r(角の丸み), z(底の高さ), d(厚み), c(色), tri}
   * w, h：描く大きさ（px）。view：見える範囲 {x, y, hw, hh}。eye：目の位置。ground：机の色
   * できた絵は、this.canvas の左下 w×h に入る
   */
  draw(list, w, h, view, eye, ground) {
    const gl = this.gl, cv = this.canvas, { a, b, c, k } = this, kind = [];
    if (cv.width < w || cv.height < h) { cv.width = Math.max(cv.width, w); cv.height = Math.max(cv.height, h); }
    gl.viewport(0, 0, w, h); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.CULL_FACE);
    let n = 0;
    for (const q of list) {
      if (n >= MAX || q.w < 0.03 || q.h < 0.03 || q.d < 0.01) continue;
      const r = Math.max(0.02, Math.min(q.r, q.w / 2, q.tri ? 1 : q.h / 2)), t = q.z + q.d;
      a.set([q.x, q.y, Math.cos(q.a), Math.sin(q.a)], n * 4);
      if (q.tri) { b.set([q.w, q.w, r, 1], n * 4); c.set([q.z, t, q.w * 0.72 + r, 0], n * 4); }
      else { const x = q.w / 2 - r, y = q.h / 2 - r; b.set([x, y, r, 0], n * 4); c.set([q.z, t, Math.hypot(x, y) + r, 0], n * 4); }
      k.set(q.c, n * 3); kind.push([q.tri ? 1 : 0, Math.min(BEVEL, r * 0.9, q.d * 0.45)]); n++;
    }
    const s = Math.hypot(...LIGHT);
    for (const { p, u } of this.progs) {
      gl.useProgram(p);
      gl.uniform1i(u.uN, n); gl.uniform1i(u.uI, -1); gl.uniform4fv(u.bA, a); gl.uniform4fv(u.bB, b); gl.uniform4fv(u.bC, c); gl.uniform3fv(u.bK, k);
      gl.uniform3fv(u.uE, eye); gl.uniform3f(u.uL, LIGHT[0] / s, LIGHT[1] / s, LIGHT[2] / s); gl.uniform3fv(u.uG, ground); gl.uniform4f(u.uV, view.x, view.y, view.hw, view.hh);
      gl.uniform1f(u.uS, SOFT); gl.uniform1f(u.uPx, (view.hw / w) * 2.4); gl.uniform1f(u.uAmb, AMB);
    }
    const [floor, block] = this.progs;
    gl.useProgram(floor.p); gl.disable(gl.DEPTH_TEST); gl.bindVertexArray(this.quad.a); gl.drawElements(gl.TRIANGLES, 6, gl.UNSIGNED_SHORT, 0); gl.enable(gl.DEPTH_TEST);
    gl.useProgram(block.p);
    for (let i = 0; i < n; i++) {
      const m = this.mesh[kind[i][0]], u = block.u;
      gl.uniform1i(u.uI, i); gl.uniform4fv(u.uA, a.subarray(i * 4, i * 4 + 4)); gl.uniform4fv(u.uB, b.subarray(i * 4, i * 4 + 4));
      gl.uniform3f(u.uC, c[i * 4], c[i * 4 + 1], kind[i][1]); gl.uniform3fv(u.uK, k.subarray(i * 3, i * 3 + 3));
      gl.bindVertexArray(m.a); gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_SHORT, 0);
    }
  }
}
