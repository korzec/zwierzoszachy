'use strict';

const $ = id => document.getElementById(id);
const canvas = $('view'), status = $('status'), pick = $('piece');
const modelURL = $('download').href;
const readXML = s => {
  const x = new DOMParser().parseFromString(s,'application/xml');
  if (x.querySelector('parsererror')) throw Error('Nieprawidłowy XML w 3MF');
  return x;
};
const children = (n,k) => [...n.children].filter(c => c.localName === k);
const first = (n,k) => children(n,k)[0];
const attr = (n,k) => n.getAttribute(k);
const nums = (n,keys) => keys.map(k => Number(attr(n,k)));
const subtract = (a,b) => a.map((v,i)=>v-b[i]);
const cross = (a,b) => [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const identity = p => p;
function transform(el) {
  const value = attr(el,'transform');
  if (!value) return identity;
  const m = value.trim().split(/\s+/).map(Number);
  if (m.length !== 12 || !m.every(Number.isFinite)) throw Error('Nieprawidłowe położenie modelu');
  return ([x,y,z]) => [0,1,2].map(i=>x*m[i]+y*m[i+3]+z*m[i+6]+m[i+9]);
}

async function unpack(buffer, names) {
  const d = new DataView(buffer);
  const u32 = p => d.getUint32(p,true), u16 = p => d.getUint16(p,true);
  let e = d.byteLength - 22;
  const firstPossible = Math.max(0,e-65535);
  while(e>=firstPossible && u32(e)!==0x06054b50) --e;
  if(e<firstPossible) throw Error('To nie jest archiwum 3MF');
  const results = new Map(), decoder = new TextDecoder(), count = u16(e+10);
  let p = u32(e+16);
  for(let i=0;i<count;i++) {
    if(u32(p)!==0x02014b50) throw Error('Nieprawidłowy katalog 3MF');
    const size = u32(p+20), total = u32(p+24), off = u32(p+42), n = u16(p+28);
    const name=decoder.decode(new Uint8Array(buffer,p+46,n));
    if(names.has(name)) {
      if(total > 30e6 || u32(off)!==0x04034b50) throw Error('Nieprawidłowa część 3MF');
      const bytes=new Uint8Array(buffer,off+30+u16(off+26)+u16(off+28),size);
      if(u16(p+10)===0) results.set(name,decoder.decode(bytes));
      else if(u16(p+10)===8) {
        const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
        results.set(name,await new Response(stream).text());
      } else throw Error('Nieobsługiwana kompresja 3MF');
    }
    p+=46+n+u16(p+30)+u16(p+32);
  }
  return results;
}

function readPieces(model, cfg, profile) {
  const root=readXML(model).documentElement;
  const conf=readXML(cfg).documentElement;
  const objects=new Map(children(first(root,'resources'),'object').map(x=>[attr(x,'id'),x]));
  const settings=new Map(children(conf,'object').map(x=>[attr(x,'id'),x]));
  const palette=JSON.parse(profile).filament_colour;
  const color=n=>{
    const hex=palette[n-1] || '#fff1d9';
    return [1,3,5].map(i=>parseInt(hex.slice(i,i+2),16)/255);
  };
  return children(first(root,'build'),'item').map(item=>{
    const id=attr(item,'objectid'), confObject=settings.get(id);
    const parts=new Map(children(confObject,'part').map(part=>{
      const slot=children(part,'metadata').find(x=>attr(x,'key')==='extruder');
      return [attr(part,'id'),color(slot ? Number(attr(slot,'value')) : 1)];
    }));
    const arrays=[];
    function append(objectID, apply, depth=0) {
      const o=objects.get(objectID);
      if(!o || depth>8) throw Error('Brak części modelu');
      const mesh=first(o,'mesh');
      if(mesh){
        const verts=children(first(mesh,'vertices'),'vertex').map(v=>apply(nums(v,['x','y','z'])));
        const rgb=parts.get(objectID) || color(1);
        for(const t of children(first(mesh,'triangles'),'triangle')){
          const points=nums(t,['v1','v2','v3']).map(i=>verts[i]);
          const normal=cross(subtract(points[1],points[0]),subtract(points[2],points[0]));
          const length=Math.hypot(...normal);
          if(length>0) for(const q of points) arrays.push(...q,...normal.map(x=>x/length),...rgb);
        }
      } else for(const c of children(first(o,'components'),'component')){
        const step=transform(c);
        append(attr(c,'objectid'),p=>apply(step(p)),depth+1);
      }
    }
    append(id,transform(item));
    return {name:attr(objects.get(id),'name'), data:new Float32Array(arrays)};
  });
}

// A canvas renderer keeps the viewer usable where WebGL is disabled.
function softwareRenderer(pieces) {
  const ctx=canvas.getContext('2d',{alpha:false});
  if(!ctx) throw Error('Rysowanie 3D jest niedostępne w tej przeglądarce');
  for(const piece of pieces) {
    const faces=[], data=piece.data;
    for(let i=0;i<data.length;i+=27) faces.push({
      p:[0,9,18].map(j=>[data[i+j],data[i+j+1],data[i+j+2]]),
      n:[data[i+3],data[i+4],data[i+5]],
      rgb:[data[i+6],data[i+7],data[i+8]].map(x=>255*x)
    });
    piece.faces=faces;
  }
  const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
  return (active,centre,r,u,d,zoom,radius,w,h)=>{
    ctx.fillStyle='#1d2826';ctx.fillRect(0,0,w,h);
    const scale=zoom/radius*Math.min(w,h)/2, light=d.map((x,i)=>x*.72-r[i]*.35+u[i]*.57);
    const lightNorm=Math.hypot(...light), faces=[];
    for(const piece of active) for(const f of piece.faces) {
      if(dot(f.n,d)<=0) continue;
      const p=f.p.map(v=>subtract(v,centre));
      faces.push({depth:p.reduce((sum,v)=>sum+dot(v,d),0)/3,
        pts:p.map(v=>[w/2+scale*dot(v,r),h/2-scale*dot(v,u)]),
        f});
    }
    faces.sort((a,b)=>a.depth-b.depth);
    ctx.lineJoin='round';ctx.lineWidth=.6;
    for(const {pts,f} of faces){
      const k=.60+.40*Math.max(0,dot(f.n,light)/lightNorm);
      ctx.fillStyle=ctx.strokeStyle='rgb('+f.rgb.map(x=>Math.round(x*k)).join(',')+')';
      ctx.beginPath();ctx.moveTo(...pts[0]);ctx.lineTo(...pts[1]);ctx.lineTo(...pts[2]);ctx.closePath();
      ctx.stroke();ctx.fill();
    }
  };
}

function webGLRenderer(gl,pieces) {
  const vertex=`
    attribute vec3 p, n, c;
    uniform vec3 centre, right, up, towards;
    uniform vec2 scale;
    uniform float depth;
    varying vec3 colour;
    void main() {
      vec3 q=p-centre;
      gl_Position=vec4(dot(q,right)*scale.x,dot(q,up)*scale.y,-dot(q,towards)*depth,1.);
      vec3 l=normalize(towards*.72+right*(-.35)+up*.57);
      colour=c*(.60+.40*max(0.,dot(n,l)));
    }`;
  const fragment='precision mediump float; varying vec3 colour; void main(){gl_FragColor=vec4(colour,1.);}';
  const program=gl.createProgram();
  for(const [type,src] of [[gl.VERTEX_SHADER,vertex],[gl.FRAGMENT_SHADER,fragment]]){
    const sh=gl.createShader(type);
    gl.shaderSource(sh,src);gl.compileShader(sh);
    if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(sh));
    gl.attachShader(program,sh);
  }
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  const locations=['p','n','c'].map(k=>gl.getAttribLocation(program,k));
  const uni=Object.fromEntries(['centre','right','up','towards','scale','depth'].map(k=>[k,gl.getUniformLocation(program,k)]));
  for (const [i,p] of pieces.entries()) {
    p.buffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,p.buffer);
    gl.bufferData(gl.ARRAY_BUFFER,p.data,gl.STATIC_DRAW);
  }
  return (active,centre,r,up,d,zoom,radius,w,h)=>{
    gl.viewport(0,0,w,h); gl.enable(gl.DEPTH_TEST);
    gl.clearColor(.115,.155,.150,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const s=zoom/radius;
    gl.uniform3fv(uni.centre,centre);gl.uniform3fv(uni.right,r);gl.uniform3fv(uni.up,up);
    gl.uniform3fv(uni.towards,d);
    gl.uniform2f(uni.scale,s*Math.min(1,h/w),s*Math.min(1,w/h));gl.uniform1f(uni.depth,.87/radius);
    for(const x of active) {
      gl.bindBuffer(gl.ARRAY_BUFFER,x.buffer);
      for(const [i,l] of locations.entries()){gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,3,gl.FLOAT,false,36,i*12);}
      gl.drawArrays(gl.TRIANGLES,0,x.data.length/9);
    }
  };
}

