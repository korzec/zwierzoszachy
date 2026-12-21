// Zwierzoszachy: 141 x 188 mm, 3 x 4, split across the middle line.
// Export: openscad -D 'part="A"' -o A.stl Plansza.scad
// Parts: A, B, grid, pin, retainer, open, closed. Millimetres.
part="open";
W=141; L=94; wall=1.6; floor=0.6; lip=15.65;
axis=16.25; R=3.35; space=0.65; pin=3.65;
ink=0.32; line=1.4; eps=0.022; angle=0; gap=0.80;
module box(x,y,z,dx,dy,dz) { translate([x,y,z]) cube([dx,dy,dz]); }
module grid(h=ink) {
  intersection() {
    box(0,0,0,W,L-gap,h);
    union() {
      for(x=[line/2,W/3,2*W/3,W-line/2])
        box(x-line/2,0,0,line,L,h);
      for(y=[line/2,L/2,L-gap])
        box(0,y-line/2,0,W,line,h);
    }
  }
}
function spans(c,b) = b ?
  [[c-10,c-4.3-space],[c+4.3+space,c+10]] :
  [[c-4.3,c+4.3]];
module disc_x(x,len,r) {translate([x,L,axis]) rotate([0,90,0]) cylinder(r=r,h=len,$fn=48);}
module bore(x,len) {
  // 45-degree roof over the circular M3 bore avoids a flat ceiling.
  translate([x,L,axis]) multmatrix([[0,0,1,0],[1,0,0,0],[0,1,0,0],[0,0,0,1]])
    linear_extrude(height=len)
      hull() {
        circle(d=pin,$fn=36);
        polygon([[-0.8,1.32],[0,2.12],[0.8,1.32]]);
      }
}
module hinge(x0,x1) {
  difference() {
    union(){
      disc_x(x0,x1-x0,R);
      // A sloped heel joins the cylinder to the vertical case wall.
      hull(){
        box(x0,L-wall,axis-5.8,x1-x0,wall-0.15,0.65);
        box(x0,L-1.6,axis-3.60,x1-x0,1.6,0.65);
        box(x0,L-1.6,axis-2.85,x1-x0,0.9,1.35);
      }
    }
    bore(x0-eps,x1-x0+2*eps);
  }
}
// A single integrated spring tongue in a recessed front edge.
// Both the spring and its receiving ramp stay behind the outer board edge.
module latch(b){
  if (!b) {
    box(W/2-5,0.2,floor-eps,10,1.35,18.75-floor+eps);
    hull(){
      box(W/2-5,0.2,18.55,10,1.35,0.18);
      box(W/2-5,0.2,18.76,10,2.18,0.18);
      box(W/2-5,0.2,19.65,10,1.35,0.18);
    }
  } else hull(){
    box(W/2-5.5,2.55,13.58,11,0.6,0.15);
    box(W/2-5.5,1.78,14.88,11,1.37,0.55);
  }
}
// 40 mm tiles seat on the flat floor. Guides are open at both Y ends.
// Ramped X fingers narrow the entrance to 39.8 mm, with 40.7 mm below.
module keeper(x,y,s){
  x0=x+s*20.35;
  translate([x0,y,0]) scale([s,1,1]) {
    box(0,-5,floor-eps,1.15,10,8.2);
    hull(){
      box(0,-5,7.40,1.15,10,0.12);
      box(-0.45,-5,8.05,1.60,10,0.24);
      box(0,-5,8.60,1.15,10,0.18);
    }
  }
}
module tray(b=false) {
  difference() {
    union() {
      box(0,0,0,W,L-gap,floor);
      box(0,0,0,W/2-8,wall,lip);
      box(W/2+8,0,0,W/2-8,wall,lip);
      box(W/2-8.05,2.7,0,16.1,wall,lip);
      for(x=[W/2-8.8,W/2+7.2]) box(x,0,0,1.6,3.8,lip);
      box(0,L-wall-0.8,0,W,wall+0.8-gap,lip);
      box(0,0,0,wall,L-gap,lip);
      box(W-wall,0,0,wall,L-gap,lip);
      // Stiffening cross sits between, never beneath, the tiles.
      box(W/2-0.5,4,floor-eps,1,L-7,1);
      box(0.5,L/2-0.5,floor-eps,W-1,1,1);
      for(x=[W/2-22,W/2+22],y=[25,69]){
        for(side=[-1,1],dy=[-12,12]) keeper(x,y+dy,side);
        for(side=[-1,1])
          box(x-8,side<0?y-21.75:y+20.55,floor-eps,16,1.2,3.8);
      }
      // Seating pads square up the two rims, leaving 0.30 mm running clearance.
      for(x=[0,W-6]) box(x,0,lip-eps,6,wall,0.45+eps);
      latch(b);
      for(c=[22,W-22],seg=spans(c,b)) hinge(seg[0],seg[1]);
    }
    for(c=[22,W-22]) bore(c-10.08,20.16);
    for(c=[22,W-22],seg=spans(c,!b)) disc_x(seg[0]-0.33,seg[1]-seg[0]+0.66,R+0.72);
    for(seg=[[-0.1,12],[32,38],[W-38,W-32],[W-12,W+0.1]])
      disc_x(seg[0],seg[1]-seg[0],4.15);
    // Flat two-colour inlay; total thickness remains 0.60 mm on the lines.
    translate([0,0,-eps]) grid(ink+eps);
  }
}
module solidleaf(b=false){
  union(){ tray(b); grid(); }
}
module leaf(b=false) {
  color("#f6efe0") tray(b);
  color("#2e576b") grid();
}
module fold(a=0){
  translate([0,L,axis]) rotate([a,0,0]) translate([0,-L,-axis])
    translate([W,2*L,0]) rotate([0,0,180]) children();
}
if(part=="A") tray(false);
if(part=="B") tray(true);
if(part=="grid") grid();
if(part=="open"){leaf(); fold() leaf(true);}
if(part=="closed"){leaf(); fold(180) leaf(true);}
if(part=="testcollision") intersection(){solidleaf();fold(angle) solidleaf(true);}
module tiles(){
  for(x=[W/2-22,W/2+22],y=[25,69]) box(x-20,y-20,floor,40,40,15);
}
if(part=="testtiles") intersection(){tiles(); fold(angle) solidleaf(true);}
if(part=="testretainer") intersection(){tiles();solidleaf();}
// Replacement for M3 hardware. Lay the D-flat of each shaft on the plate.
pin_axis_from_plate=1.15;
groove_start=22.05; groove_end=23.70;
module revolved_pin(start,len,r1,r2) {
  translate([start,0,pin_axis_from_plate])
    rotate([0,90,0]) cylinder(h=len,r1=r1,r2=r2,$fn=48);
}
module printed_pin(){
  intersection(){
    union(){
      revolved_pin(0,1.64,2.85,2.85);
      revolved_pin(1.60,groove_start-1.60,1.50,1.50);
      revolved_pin(groove_start-0.03,groove_end-groove_start+0.06,1.10,1.10);
      revolved_pin(groove_end,1.02,1.50,1.50);
      revolved_pin(groove_end+1.00,1.20,1.50,1.05);
    }
    box(-1,-4,0,28,8,7);
  }
}
module retaining_clip(){
  // Rounded entry guides lead to a narrower throat. Install sideways.
  linear_extrude(height=1.2)
    difference(){
      circle(r=3.45,$fn=56);
      union(){
        circle(d=2.38,$fn=40);
        polygon([[0,-0.97],[1.72,-0.97],[3.25,-1.47],[4.3,-1.47],
          [4.3,1.47],[3.25,1.47],[1.72,0.97],[0,0.97]]);
      }
    }
}
module mounted_axle(c=22,right=false){
  if (!right) {
    translate([c-11.72,L,axis-pin_axis_from_plate]) printed_pin();
    translate([c+10.70,L,axis]) rotate([0,90,0]) rotate([0,0,180]) retaining_clip();
  } else {
    translate([c+11.72,L,axis-pin_axis_from_plate]) mirror([1,0,0]) printed_pin();
    translate([c-10.70,L,axis]) rotate([0,-90,0]) retaining_clip();
  }
}
if(part=="pin") printed_pin();
if(part=="retainer") retaining_clip();
if(part=="assembled_hardware") {
  leaf(); fold(angle) leaf(true);
  for(c=[22,W-22]) color("#b6dbd8") mounted_axle(c,c>72);
}
if(part=="testhardware") intersection(){
  union(){solidleaf();fold(angle) solidleaf(true);}
  union(){mounted_axle(22,false);mounted_axle(W-22,true);}
}
