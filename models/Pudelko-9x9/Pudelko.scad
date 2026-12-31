// Łap Lwa 9×9 — all dimensions in millimetres.
// 40 pawns in two layers (5 × 4 × 2); board folded along the two seams.
part = "base"; // [base,lid]
ix=205; iy=197; depth=36;
wall=1.8; floor=1.6; roof=1.6;
gap=0.45; skirt=8; radius=2.5;
bx=ix+2*wall; by=iy+2*wall;
lx=bx+2*(gap+wall); ly=by+2*(gap+wall);
$fn=40;
module rr(x,y,r) {
    offset(r=r) square([x-2*r,y-2*r],center=true);
}
module box(x,y,h,r) { linear_extrude(h) rr(x,y,r); }
module base(){
    union(){
        difference(){
            box(bx,by,depth+floor,radius);
            translate([0,0,floor]) box(ix,iy,depth+1,max(.7,radius-wall));
        }
        // Retain 5 × 4 pawns per layer; spare compartment for accessories.
        // Top of separator is at height 31 above the floor, below the folded board.
        translate([0,-iy/2+164+wall/2,floor/2+31/2])
            cube([ix+wall,wall,floor+31],center=true);
    }
}
module lid(){
    difference(){
        box(lx,ly,roof+skirt,radius+wall+gap);
        translate([0,0,roof]) box(bx+2*gap,by+2*gap,skirt+1,radius+gap);
        // Finger access on opposite sides, open at skirt edge.
        for(s=[-1,1])
            translate([s*lx/2,0,roof+skirt])
                rotate([0,90,0]) cylinder(h=wall*4,r=5,center=true,$fn=48);
        // Recessed title on the outside; face down when printing.
        translate([0,8,-.1]) linear_extrude(.5)
            mirror([1,0,0]) text("ZWIERZOSZACHY",size=12,halign="center",valign="center",font="DejaVu Sans:style=Bold");
        translate([0,-12,-.1]) linear_extrude(.5)
            mirror([1,0,0]) text("9 x 9",size=11,halign="center",valign="center",font="DejaVu Sans:style=Bold");
    }
}
if(part=="base") base();
if(part=="lid") lid();
