snap internal
path search +.
load array_16x8_abut
proc rect {layer x1 y1 x2 y2} {
    box values $x1 $y1 $x2 $y2
    paint $layer
}
proc promote34 {x y} {
    rect metal3 [expr {$x-48}] [expr {$y-48}] [expr {$x+48}] [expr {$y+48}]
    rect metal4 [expr {$x-60}] [expr {$y-48}] [expr {$x+60}] [expr {$y+48}]
    box values [expr {$x-32}] [expr {$y-32}] [expr {$x+32}] [expr {$y+32}]
    contact via3
}
proc via12 {x y} {
    rect metal1 [expr {$x-34}] [expr {$y-34}] [expr {$x+34}] [expr {$y+34}]
    rect metal2 [expr {$x-34}] [expr {$y-34}] [expr {$x+34}] [expr {$y+34}]
    box values [expr {$x-26}] [expr {$y-26}] [expr {$x+26}] [expr {$y+26}]
    contact via1
}
proc via23 {x y} {
    rect metal2 [expr {$x-48}] [expr {$y-48}] [expr {$x+48}] [expr {$y+48}]
    rect metal3 [expr {$x-60}] [expr {$y-48}] [expr {$x+60}] [expr {$y+48}]
    box values [expr {$x-30}] [expr {$y-30}] [expr {$x+30}] [expr {$y+30}]
    contact via2
}
proc pin {name index x y} {
    box values [expr {$x-20}] [expr {$y-20}] [expr {$x+20}] [expr {$y+20}]
    label $name center metal4
    port make $index n
}