function start(pieces) {
  const gl=canvas.getContext('webgl',{antialias:true});
  const paint=gl ? webGLRenderer(gl,pieces) : softwareRenderer(pieces);
  for(const [i,p] of pieces.entries()){
    pick.add(new Option(p.name.replace('Zyrafa','Żyrafa').replace('Slon','Słoń').replace('Mikolaj','Mikołaj'),String(i)));
  }
  let yaw=.20, elevation=1.02, zoom=1, active=pieces, centre, radius, moved=null, frame=0;
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  function fit() {
    const low=[Infinity,Infinity,Infinity], high=[-Infinity,-Infinity,-Infinity];
    for(const {data} of active) for(let j=0;j<data.length;j+=9) for(let k=0;k<3;k++){
      low[k]=Math.min(low[k],data[j+k]); high[k]=Math.max(high[k],data[j+k]);
    }
    centre=low.map((v,i)=>(v+high[i])/2);
    radius=Math.hypot(...subtract(high,low))*.51;
  }
  function draw(){
    frame=0;
    const px=Math.min(devicePixelRatio||1,2);
    const w= Math.max(1,Math.round(canvas.clientWidth*px)), h=Math.max(1,Math.round(canvas.clientHeight*px));
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
    const r=[Math.cos(yaw),Math.sin(yaw),0];
    const up=[-r[1]*Math.sin(elevation),r[0]*Math.sin(elevation),Math.cos(elevation)];
    paint(active,centre,r,up,cross(r,up),zoom,radius,w,h);
  }
  const queue=()=>{if(!frame) frame=requestAnimationFrame(draw);};
  function turn(dx,dy){yaw+=dx;elevation=clamp(elevation+dy,-1.56,1.56);queue();}
  function magnify(ratio){zoom=clamp(zoom*ratio,.55,4);queue();}
  function reset(){yaw=.20;elevation=1.02;zoom=1;queue();}
  canvas.onpointerdown = e=>{if(moved)return;canvas.setPointerCapture(e.pointerId);moved=e;};
  canvas.onpointermove = e=>{if(moved?.pointerId!==e.pointerId)return;turn((e.clientX-moved.clientX)*.013,(moved.clientY-e.clientY)*.013);moved=e;};
  canvas.onlostpointercapture=()=>{moved=null;};
  canvas.addEventListener('wheel',e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.0015));},{passive:false});
  canvas.onkeydown=e=>{
    const keys={ArrowLeft:()=>turn(-.16,0),ArrowRight:()=>turn(.16,0),ArrowUp:()=>turn(0,.15),ArrowDown:()=>turn(0,-.15),'+':()=>magnify(1.20),'-':()=>magnify(1/1.20),Home:reset};
    if(keys[e.key]){e.preventDefault();keys[e.key]();}
  };
  $('plus').onclick=()=>magnify(1.20);$('minus').onclick=()=>magnify(1/1.20);$('reset').onclick=reset;
  pick.onchange=()=>{active=pick.value===''?pieces:[pieces[Number(pick.value)]];fit();zoom=1;status.textContent=active.length===1 ? pick.selectedOptions[0].textContent : pieces.length+' pionków z pliku 3MF';queue();};
  new ResizeObserver(queue).observe(canvas);
  fit();draw();
  status.textContent=pieces.length+' pionków z pliku 3MF';
}

(async()=>{
  try{
    const response=await fetch(modelURL);
    if(!response.ok) throw Error('GitHub zwrócił HTTP '+response.status);
    const files=['3D/3dmodel.model','Metadata/model_settings.config','Metadata/project_settings.config'];
    const zip=await unpack(await response.arrayBuffer(),new Set(files));
    if(files.some(k=>!zip.has(k))) throw Error('Brak wymaganych danych w 3MF');
    start(readPieces(...files.map(k=>zip.get(k))));
  }catch(e){status.textContent='Nie można wyświetlić modelu: '+e.message;console.error(e);}
})();
