snap internal
path search +.
load array_32x8_abut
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
getcell bitcell_6t_abut child 0 0 parent 0 44800
getcell bitcell_6t_abut child 0 0 parent 3450 44800
getcell bitcell_6t_abut child 0 0 parent 6900 44800
getcell bitcell_6t_abut child 0 0 parent 10350 44800
getcell bitcell_6t_abut child 0 0 parent 13800 44800
getcell bitcell_6t_abut child 0 0 parent 17250 44800
getcell bitcell_6t_abut child 0 0 parent 20700 44800
getcell bitcell_6t_abut child 0 0 parent 24150 44800
getcell bitcell_6t_abut child 0 0 parent 0 47600
getcell bitcell_6t_abut child 0 0 parent 3450 47600
getcell bitcell_6t_abut child 0 0 parent 6900 47600
getcell bitcell_6t_abut child 0 0 parent 10350 47600
getcell bitcell_6t_abut child 0 0 parent 13800 47600
getcell bitcell_6t_abut child 0 0 parent 17250 47600
getcell bitcell_6t_abut child 0 0 parent 20700 47600
getcell bitcell_6t_abut child 0 0 parent 24150 47600
getcell bitcell_6t_abut child 0 0 parent 0 50400
getcell bitcell_6t_abut child 0 0 parent 3450 50400
getcell bitcell_6t_abut child 0 0 parent 6900 50400
getcell bitcell_6t_abut child 0 0 parent 10350 50400
getcell bitcell_6t_abut child 0 0 parent 13800 50400
getcell bitcell_6t_abut child 0 0 parent 17250 50400
getcell bitcell_6t_abut child 0 0 parent 20700 50400
getcell bitcell_6t_abut child 0 0 parent 24150 50400
getcell bitcell_6t_abut child 0 0 parent 0 53200
getcell bitcell_6t_abut child 0 0 parent 3450 53200
getcell bitcell_6t_abut child 0 0 parent 6900 53200
getcell bitcell_6t_abut child 0 0 parent 10350 53200
getcell bitcell_6t_abut child 0 0 parent 13800 53200
getcell bitcell_6t_abut child 0 0 parent 17250 53200
getcell bitcell_6t_abut child 0 0 parent 20700 53200
getcell bitcell_6t_abut child 0 0 parent 24150 53200
getcell bitcell_6t_abut child 0 0 parent 0 56000
getcell bitcell_6t_abut child 0 0 parent 3450 56000
getcell bitcell_6t_abut child 0 0 parent 6900 56000
getcell bitcell_6t_abut child 0 0 parent 10350 56000
getcell bitcell_6t_abut child 0 0 parent 13800 56000
getcell bitcell_6t_abut child 0 0 parent 17250 56000
getcell bitcell_6t_abut child 0 0 parent 20700 56000
getcell bitcell_6t_abut child 0 0 parent 24150 56000
getcell bitcell_6t_abut child 0 0 parent 0 58800
getcell bitcell_6t_abut child 0 0 parent 3450 58800
getcell bitcell_6t_abut child 0 0 parent 6900 58800
getcell bitcell_6t_abut child 0 0 parent 10350 58800
getcell bitcell_6t_abut child 0 0 parent 13800 58800
getcell bitcell_6t_abut child 0 0 parent 17250 58800
getcell bitcell_6t_abut child 0 0 parent 20700 58800
getcell bitcell_6t_abut child 0 0 parent 24150 58800
getcell bitcell_6t_abut child 0 0 parent 0 61600
getcell bitcell_6t_abut child 0 0 parent 3450 61600
getcell bitcell_6t_abut child 0 0 parent 6900 61600
getcell bitcell_6t_abut child 0 0 parent 10350 61600
getcell bitcell_6t_abut child 0 0 parent 13800 61600
getcell bitcell_6t_abut child 0 0 parent 17250 61600
getcell bitcell_6t_abut child 0 0 parent 20700 61600
getcell bitcell_6t_abut child 0 0 parent 24150 61600
getcell bitcell_6t_abut child 0 0 parent 0 64400
getcell bitcell_6t_abut child 0 0 parent 3450 64400
getcell bitcell_6t_abut child 0 0 parent 6900 64400
getcell bitcell_6t_abut child 0 0 parent 10350 64400
getcell bitcell_6t_abut child 0 0 parent 13800 64400
getcell bitcell_6t_abut child 0 0 parent 17250 64400
getcell bitcell_6t_abut child 0 0 parent 20700 64400
getcell bitcell_6t_abut child 0 0 parent 24150 64400
getcell bitcell_6t_abut child 0 0 parent 0 67200
getcell bitcell_6t_abut child 0 0 parent 3450 67200
getcell bitcell_6t_abut child 0 0 parent 6900 67200
getcell bitcell_6t_abut child 0 0 parent 10350 67200
getcell bitcell_6t_abut child 0 0 parent 13800 67200
getcell bitcell_6t_abut child 0 0 parent 17250 67200
getcell bitcell_6t_abut child 0 0 parent 20700 67200
getcell bitcell_6t_abut child 0 0 parent 24150 67200
getcell bitcell_6t_abut child 0 0 parent 0 70000
getcell bitcell_6t_abut child 0 0 parent 3450 70000
getcell bitcell_6t_abut child 0 0 parent 6900 70000
getcell bitcell_6t_abut child 0 0 parent 10350 70000
getcell bitcell_6t_abut child 0 0 parent 13800 70000
getcell bitcell_6t_abut child 0 0 parent 17250 70000
getcell bitcell_6t_abut child 0 0 parent 20700 70000
getcell bitcell_6t_abut child 0 0 parent 24150 70000
getcell bitcell_6t_abut child 0 0 parent 0 72800
getcell bitcell_6t_abut child 0 0 parent 3450 72800
getcell bitcell_6t_abut child 0 0 parent 6900 72800
getcell bitcell_6t_abut child 0 0 parent 10350 72800
getcell bitcell_6t_abut child 0 0 parent 13800 72800
getcell bitcell_6t_abut child 0 0 parent 17250 72800
getcell bitcell_6t_abut child 0 0 parent 20700 72800
getcell bitcell_6t_abut child 0 0 parent 24150 72800
getcell bitcell_6t_abut child 0 0 parent 0 75600
getcell bitcell_6t_abut child 0 0 parent 3450 75600
getcell bitcell_6t_abut child 0 0 parent 6900 75600
getcell bitcell_6t_abut child 0 0 parent 10350 75600
getcell bitcell_6t_abut child 0 0 parent 13800 75600
getcell bitcell_6t_abut child 0 0 parent 17250 75600
getcell bitcell_6t_abut child 0 0 parent 20700 75600
getcell bitcell_6t_abut child 0 0 parent 24150 75600
getcell bitcell_6t_abut child 0 0 parent 0 78400
getcell bitcell_6t_abut child 0 0 parent 3450 78400
getcell bitcell_6t_abut child 0 0 parent 6900 78400
getcell bitcell_6t_abut child 0 0 parent 10350 78400
getcell bitcell_6t_abut child 0 0 parent 13800 78400
getcell bitcell_6t_abut child 0 0 parent 17250 78400
getcell bitcell_6t_abut child 0 0 parent 20700 78400
getcell bitcell_6t_abut child 0 0 parent 24150 78400
getcell bitcell_6t_abut child 0 0 parent 0 81200
getcell bitcell_6t_abut child 0 0 parent 3450 81200
getcell bitcell_6t_abut child 0 0 parent 6900 81200
getcell bitcell_6t_abut child 0 0 parent 10350 81200
getcell bitcell_6t_abut child 0 0 parent 13800 81200
getcell bitcell_6t_abut child 0 0 parent 17250 81200
getcell bitcell_6t_abut child 0 0 parent 20700 81200
getcell bitcell_6t_abut child 0 0 parent 24150 81200
getcell bitcell_6t_abut child 0 0 parent 0 84000
getcell bitcell_6t_abut child 0 0 parent 3450 84000
getcell bitcell_6t_abut child 0 0 parent 6900 84000
getcell bitcell_6t_abut child 0 0 parent 10350 84000
getcell bitcell_6t_abut child 0 0 parent 13800 84000
getcell bitcell_6t_abut child 0 0 parent 17250 84000
getcell bitcell_6t_abut child 0 0 parent 20700 84000
getcell bitcell_6t_abut child 0 0 parent 24150 84000
getcell bitcell_6t_abut child 0 0 parent 0 86800
getcell bitcell_6t_abut child 0 0 parent 3450 86800
getcell bitcell_6t_abut child 0 0 parent 6900 86800
getcell bitcell_6t_abut child 0 0 parent 10350 86800
getcell bitcell_6t_abut child 0 0 parent 13800 86800
getcell bitcell_6t_abut child 0 0 parent 17250 86800
getcell bitcell_6t_abut child 0 0 parent 20700 86800
getcell bitcell_6t_abut child 0 0 parent 24150 86800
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
rect metal3 90 45240 110 45260
box values 90 45240 110 45260
label WL16 center metal3
port make 18 n
rect metal3 90 48040 110 48060
box values 90 48040 110 48060
label WL17 center metal3
port make 19 n
rect metal3 90 50840 110 50860
box values 90 50840 110 50860
label WL18 center metal3
port make 20 n
rect metal3 90 53640 110 53660
box values 90 53640 110 53660
label WL19 center metal3
port make 21 n
rect metal3 90 56440 110 56460
box values 90 56440 110 56460
label WL20 center metal3
port make 22 n
rect metal3 90 59240 110 59260
box values 90 59240 110 59260
label WL21 center metal3
port make 23 n
rect metal3 90 62040 110 62060
box values 90 62040 110 62060
label WL22 center metal3
port make 24 n
rect metal3 90 64840 110 64860
box values 90 64840 110 64860
label WL23 center metal3
port make 25 n
rect metal3 90 67640 110 67660
box values 90 67640 110 67660
label WL24 center metal3
port make 26 n
rect metal3 90 70440 110 70460
box values 90 70440 110 70460
label WL25 center metal3
port make 27 n
rect metal3 90 73240 110 73260
box values 90 73240 110 73260
label WL26 center metal3
port make 28 n
rect metal3 90 76040 110 76060
box values 90 76040 110 76060
label WL27 center metal3
port make 29 n
rect metal3 90 78840 110 78860
box values 90 78840 110 78860
label WL28 center metal3
port make 30 n
rect metal3 90 81640 110 81660
box values 90 81640 110 81660
label WL29 center metal3
port make 31 n
rect metal3 90 84440 110 84460
box values 90 84440 110 84460
label WL30 center metal3
port make 32 n
rect metal3 90 87240 110 87260
box values 90 87240 110 87260
label WL31 center metal3
port make 33 n
rect metal4 1840 90 1860 110
box values 1840 90 1860 110
label BL0 center metal4
port make 34 n
rect metal4 2520 90 2540 110
box values 2520 90 2540 110
label BLB0 center metal4
port make 35 n
rect metal4 5290 90 5310 110
box values 5290 90 5310 110
label BL1 center metal4
port make 36 n
rect metal4 5970 90 5990 110
box values 5970 90 5990 110
label BLB1 center metal4
port make 37 n
rect metal4 8740 90 8760 110
box values 8740 90 8760 110
label BL2 center metal4
port make 38 n
rect metal4 9420 90 9440 110
box values 9420 90 9440 110
label BLB2 center metal4
port make 39 n
rect metal4 12190 90 12210 110
box values 12190 90 12210 110
label BL3 center metal4
port make 40 n
rect metal4 12870 90 12890 110
box values 12870 90 12890 110
label BLB3 center metal4
port make 41 n
rect metal4 15640 90 15660 110
box values 15640 90 15660 110
label BL4 center metal4
port make 42 n
rect metal4 16320 90 16340 110
box values 16320 90 16340 110
label BLB4 center metal4
port make 43 n
rect metal4 19090 90 19110 110
box values 19090 90 19110 110
label BL5 center metal4
port make 44 n
rect metal4 19770 90 19790 110
box values 19770 90 19790 110
label BLB5 center metal4
port make 45 n
rect metal4 22540 90 22560 110
box values 22540 90 22560 110
label BL6 center metal4
port make 46 n
rect metal4 23220 90 23240 110
box values 23220 90 23240 110
label BLB6 center metal4
port make 47 n
rect metal4 25990 90 26010 110
box values 25990 90 26010 110
label BL7 center metal4
port make 48 n
rect metal4 26670 90 26690 110
box values 26670 90 26690 110
label BLB7 center metal4
port make 49 n
save array_32x8_abut

save array_32x8_abut
select top cell
expand
flatten array_32x8_abut_flat
load array_32x8_abut_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save array_32x8_abut_flat
load array_32x8_abut
gds write array_32x8_abut.gds
load array_32x8_abut_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
