// Zwierzoszachy: 144 x 192 mm, 3 x 4, split across the middle line.
// Export: openscad -D 'part="A"' -o A.stl Plansza.scad
// Parts: A, B, grid, clip, open, closed. Millimetres.
part="open";
W=144; L=96; wall=1.6; floor=0.4; lip=17.6;
axis=18.1; R=3.45; space=0.42; pin=3.25;
ink=0.32; line=1.4; eps=0.022; angle=0; gap=0.16;
module box(x,y,z,dx,dy,dz) { translate([x,y,z]) cube([dx,dy,dz]); }
module grid(h=ink) {
  intersection() {
    box(0,0,0,W,L-gap,h);
    union() {
      for(x=[line/2,48,96,W-line/2])
        box(x-line/2,0,0,line,L,h);
      for(y=[line/2,48,L])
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
module ledge(){
  // Mating rail for the removable closure clip.
  for(x=[62]) hull(){
    box(x,0.06,12.95,20,0.72,0.38);
    box(x,-2.35,15.55,20,2.85,1.85);
  }
}
module tray(b=false) {
  difference() {
    union() {
      box(0,0,0,W,L-gap,floor);
      box(0,0,0,W,wall,lip);
      box(0,L-wall,0,W,wall-gap,lip);
      box(0,0,0,wall,L-gap,lip);
      box(W-wall,0,0,wall,L-gap,lip);
      for(x=[18,48,72,96,126]) box(x-0.6,0.5,floor-eps,1.2,L-1,0.82);
      for(y=[12,24,48,72,84]) box(0.5,y-0.6,floor-eps,W-1,1.2,0.82);
      // 42 mm locating envelope for each 40 mm square; interrupted guides leave finger room.
      for(x=[48,96],y=[24,72]){
        for(s=[-1,1]){
          xx=s<0?x-22.3:x+21;
          box(xx,y-13,floor-eps,1.3,26,4.2);
          yy=s<0?y-22.3:y+21;
          box(x-12,yy,floor-eps,24,1.3,4.2);
        }
      }
      // Short ribs stiffen the long walls without thickening the board.
      for(x=[0.6,W-3.0],y=[17,46,76]) hull(){
        box(x,y,floor-eps,2.4,1.6,0.7);
        box(x<W/2?x:x+1.6,y,10,0.8,1.6,0.4);
      }
      ledge();
      for(c=[22,122],s=spans(c,b)) hinge(s[0],s[1]);
    }
    // Bore through the union: the rim must not block the lower sector.
    for(c=[22,122]) bore(c-10.08,20.16);
    // Clearance for the opposite leaf in both the flat and folded positions.
    for(c=[22,122],s=spans(c,!b)) disc_x(s[0]-0.17,s[1]-s[0]+0.34,R+0.38);
    for(s=[[-0.1,12],[32,38],[106,112],[132,144.1]]) disc_x(s[0],s[1]-s[0],3.72);
    // Inlay volume shares a flat, non-overlapping interface with the base.
    translate([0,0,-eps]) grid(ink+eps);
  }
}
module clip(h=17) {
  // Printing orientation: flat C-shaped profile on the plate.
  linear_extrude(height=h)
    polygon([[0,0],[2.85,0],[2.85,1.25],[1.40,1.25],
      [1.40,7.73],[2.85,7.73],[2.85,8.98],[0,8.98]]);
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
module assembled_clip(x=63.5) {
  multmatrix([[0,0,1,x],[1,0,0,-4.8],[0,1,0,13.61],[0,0,0,1]]) clip();
}
if(part=="testclip") intersection(){
  union(){solidleaf();fold(180) solidleaf(true);}
  assembled_clip();
}
if(part=="A") tray(false);
if(part=="B") tray(true);
if(part=="grid") grid();
if(part=="clip") clip();
if(part=="open"){leaf(); fold() leaf(true);}
if(part=="closed"){leaf();fold(180) leaf(true);color("#2e576b") assembled_clip();}
if(part=="testcollision"){
  intersection(){solidleaf();fold(angle) solidleaf(true);}
}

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
  for(c=[22,122]) color("#b6dbd8") mounted_axle(c,c>72);
}
if(part=="testhardware") intersection(){
  union(){solidleaf();fold(angle) solidleaf(true);}
  union(){mounted_axle(22,false);mounted_axle(122,true);}
}
