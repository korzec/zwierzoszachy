// 40 mm × 40 mm × 15 mm. Both faces share the +Y forward axis.
part="lion"; reverse=""; ink_only=false; $fn=32;
eps=.012;
edge=.65;
h=15;
module rounded_square(w,r) {
  offset(r=r) square([w-2*r,w-2*r],center=true);
}
module bevel_tile(){
  hull(){
    linear_extrude(eps) rounded_square(40-2*edge,3-edge);
    translate([0,0,edge]) linear_extrude(h-2*edge) rounded_square(40,3);
    translate([0,0,h-eps]) linear_extrude(eps) rounded_square(40-2*edge,3-edge);
  }
}
include <contours.scad>
module top_ink(extra=0){
  translate([0,0,h-.84]) linear_extrude(.84+extra) common_art(part);
}
module reverse_ink(extra=0){
  if(reverse!="") mirror([1,0,0])
    translate([0,0,-extra]) linear_extrude(.56+extra) common_art(reverse);
}
if(ink_only){
  top_ink();
  reverse_ink();
} else difference(){
  bevel_tile();
  top_ink(eps);
  reverse_ink(eps);
}