getcell bitcell_6t_abut child 0 0 parent 0 0
getcell bitcell_6t_abut child 0 0 parent 3450 0
getcell bitcell_6t_abut child 0 0 parent 6900 0
getcell bitcell_6t_abut child 0 0 parent 10350 0
getcell bitcell_6t_abut child 0 0 parent 13800 0
getcell bitcell_6t_abut child 0 0 parent 17250 0
getcell bitcell_6t_abut child 0 0 parent 20700 0
getcell bitcell_6t_abut child 0 0 parent 24150 0
getcell bitcell_6t_abut child 0 0 parent 0 2800
getcell bitcell_6t_abut child 0 0 parent 3450 2800
getcell bitcell_6t_abut child 0 0 parent 6900 2800
getcell bitcell_6t_abut child 0 0 parent 10350 2800
getcell bitcell_6t_abut child 0 0 parent 13800 2800
getcell bitcell_6t_abut child 0 0 parent 17250 2800
getcell bitcell_6t_abut child 0 0 parent 20700 2800
getcell bitcell_6t_abut child 0 0 parent 24150 2800
getcell bitcell_6t_abut child 0 0 parent 0 5600
getcell bitcell_6t_abut child 0 0 parent 3450 5600
getcell bitcell_6t_abut child 0 0 parent 6900 5600
getcell bitcell_6t_abut child 0 0 parent 10350 5600
getcell bitcell_6t_abut child 0 0 parent 13800 5600
getcell bitcell_6t_abut child 0 0 parent 17250 5600
getcell bitcell_6t_abut child 0 0 parent 20700 5600
getcell bitcell_6t_abut child 0 0 parent 24150 5600
getcell bitcell_6t_abut child 0 0 parent 0 8400
getcell bitcell_6t_abut child 0 0 parent 3450 8400
getcell bitcell_6t_abut child 0 0 parent 6900 8400
getcell bitcell_6t_abut child 0 0 parent 10350 8400
getcell bitcell_6t_abut child 0 0 parent 13800 8400
getcell bitcell_6t_abut child 0 0 parent 17250 8400
getcell bitcell_6t_abut child 0 0 parent 20700 8400
getcell bitcell_6t_abut child 0 0 parent 24150 8400
getcell bitcell_6t_abut child 0 0 parent 0 11200
getcell bitcell_6t_abut child 0 0 parent 3450 11200
getcell bitcell_6t_abut child 0 0 parent 6900 11200
getcell bitcell_6t_abut child 0 0 parent 10350 11200
getcell bitcell_6t_abut child 0 0 parent 13800 11200
getcell bitcell_6t_abut child 0 0 parent 17250 11200
getcell bitcell_6t_abut child 0 0 parent 20700 11200
getcell bitcell_6t_abut child 0 0 parent 24150 11200
getcell bitcell_6t_abut child 0 0 parent 0 14000
getcell bitcell_6t_abut child 0 0 parent 3450 14000
getcell bitcell_6t_abut child 0 0 parent 6900 14000
getcell bitcell_6t_abut child 0 0 parent 10350 14000
getcell bitcell_6t_abut child 0 0 parent 13800 14000
getcell bitcell_6t_abut child 0 0 parent 17250 14000
getcell bitcell_6t_abut child 0 0 parent 20700 14000
getcell bitcell_6t_abut child 0 0 parent 24150 14000
getcell bitcell_6t_abut child 0 0 parent 0 16800
getcell bitcell_6t_abut child 0 0 parent 3450 16800
getcell bitcell_6t_abut child 0 0 parent 6900 16800
getcell bitcell_6t_abut child 0 0 parent 10350 16800
getcell bitcell_6t_abut child 0 0 parent 13800 16800
getcell bitcell_6t_abut child 0 0 parent 17250 16800
getcell bitcell_6t_abut child 0 0 parent 20700 16800
getcell bitcell_6t_abut child 0 0 parent 24150 16800
getcell bitcell_6t_abut child 0 0 parent 0 19600
getcell bitcell_6t_abut child 0 0 parent 3450 19600
getcell bitcell_6t_abut child 0 0 parent 6900 19600
getcell bitcell_6t_abut child 0 0 parent 10350 19600
getcell bitcell_6t_abut child 0 0 parent 13800 19600
getcell bitcell_6t_abut child 0 0 parent 17250 19600
getcell bitcell_6t_abut child 0 0 parent 20700 19600
getcell bitcell_6t_abut child 0 0 parent 24150 19600
getcell bitcell_6t_abut child 0 0 parent 0 22400
getcell bitcell_6t_abut child 0 0 parent 3450 22400
getcell bitcell_6t_abut child 0 0 parent 6900 22400
getcell bitcell_6t_abut child 0 0 parent 10350 22400
getcell bitcell_6t_abut child 0 0 parent 13800 22400
getcell bitcell_6t_abut child 0 0 parent 17250 22400
getcell bitcell_6t_abut child 0 0 parent 20700 22400
getcell bitcell_6t_abut child 0 0 parent 24150 22400
getcell bitcell_6t_abut child 0 0 parent 0 25200
getcell bitcell_6t_abut child 0 0 parent 3450 25200
getcell bitcell_6t_abut child 0 0 parent 6900 25200
getcell bitcell_6t_abut child 0 0 parent 10350 25200
getcell bitcell_6t_abut child 0 0 parent 13800 25200
getcell bitcell_6t_abut child 0 0 parent 17250 25200
getcell bitcell_6t_abut child 0 0 parent 20700 25200
getcell bitcell_6t_abut child 0 0 parent 24150 25200
getcell bitcell_6t_abut child 0 0 parent 0 28000
getcell bitcell_6t_abut child 0 0 parent 3450 28000
getcell bitcell_6t_abut child 0 0 parent 6900 28000
getcell bitcell_6t_abut child 0 0 parent 10350 28000
getcell bitcell_6t_abut child 0 0 parent 13800 28000
getcell bitcell_6t_abut child 0 0 parent 17250 28000
getcell bitcell_6t_abut child 0 0 parent 20700 28000
getcell bitcell_6t_abut child 0 0 parent 24150 28000
getcell bitcell_6t_abut child 0 0 parent 0 30800
getcell bitcell_6t_abut child 0 0 parent 3450 30800
getcell bitcell_6t_abut child 0 0 parent 6900 30800
getcell bitcell_6t_abut child 0 0 parent 10350 30800
getcell bitcell_6t_abut child 0 0 parent 13800 30800
getcell bitcell_6t_abut child 0 0 parent 17250 30800
getcell bitcell_6t_abut child 0 0 parent 20700 30800
getcell bitcell_6t_abut child 0 0 parent 24150 30800
getcell bitcell_6t_abut child 0 0 parent 0 33600
getcell bitcell_6t_abut child 0 0 parent 3450 33600
getcell bitcell_6t_abut child 0 0 parent 6900 33600
getcell bitcell_6t_abut child 0 0 parent 10350 33600
getcell bitcell_6t_abut child 0 0 parent 13800 33600
getcell bitcell_6t_abut child 0 0 parent 17250 33600
getcell bitcell_6t_abut child 0 0 parent 20700 33600
getcell bitcell_6t_abut child 0 0 parent 24150 33600
getcell bitcell_6t_abut child 0 0 parent 0 36400
getcell bitcell_6t_abut child 0 0 parent 3450 36400
getcell bitcell_6t_abut child 0 0 parent 6900 36400
getcell bitcell_6t_abut child 0 0 parent 10350 36400
getcell bitcell_6t_abut child 0 0 parent 13800 36400
getcell bitcell_6t_abut child 0 0 parent 17250 36400
getcell bitcell_6t_abut child 0 0 parent 20700 36400
getcell bitcell_6t_abut child 0 0 parent 24150 36400
getcell bitcell_6t_abut child 0 0 parent 0 39200
getcell bitcell_6t_abut child 0 0 parent 3450 39200
getcell bitcell_6t_abut child 0 0 parent 6900 39200
getcell bitcell_6t_abut child 0 0 parent 10350 39200
getcell bitcell_6t_abut child 0 0 parent 13800 39200
getcell bitcell_6t_abut child 0 0 parent 17250 39200
getcell bitcell_6t_abut child 0 0 parent 20700 39200
getcell bitcell_6t_abut child 0 0 parent 24150 39200
getcell bitcell_6t_abut child 0 0 parent 0 42000
getcell bitcell_6t_abut child 0 0 parent 3450 42000
getcell bitcell_6t_abut child 0 0 parent 6900 42000
getcell bitcell_6t_abut child 0 0 parent 10350 42000
getcell bitcell_6t_abut child 0 0 parent 13800 42000
getcell bitcell_6t_abut child 0 0 parent 17250 42000
getcell bitcell_6t_abut child 0 0 parent 20700 42000
getcell bitcell_6t_abut child 0 0 parent 24150 42000
rect metal4 2940 90 2960 110
box values 2940 90 2960 110
label VDD center metal4
port make 0 n
rect metal4 3140 90 3160 110
box values 3140 90 3160 110
label VSS center metal4
port make 1 n
rect metal3 90 440 110 460
box values 90 440 110 460
label WL0 center metal3
port make 2 n
rect metal3 90 3240 110 3260
box values 90 3240 110 3260
label WL1 center metal3
port make 3 n
rect metal3 90 6040 110 6060
box values 90 6040 110 6060
label WL2 center metal3
port make 4 n
rect metal3 90 8840 110 8860
box values 90 8840 110 8860
label WL3 center metal3
port make 5 n
rect metal3 90 11640 110 11660
box values 90 11640 110 11660
label WL4 center metal3
port make 6 n
rect metal3 90 14440 110 14460
box values 90 14440 110 14460
label WL5 center metal3
port make 7 n
rect metal3 90 17240 110 17260
box values 90 17240 110 17260
label WL6 center metal3
port make 8 n
rect metal3 90 20040 110 20060
box values 90 20040 110 20060
label WL7 center metal3
port make 9 n
rect metal3 90 22840 110 22860
box values 90 22840 110 22860
label WL8 center metal3
port make 10 n
rect metal3 90 25640 110 25660
box values 90 25640 110 25660
label WL9 center metal3
port make 11 n
rect metal3 90 28440 110 28460
box values 90 28440 110 28460
label WL10 center metal3
port make 12 n
rect metal3 90 31240 110 31260
box values 90 31240 110 31260
label WL11 center metal3
port make 13 n
rect metal3 90 34040 110 34060
box values 90 34040 110 34060
label WL12 center metal3
port make 14 n
rect metal3 90 36840 110 36860
box values 90 36840 110 36860
label WL13 center metal3
port make 15 n
rect metal3 90 39640 110 39660
box values 90 39640 110 39660
label WL14 center metal3
port make 16 n
rect metal3 90 42440 110 42460
box values 90 42440 110 42460
label WL15 center metal3
port make 17 n
rect metal4 1840 90 1860 110
box values 1840 90 1860 110
label BL0 center metal4
port make 18 n
rect metal4 2520 90 2540 110
box values 2520 90 2540 110
label BLB0 center metal4
port make 19 n
rect metal4 5290 90 5310 110
box values 5290 90 5310 110
label BL1 center metal4
port make 20 n
rect metal4 5970 90 5990 110
box values 5970 90 5990 110
label BLB1 center metal4
port make 21 n
rect metal4 8740 90 8760 110
box values 8740 90 8760 110
label BL2 center metal4
port make 22 n
rect metal4 9420 90 9440 110
box values 9420 90 9440 110
label BLB2 center metal4
port make 23 n
rect metal4 12190 90 12210 110
box values 12190 90 12210 110
label BL3 center metal4
port make 24 n
rect metal4 12870 90 12890 110
box values 12870 90 12890 110
label BLB3 center metal4
port make 25 n
rect metal4 15640 90 15660 110
box values 15640 90 15660 110
label BL4 center metal4
port make 26 n
rect metal4 16320 90 16340 110
box values 16320 90 16340 110
label BLB4 center metal4
port make 27 n
rect metal4 19090 90 19110 110
box values 19090 90 19110 110
label BL5 center metal4
port make 28 n
rect metal4 19770 90 19790 110
box values 19770 90 19790 110
label BLB5 center metal4
port make 29 n
rect metal4 22540 90 22560 110
box values 22540 90 22560 110
label BL6 center metal4
port make 30 n
rect metal4 23220 90 23240 110
box values 23220 90 23240 110
label BLB6 center metal4
port make 31 n
rect metal4 25990 90 26010 110
box values 25990 90 26010 110
label BL7 center metal4
port make 32 n
rect metal4 26670 90 26690 110
box values 26670 90 26690 110
label BLB7 center metal4
port make 33 n
save array_16x8_abut

save array_16x8_abut
select top cell
expand
flatten array_16x8_abut_flat
load array_16x8_abut_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save array_16x8_abut_flat
load array_16x8_abut
gds write array_16x8_abut.gds
load array_16x8_abut_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
