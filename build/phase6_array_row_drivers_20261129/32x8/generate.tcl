snap internal
path search +.
load array_32x8_wl_drivers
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

proc via45 {x y} {
    rect metal4 [expr {$x-140}] [expr {$y-140}] [expr {$x+140}] [expr {$y+140}]
    rect metal5 [expr {$x-180}] [expr {$y-200}] [expr {$x+180}] [expr {$y+200}]
    box values [expr {$x-118}] [expr {$y-118}] [expr {$x+118}] [expr {$y+118}]
    contact via4
}
getcell bitcell_6t_abut child 0 0 parent 0 5000
getcell bitcell_6t_abut child 0 0 parent 3450 5000
getcell bitcell_6t_abut child 0 0 parent 6900 5000
getcell bitcell_6t_abut child 0 0 parent 10350 5000
getcell bitcell_6t_abut child 0 0 parent 13800 5000
getcell bitcell_6t_abut child 0 0 parent 17250 5000
getcell bitcell_6t_abut child 0 0 parent 20700 5000
getcell bitcell_6t_abut child 0 0 parent 24150 5000
getcell wl_driver child 0 0 parent -16400 4600
getcell bitcell_6t_abut child 0 0 parent 0 7800
getcell bitcell_6t_abut child 0 0 parent 3450 7800
getcell bitcell_6t_abut child 0 0 parent 6900 7800
getcell bitcell_6t_abut child 0 0 parent 10350 7800
getcell bitcell_6t_abut child 0 0 parent 13800 7800
getcell bitcell_6t_abut child 0 0 parent 17250 7800
getcell bitcell_6t_abut child 0 0 parent 20700 7800
getcell bitcell_6t_abut child 0 0 parent 24150 7800
getcell wl_driver child 0 0 parent -16400 9600
getcell bitcell_6t_abut child 0 0 parent 0 10600
getcell bitcell_6t_abut child 0 0 parent 3450 10600
getcell bitcell_6t_abut child 0 0 parent 6900 10600
getcell bitcell_6t_abut child 0 0 parent 10350 10600
getcell bitcell_6t_abut child 0 0 parent 13800 10600
getcell bitcell_6t_abut child 0 0 parent 17250 10600
getcell bitcell_6t_abut child 0 0 parent 20700 10600
getcell bitcell_6t_abut child 0 0 parent 24150 10600
getcell wl_driver child 0 0 parent -16400 14600
getcell bitcell_6t_abut child 0 0 parent 0 13400
getcell bitcell_6t_abut child 0 0 parent 3450 13400
getcell bitcell_6t_abut child 0 0 parent 6900 13400
getcell bitcell_6t_abut child 0 0 parent 10350 13400
getcell bitcell_6t_abut child 0 0 parent 13800 13400
getcell bitcell_6t_abut child 0 0 parent 17250 13400
getcell bitcell_6t_abut child 0 0 parent 20700 13400
getcell bitcell_6t_abut child 0 0 parent 24150 13400
getcell wl_driver child 0 0 parent -16400 19600
getcell bitcell_6t_abut child 0 0 parent 0 16200
getcell bitcell_6t_abut child 0 0 parent 3450 16200
getcell bitcell_6t_abut child 0 0 parent 6900 16200
getcell bitcell_6t_abut child 0 0 parent 10350 16200
getcell bitcell_6t_abut child 0 0 parent 13800 16200
getcell bitcell_6t_abut child 0 0 parent 17250 16200
getcell bitcell_6t_abut child 0 0 parent 20700 16200
getcell bitcell_6t_abut child 0 0 parent 24150 16200
getcell wl_driver child 0 0 parent -16400 24600
getcell bitcell_6t_abut child 0 0 parent 0 19000
getcell bitcell_6t_abut child 0 0 parent 3450 19000
getcell bitcell_6t_abut child 0 0 parent 6900 19000
getcell bitcell_6t_abut child 0 0 parent 10350 19000
getcell bitcell_6t_abut child 0 0 parent 13800 19000
getcell bitcell_6t_abut child 0 0 parent 17250 19000
getcell bitcell_6t_abut child 0 0 parent 20700 19000
getcell bitcell_6t_abut child 0 0 parent 24150 19000
getcell wl_driver child 0 0 parent -16400 29600
getcell bitcell_6t_abut child 0 0 parent 0 21800
getcell bitcell_6t_abut child 0 0 parent 3450 21800
getcell bitcell_6t_abut child 0 0 parent 6900 21800
getcell bitcell_6t_abut child 0 0 parent 10350 21800
getcell bitcell_6t_abut child 0 0 parent 13800 21800
getcell bitcell_6t_abut child 0 0 parent 17250 21800
getcell bitcell_6t_abut child 0 0 parent 20700 21800
getcell bitcell_6t_abut child 0 0 parent 24150 21800
getcell wl_driver child 0 0 parent -16400 34600
getcell bitcell_6t_abut child 0 0 parent 0 24600
getcell bitcell_6t_abut child 0 0 parent 3450 24600
getcell bitcell_6t_abut child 0 0 parent 6900 24600
getcell bitcell_6t_abut child 0 0 parent 10350 24600
getcell bitcell_6t_abut child 0 0 parent 13800 24600
getcell bitcell_6t_abut child 0 0 parent 17250 24600
getcell bitcell_6t_abut child 0 0 parent 20700 24600
getcell bitcell_6t_abut child 0 0 parent 24150 24600
getcell wl_driver child 0 0 parent -16400 39600
getcell bitcell_6t_abut child 0 0 parent 0 27400
getcell bitcell_6t_abut child 0 0 parent 3450 27400
getcell bitcell_6t_abut child 0 0 parent 6900 27400
getcell bitcell_6t_abut child 0 0 parent 10350 27400
getcell bitcell_6t_abut child 0 0 parent 13800 27400
getcell bitcell_6t_abut child 0 0 parent 17250 27400
getcell bitcell_6t_abut child 0 0 parent 20700 27400
getcell bitcell_6t_abut child 0 0 parent 24150 27400
getcell wl_driver child 0 0 parent -16400 44600
getcell bitcell_6t_abut child 0 0 parent 0 30200
getcell bitcell_6t_abut child 0 0 parent 3450 30200
getcell bitcell_6t_abut child 0 0 parent 6900 30200
getcell bitcell_6t_abut child 0 0 parent 10350 30200
getcell bitcell_6t_abut child 0 0 parent 13800 30200
getcell bitcell_6t_abut child 0 0 parent 17250 30200
getcell bitcell_6t_abut child 0 0 parent 20700 30200
getcell bitcell_6t_abut child 0 0 parent 24150 30200
getcell wl_driver child 0 0 parent -16400 49600
getcell bitcell_6t_abut child 0 0 parent 0 33000
getcell bitcell_6t_abut child 0 0 parent 3450 33000
getcell bitcell_6t_abut child 0 0 parent 6900 33000
getcell bitcell_6t_abut child 0 0 parent 10350 33000
getcell bitcell_6t_abut child 0 0 parent 13800 33000
getcell bitcell_6t_abut child 0 0 parent 17250 33000
getcell bitcell_6t_abut child 0 0 parent 20700 33000
getcell bitcell_6t_abut child 0 0 parent 24150 33000
getcell wl_driver child 0 0 parent -16400 54600
getcell bitcell_6t_abut child 0 0 parent 0 35800
getcell bitcell_6t_abut child 0 0 parent 3450 35800
getcell bitcell_6t_abut child 0 0 parent 6900 35800
getcell bitcell_6t_abut child 0 0 parent 10350 35800
getcell bitcell_6t_abut child 0 0 parent 13800 35800
getcell bitcell_6t_abut child 0 0 parent 17250 35800
getcell bitcell_6t_abut child 0 0 parent 20700 35800
getcell bitcell_6t_abut child 0 0 parent 24150 35800
getcell wl_driver child 0 0 parent -16400 59600
getcell bitcell_6t_abut child 0 0 parent 0 38600
getcell bitcell_6t_abut child 0 0 parent 3450 38600
getcell bitcell_6t_abut child 0 0 parent 6900 38600
getcell bitcell_6t_abut child 0 0 parent 10350 38600
getcell bitcell_6t_abut child 0 0 parent 13800 38600
getcell bitcell_6t_abut child 0 0 parent 17250 38600
getcell bitcell_6t_abut child 0 0 parent 20700 38600
getcell bitcell_6t_abut child 0 0 parent 24150 38600
getcell wl_driver child 0 0 parent -16400 64600
getcell bitcell_6t_abut child 0 0 parent 0 41400
getcell bitcell_6t_abut child 0 0 parent 3450 41400
getcell bitcell_6t_abut child 0 0 parent 6900 41400
getcell bitcell_6t_abut child 0 0 parent 10350 41400
getcell bitcell_6t_abut child 0 0 parent 13800 41400
getcell bitcell_6t_abut child 0 0 parent 17250 41400
getcell bitcell_6t_abut child 0 0 parent 20700 41400
getcell bitcell_6t_abut child 0 0 parent 24150 41400
getcell wl_driver child 0 0 parent -16400 69600
getcell bitcell_6t_abut child 0 0 parent 0 44200
getcell bitcell_6t_abut child 0 0 parent 3450 44200
getcell bitcell_6t_abut child 0 0 parent 6900 44200
getcell bitcell_6t_abut child 0 0 parent 10350 44200
getcell bitcell_6t_abut child 0 0 parent 13800 44200
getcell bitcell_6t_abut child 0 0 parent 17250 44200
getcell bitcell_6t_abut child 0 0 parent 20700 44200
getcell bitcell_6t_abut child 0 0 parent 24150 44200
getcell wl_driver child 0 0 parent -16400 74600
getcell bitcell_6t_abut child 0 0 parent 0 47000
getcell bitcell_6t_abut child 0 0 parent 3450 47000
getcell bitcell_6t_abut child 0 0 parent 6900 47000
getcell bitcell_6t_abut child 0 0 parent 10350 47000
getcell bitcell_6t_abut child 0 0 parent 13800 47000
getcell bitcell_6t_abut child 0 0 parent 17250 47000
getcell bitcell_6t_abut child 0 0 parent 20700 47000
getcell bitcell_6t_abut child 0 0 parent 24150 47000
getcell wl_driver child 0 0 parent -16400 79600
getcell bitcell_6t_abut child 0 0 parent 0 49800
getcell bitcell_6t_abut child 0 0 parent 3450 49800
getcell bitcell_6t_abut child 0 0 parent 6900 49800
getcell bitcell_6t_abut child 0 0 parent 10350 49800
getcell bitcell_6t_abut child 0 0 parent 13800 49800
getcell bitcell_6t_abut child 0 0 parent 17250 49800
getcell bitcell_6t_abut child 0 0 parent 20700 49800
getcell bitcell_6t_abut child 0 0 parent 24150 49800
getcell wl_driver child 0 0 parent -16400 84600
getcell bitcell_6t_abut child 0 0 parent 0 52600
getcell bitcell_6t_abut child 0 0 parent 3450 52600
getcell bitcell_6t_abut child 0 0 parent 6900 52600
getcell bitcell_6t_abut child 0 0 parent 10350 52600
getcell bitcell_6t_abut child 0 0 parent 13800 52600
getcell bitcell_6t_abut child 0 0 parent 17250 52600
getcell bitcell_6t_abut child 0 0 parent 20700 52600
getcell bitcell_6t_abut child 0 0 parent 24150 52600
getcell wl_driver child 0 0 parent -16400 89600
getcell bitcell_6t_abut child 0 0 parent 0 55400
getcell bitcell_6t_abut child 0 0 parent 3450 55400
getcell bitcell_6t_abut child 0 0 parent 6900 55400
getcell bitcell_6t_abut child 0 0 parent 10350 55400
getcell bitcell_6t_abut child 0 0 parent 13800 55400
getcell bitcell_6t_abut child 0 0 parent 17250 55400
getcell bitcell_6t_abut child 0 0 parent 20700 55400
getcell bitcell_6t_abut child 0 0 parent 24150 55400
getcell wl_driver child 0 0 parent -16400 94600
getcell bitcell_6t_abut child 0 0 parent 0 58200
getcell bitcell_6t_abut child 0 0 parent 3450 58200
getcell bitcell_6t_abut child 0 0 parent 6900 58200
getcell bitcell_6t_abut child 0 0 parent 10350 58200
getcell bitcell_6t_abut child 0 0 parent 13800 58200
getcell bitcell_6t_abut child 0 0 parent 17250 58200
getcell bitcell_6t_abut child 0 0 parent 20700 58200
getcell bitcell_6t_abut child 0 0 parent 24150 58200
getcell wl_driver child 0 0 parent -16400 99600
getcell bitcell_6t_abut child 0 0 parent 0 61000
getcell bitcell_6t_abut child 0 0 parent 3450 61000
getcell bitcell_6t_abut child 0 0 parent 6900 61000
getcell bitcell_6t_abut child 0 0 parent 10350 61000
getcell bitcell_6t_abut child 0 0 parent 13800 61000
getcell bitcell_6t_abut child 0 0 parent 17250 61000
getcell bitcell_6t_abut child 0 0 parent 20700 61000
getcell bitcell_6t_abut child 0 0 parent 24150 61000
getcell wl_driver child 0 0 parent -16400 104600
getcell bitcell_6t_abut child 0 0 parent 0 63800
getcell bitcell_6t_abut child 0 0 parent 3450 63800
getcell bitcell_6t_abut child 0 0 parent 6900 63800
getcell bitcell_6t_abut child 0 0 parent 10350 63800
getcell bitcell_6t_abut child 0 0 parent 13800 63800
getcell bitcell_6t_abut child 0 0 parent 17250 63800
getcell bitcell_6t_abut child 0 0 parent 20700 63800
getcell bitcell_6t_abut child 0 0 parent 24150 63800
getcell wl_driver child 0 0 parent -16400 109600
getcell bitcell_6t_abut child 0 0 parent 0 66600
getcell bitcell_6t_abut child 0 0 parent 3450 66600
getcell bitcell_6t_abut child 0 0 parent 6900 66600
getcell bitcell_6t_abut child 0 0 parent 10350 66600
getcell bitcell_6t_abut child 0 0 parent 13800 66600
getcell bitcell_6t_abut child 0 0 parent 17250 66600
getcell bitcell_6t_abut child 0 0 parent 20700 66600
getcell bitcell_6t_abut child 0 0 parent 24150 66600
getcell wl_driver child 0 0 parent -16400 114600
getcell bitcell_6t_abut child 0 0 parent 0 69400
getcell bitcell_6t_abut child 0 0 parent 3450 69400
getcell bitcell_6t_abut child 0 0 parent 6900 69400
getcell bitcell_6t_abut child 0 0 parent 10350 69400
getcell bitcell_6t_abut child 0 0 parent 13800 69400
getcell bitcell_6t_abut child 0 0 parent 17250 69400
getcell bitcell_6t_abut child 0 0 parent 20700 69400
getcell bitcell_6t_abut child 0 0 parent 24150 69400
getcell wl_driver child 0 0 parent -16400 119600
getcell bitcell_6t_abut child 0 0 parent 0 72200
getcell bitcell_6t_abut child 0 0 parent 3450 72200
getcell bitcell_6t_abut child 0 0 parent 6900 72200
getcell bitcell_6t_abut child 0 0 parent 10350 72200
getcell bitcell_6t_abut child 0 0 parent 13800 72200
getcell bitcell_6t_abut child 0 0 parent 17250 72200
getcell bitcell_6t_abut child 0 0 parent 20700 72200
getcell bitcell_6t_abut child 0 0 parent 24150 72200
getcell wl_driver child 0 0 parent -16400 124600
getcell bitcell_6t_abut child 0 0 parent 0 75000
getcell bitcell_6t_abut child 0 0 parent 3450 75000
getcell bitcell_6t_abut child 0 0 parent 6900 75000
getcell bitcell_6t_abut child 0 0 parent 10350 75000
getcell bitcell_6t_abut child 0 0 parent 13800 75000
getcell bitcell_6t_abut child 0 0 parent 17250 75000
getcell bitcell_6t_abut child 0 0 parent 20700 75000
getcell bitcell_6t_abut child 0 0 parent 24150 75000
getcell wl_driver child 0 0 parent -16400 129600
getcell bitcell_6t_abut child 0 0 parent 0 77800
getcell bitcell_6t_abut child 0 0 parent 3450 77800
getcell bitcell_6t_abut child 0 0 parent 6900 77800
getcell bitcell_6t_abut child 0 0 parent 10350 77800
getcell bitcell_6t_abut child 0 0 parent 13800 77800
getcell bitcell_6t_abut child 0 0 parent 17250 77800
getcell bitcell_6t_abut child 0 0 parent 20700 77800
getcell bitcell_6t_abut child 0 0 parent 24150 77800
getcell wl_driver child 0 0 parent -16400 134600
getcell bitcell_6t_abut child 0 0 parent 0 80600
getcell bitcell_6t_abut child 0 0 parent 3450 80600
getcell bitcell_6t_abut child 0 0 parent 6900 80600
getcell bitcell_6t_abut child 0 0 parent 10350 80600
getcell bitcell_6t_abut child 0 0 parent 13800 80600
getcell bitcell_6t_abut child 0 0 parent 17250 80600
getcell bitcell_6t_abut child 0 0 parent 20700 80600
getcell bitcell_6t_abut child 0 0 parent 24150 80600
getcell wl_driver child 0 0 parent -16400 139600
getcell bitcell_6t_abut child 0 0 parent 0 83400
getcell bitcell_6t_abut child 0 0 parent 3450 83400
getcell bitcell_6t_abut child 0 0 parent 6900 83400
getcell bitcell_6t_abut child 0 0 parent 10350 83400
getcell bitcell_6t_abut child 0 0 parent 13800 83400
getcell bitcell_6t_abut child 0 0 parent 17250 83400
getcell bitcell_6t_abut child 0 0 parent 20700 83400
getcell bitcell_6t_abut child 0 0 parent 24150 83400
getcell wl_driver child 0 0 parent -16400 144600
getcell bitcell_6t_abut child 0 0 parent 0 86200
getcell bitcell_6t_abut child 0 0 parent 3450 86200
getcell bitcell_6t_abut child 0 0 parent 6900 86200
getcell bitcell_6t_abut child 0 0 parent 10350 86200
getcell bitcell_6t_abut child 0 0 parent 13800 86200
getcell bitcell_6t_abut child 0 0 parent 17250 86200
getcell bitcell_6t_abut child 0 0 parent 20700 86200
getcell bitcell_6t_abut child 0 0 parent 24150 86200
getcell wl_driver child 0 0 parent -16400 149600
getcell bitcell_6t_abut child 0 0 parent 0 89000
getcell bitcell_6t_abut child 0 0 parent 3450 89000
getcell bitcell_6t_abut child 0 0 parent 6900 89000
getcell bitcell_6t_abut child 0 0 parent 10350 89000
getcell bitcell_6t_abut child 0 0 parent 13800 89000
getcell bitcell_6t_abut child 0 0 parent 17250 89000
getcell bitcell_6t_abut child 0 0 parent 20700 89000
getcell bitcell_6t_abut child 0 0 parent 24150 89000
getcell wl_driver child 0 0 parent -16400 154600
getcell bitcell_6t_abut child 0 0 parent 0 91800
getcell bitcell_6t_abut child 0 0 parent 3450 91800
getcell bitcell_6t_abut child 0 0 parent 6900 91800
getcell bitcell_6t_abut child 0 0 parent 10350 91800
getcell bitcell_6t_abut child 0 0 parent 13800 91800
getcell bitcell_6t_abut child 0 0 parent 17250 91800
getcell bitcell_6t_abut child 0 0 parent 20700 91800
getcell bitcell_6t_abut child 0 0 parent 24150 91800
getcell wl_driver child 0 0 parent -16400 159600
promote34 -16630 2400
rect metal4 -16678 2400 -16582 5800
via45 -16630 5800
rect metal5 -16810 5600 -12620 6000
via45 -12800 5800
rect metal4 -12848 5450 -12752 5800
promote34 -12800 5450
rect metal3 -12848 5402 100 5498
promote34 -15400 4100
promote34 -16630 7400
rect metal4 -16678 7400 -16582 10800
via45 -16630 10800
rect metal5 -16810 10600 -12220 11000
via45 -12400 10800
rect metal4 -12448 8250 -12352 10800
promote34 -12400 8250
rect metal3 -12448 8202 100 8298
promote34 -15400 9100
promote34 -16630 12400
rect metal4 -16678 12400 -16582 15800
via45 -16630 15800
rect metal5 -16810 15600 -11820 16000
via45 -12000 15800
rect metal4 -12048 11050 -11952 15800
promote34 -12000 11050
rect metal3 -12048 11002 100 11098
promote34 -15400 14100
promote34 -16630 17400
rect metal4 -16678 17400 -16582 20800
via45 -16630 20800
rect metal5 -16810 20600 -11420 21000
via45 -11600 20800
rect metal4 -11648 13850 -11552 20800
promote34 -11600 13850
rect metal3 -11648 13802 100 13898
promote34 -15400 19100
promote34 -16630 22400
rect metal4 -16678 22400 -16582 25800
via45 -16630 25800
rect metal5 -16810 25600 -11020 26000
via45 -11200 25800
rect metal4 -11248 16650 -11152 25800
promote34 -11200 16650
rect metal3 -11248 16602 100 16698
promote34 -15400 24100
promote34 -16630 27400
rect metal4 -16678 27400 -16582 30800
via45 -16630 30800
rect metal5 -16810 30600 -10620 31000
via45 -10800 30800
rect metal4 -10848 19450 -10752 30800
promote34 -10800 19450
rect metal3 -10848 19402 100 19498
promote34 -15400 29100
promote34 -16630 32400
rect metal4 -16678 32400 -16582 35800
via45 -16630 35800
rect metal5 -16810 35600 -10220 36000
via45 -10400 35800
rect metal4 -10448 22250 -10352 35800
promote34 -10400 22250
rect metal3 -10448 22202 100 22298
promote34 -15400 34100
promote34 -16630 37400
rect metal4 -16678 37400 -16582 40800
via45 -16630 40800
rect metal5 -16810 40600 -9820 41000
via45 -10000 40800
rect metal4 -10048 25050 -9952 40800
promote34 -10000 25050
rect metal3 -10048 25002 100 25098
promote34 -15400 39100
promote34 -16630 42400
rect metal4 -16678 42400 -16582 45800
via45 -16630 45800
rect metal5 -16810 45600 -9420 46000
via45 -9600 45800
rect metal4 -9648 27850 -9552 45800
promote34 -9600 27850
rect metal3 -9648 27802 100 27898
promote34 -15400 44100
promote34 -16630 47400
rect metal4 -16678 47400 -16582 50800
via45 -16630 50800
rect metal5 -16810 50600 -9020 51000
via45 -9200 50800
rect metal4 -9248 30650 -9152 50800
promote34 -9200 30650
rect metal3 -9248 30602 100 30698
promote34 -15400 49100
promote34 -16630 52400
rect metal4 -16678 52400 -16582 55800
via45 -16630 55800
rect metal5 -16810 55600 -8620 56000
via45 -8800 55800
rect metal4 -8848 33450 -8752 55800
promote34 -8800 33450
rect metal3 -8848 33402 100 33498
promote34 -15400 54100
promote34 -16630 57400
rect metal4 -16678 57400 -16582 60800
via45 -16630 60800
rect metal5 -16810 60600 -8220 61000
via45 -8400 60800
rect metal4 -8448 36250 -8352 60800
promote34 -8400 36250
rect metal3 -8448 36202 100 36298
promote34 -15400 59100
promote34 -16630 62400
rect metal4 -16678 62400 -16582 65800
via45 -16630 65800
rect metal5 -16810 65600 -7820 66000
via45 -8000 65800
rect metal4 -8048 39050 -7952 65800
promote34 -8000 39050
rect metal3 -8048 39002 100 39098
promote34 -15400 64100
promote34 -16630 67400
rect metal4 -16678 67400 -16582 70800
via45 -16630 70800
rect metal5 -16810 70600 -7420 71000
via45 -7600 70800
rect metal4 -7648 41850 -7552 70800
promote34 -7600 41850
rect metal3 -7648 41802 100 41898
promote34 -15400 69100
promote34 -16630 72400
rect metal4 -16678 72400 -16582 75800
via45 -16630 75800
rect metal5 -16810 75600 -7020 76000
via45 -7200 75800
rect metal4 -7248 44650 -7152 75800
promote34 -7200 44650
rect metal3 -7248 44602 100 44698
promote34 -15400 74100
promote34 -16630 77400
rect metal4 -16678 77400 -16582 80800
via45 -16630 80800
rect metal5 -16810 80600 -6620 81000
via45 -6800 80800
rect metal4 -6848 47450 -6752 80800
promote34 -6800 47450
rect metal3 -6848 47402 100 47498
promote34 -15400 79100
promote34 -16630 82400
rect metal4 -16678 82400 -16582 85800
via45 -16630 85800
rect metal5 -16810 85600 -6220 86000
via45 -6400 85800
rect metal4 -6448 50250 -6352 85800
promote34 -6400 50250
rect metal3 -6448 50202 100 50298
promote34 -15400 84100
promote34 -16630 87400
rect metal4 -16678 87400 -16582 90800
via45 -16630 90800
rect metal5 -16810 90600 -5820 91000
via45 -6000 90800
rect metal4 -6048 53050 -5952 90800
promote34 -6000 53050
rect metal3 -6048 53002 100 53098
promote34 -15400 89100
promote34 -16630 92400
rect metal4 -16678 92400 -16582 95800
via45 -16630 95800
rect metal5 -16810 95600 -5420 96000
via45 -5600 95800
rect metal4 -5648 55850 -5552 95800
promote34 -5600 55850
rect metal3 -5648 55802 100 55898
promote34 -15400 94100
promote34 -16630 97400
rect metal4 -16678 97400 -16582 100800
via45 -16630 100800
rect metal5 -16810 100600 -5020 101000
via45 -5200 100800
rect metal4 -5248 58650 -5152 100800
promote34 -5200 58650
rect metal3 -5248 58602 100 58698
promote34 -15400 99100
promote34 -16630 102400
rect metal4 -16678 102400 -16582 105800
via45 -16630 105800
rect metal5 -16810 105600 -4620 106000
via45 -4800 105800
rect metal4 -4848 61450 -4752 105800
promote34 -4800 61450
rect metal3 -4848 61402 100 61498
promote34 -15400 104100
promote34 -16630 107400
rect metal4 -16678 107400 -16582 110800
via45 -16630 110800
rect metal5 -16810 110600 -4220 111000
via45 -4400 110800
rect metal4 -4448 64250 -4352 110800
promote34 -4400 64250
rect metal3 -4448 64202 100 64298
promote34 -15400 109100
promote34 -16630 112400
rect metal4 -16678 112400 -16582 115800
via45 -16630 115800
rect metal5 -16810 115600 -3820 116000
via45 -4000 115800
rect metal4 -4048 67050 -3952 115800
promote34 -4000 67050
rect metal3 -4048 67002 100 67098
promote34 -15400 114100
promote34 -16630 117400
rect metal4 -16678 117400 -16582 120800
via45 -16630 120800
rect metal5 -16810 120600 -3420 121000
via45 -3600 120800
rect metal4 -3648 69850 -3552 120800
promote34 -3600 69850
rect metal3 -3648 69802 100 69898
promote34 -15400 119100
promote34 -16630 122400
rect metal4 -16678 122400 -16582 125800
via45 -16630 125800
rect metal5 -16810 125600 -3020 126000
via45 -3200 125800
rect metal4 -3248 72650 -3152 125800
promote34 -3200 72650
rect metal3 -3248 72602 100 72698
promote34 -15400 124100
promote34 -16630 127400
rect metal4 -16678 127400 -16582 130800
via45 -16630 130800
rect metal5 -16810 130600 -2620 131000
via45 -2800 130800
rect metal4 -2848 75450 -2752 130800
promote34 -2800 75450
rect metal3 -2848 75402 100 75498
promote34 -15400 129100
promote34 -16630 132400
rect metal4 -16678 132400 -16582 135800
via45 -16630 135800
rect metal5 -16810 135600 -2220 136000
via45 -2400 135800
rect metal4 -2448 78250 -2352 135800
promote34 -2400 78250
rect metal3 -2448 78202 100 78298
promote34 -15400 134100
promote34 -16630 137400
rect metal4 -16678 137400 -16582 140800
via45 -16630 140800
rect metal5 -16810 140600 -1820 141000
via45 -2000 140800
rect metal4 -2048 81050 -1952 140800
promote34 -2000 81050
rect metal3 -2048 81002 100 81098
promote34 -15400 139100
promote34 -16630 142400
rect metal4 -16678 142400 -16582 145800
via45 -16630 145800
rect metal5 -16810 145600 -1420 146000
via45 -1600 145800
rect metal4 -1648 83850 -1552 145800
promote34 -1600 83850
rect metal3 -1648 83802 100 83898
promote34 -15400 144100
promote34 -16630 147400
rect metal4 -16678 147400 -16582 150800
via45 -16630 150800
rect metal5 -16810 150600 -1020 151000
via45 -1200 150800
rect metal4 -1248 86650 -1152 150800
promote34 -1200 86650
rect metal3 -1248 86602 100 86698
promote34 -15400 149100
promote34 -16630 152400
rect metal4 -16678 152400 -16582 155800
via45 -16630 155800
rect metal5 -16810 155600 -620 156000
via45 -800 155800
rect metal4 -848 89450 -752 155800
promote34 -800 89450
rect metal3 -848 89402 100 89498
promote34 -15400 154100
promote34 -16630 157400
rect metal4 -16678 157400 -16582 160800
via45 -16630 160800
rect metal5 -16810 160600 -220 161000
via45 -400 160800
rect metal4 -448 92250 -352 160800
promote34 -400 92250
rect metal3 -448 92202 100 92298
promote34 -15400 159100
rect metal4 -14648 4252 -14552 164440
promote34 -14600 4300
promote34 -14600 9300
promote34 -14600 14300
promote34 -14600 19300
promote34 -14600 24300
promote34 -14600 29300
promote34 -14600 34300
promote34 -14600 39300
promote34 -14600 44300
promote34 -14600 49300
promote34 -14600 54300
promote34 -14600 59300
promote34 -14600 64300
promote34 -14600 69300
promote34 -14600 74300
promote34 -14600 79300
promote34 -14600 84300
promote34 -14600 89300
promote34 -14600 94300
promote34 -14600 99300
promote34 -14600 104300
promote34 -14600 109300
promote34 -14600 114300
promote34 -14600 119300
promote34 -14600 124300
promote34 -14600 129300
promote34 -14600 134300
promote34 -14600 139300
promote34 -14600 144300
promote34 -14600 149300
promote34 -14600 154300
promote34 -14600 159300
via45 -14600 164300
rect metal4 2890 94600 3010 95460
rect metal4 1440 95340 3010 95460
rect metal4 1440 95400 1560 164300
via45 1500 164300
rect metal5 -14780 164100 1680 164500
rect metal4 -14048 952 -13952 165940
promote34 -14000 1000
promote34 -14000 6000
promote34 -14000 11000
promote34 -14000 16000
promote34 -14000 21000
promote34 -14000 26000
promote34 -14000 31000
promote34 -14000 36000
promote34 -14000 41000
promote34 -14000 46000
promote34 -14000 51000
promote34 -14000 56000
promote34 -14000 61000
promote34 -14000 66000
promote34 -14000 71000
promote34 -14000 76000
promote34 -14000 81000
promote34 -14000 86000
promote34 -14000 91000
promote34 -14000 96000
promote34 -14000 101000
promote34 -14000 106000
promote34 -14000 111000
promote34 -14000 116000
promote34 -14000 121000
promote34 -14000 126000
promote34 -14000 131000
promote34 -14000 136000
promote34 -14000 141000
promote34 -14000 146000
promote34 -14000 151000
promote34 -14000 156000
via45 -14000 165800
rect metal4 3090 94600 3210 96060
rect metal4 3090 95940 4060 96060
rect metal4 3940 96000 4060 165800
via45 4000 165800
rect metal5 -14180 165600 4180 166000
rect metal4 -14610 164290 -14590 164310
box values -14610 164290 -14590 164310
label VDD center metal4
port make 0 n
rect metal4 -14010 165790 -13990 165810
box values -14010 165790 -13990 165810
label VSS center metal4
port make 1 n
rect metal4 -15410 4090 -15390 4110
box values -15410 4090 -15390 4110
label ROW0 center metal4
port make 2 n
rect metal4 -15410 9090 -15390 9110
box values -15410 9090 -15390 9110
label ROW1 center metal4
port make 3 n
rect metal4 -15410 14090 -15390 14110
box values -15410 14090 -15390 14110
label ROW2 center metal4
port make 4 n
rect metal4 -15410 19090 -15390 19110
box values -15410 19090 -15390 19110
label ROW3 center metal4
port make 5 n
rect metal4 -15410 24090 -15390 24110
box values -15410 24090 -15390 24110
label ROW4 center metal4
port make 6 n
rect metal4 -15410 29090 -15390 29110
box values -15410 29090 -15390 29110
label ROW5 center metal4
port make 7 n
rect metal4 -15410 34090 -15390 34110
box values -15410 34090 -15390 34110
label ROW6 center metal4
port make 8 n
rect metal4 -15410 39090 -15390 39110
box values -15410 39090 -15390 39110
label ROW7 center metal4
port make 9 n
rect metal4 -15410 44090 -15390 44110
box values -15410 44090 -15390 44110
label ROW8 center metal4
port make 10 n
rect metal4 -15410 49090 -15390 49110
box values -15410 49090 -15390 49110
label ROW9 center metal4
port make 11 n
rect metal4 -15410 54090 -15390 54110
box values -15410 54090 -15390 54110
label ROW10 center metal4
port make 12 n
rect metal4 -15410 59090 -15390 59110
box values -15410 59090 -15390 59110
label ROW11 center metal4
port make 13 n
rect metal4 -15410 64090 -15390 64110
box values -15410 64090 -15390 64110
label ROW12 center metal4
port make 14 n
rect metal4 -15410 69090 -15390 69110
box values -15410 69090 -15390 69110
label ROW13 center metal4
port make 15 n
rect metal4 -15410 74090 -15390 74110
box values -15410 74090 -15390 74110
label ROW14 center metal4
port make 16 n
rect metal4 -15410 79090 -15390 79110
box values -15410 79090 -15390 79110
label ROW15 center metal4
port make 17 n
rect metal4 -15410 84090 -15390 84110
box values -15410 84090 -15390 84110
label ROW16 center metal4
port make 18 n
rect metal4 -15410 89090 -15390 89110
box values -15410 89090 -15390 89110
label ROW17 center metal4
port make 19 n
rect metal4 -15410 94090 -15390 94110
box values -15410 94090 -15390 94110
label ROW18 center metal4
port make 20 n
rect metal4 -15410 99090 -15390 99110
box values -15410 99090 -15390 99110
label ROW19 center metal4
port make 21 n
rect metal4 -15410 104090 -15390 104110
box values -15410 104090 -15390 104110
label ROW20 center metal4
port make 22 n
rect metal4 -15410 109090 -15390 109110
box values -15410 109090 -15390 109110
label ROW21 center metal4
port make 23 n
rect metal4 -15410 114090 -15390 114110
box values -15410 114090 -15390 114110
label ROW22 center metal4
port make 24 n
rect metal4 -15410 119090 -15390 119110
box values -15410 119090 -15390 119110
label ROW23 center metal4
port make 25 n
rect metal4 -15410 124090 -15390 124110
box values -15410 124090 -15390 124110
label ROW24 center metal4
port make 26 n
rect metal4 -15410 129090 -15390 129110
box values -15410 129090 -15390 129110
label ROW25 center metal4
port make 27 n
rect metal4 -15410 134090 -15390 134110
box values -15410 134090 -15390 134110
label ROW26 center metal4
port make 28 n
rect metal4 -15410 139090 -15390 139110
box values -15410 139090 -15390 139110
label ROW27 center metal4
port make 29 n
rect metal4 -15410 144090 -15390 144110
box values -15410 144090 -15390 144110
label ROW28 center metal4
port make 30 n
rect metal4 -15410 149090 -15390 149110
box values -15410 149090 -15390 149110
label ROW29 center metal4
port make 31 n
rect metal4 -15410 154090 -15390 154110
box values -15410 154090 -15390 154110
label ROW30 center metal4
port make 32 n
rect metal4 -15410 159090 -15390 159110
box values -15410 159090 -15390 159110
label ROW31 center metal4
port make 33 n
rect metal4 1840 5090 1860 5110
box values 1840 5090 1860 5110
label BL0 center metal4
port make 34 n
rect metal4 2520 5090 2540 5110
box values 2520 5090 2540 5110
label BLB0 center metal4
port make 35 n
rect metal4 5290 5090 5310 5110
box values 5290 5090 5310 5110
label BL1 center metal4
port make 36 n
rect metal4 5970 5090 5990 5110
box values 5970 5090 5990 5110
label BLB1 center metal4
port make 37 n
rect metal4 8740 5090 8760 5110
box values 8740 5090 8760 5110
label BL2 center metal4
port make 38 n
rect metal4 9420 5090 9440 5110
box values 9420 5090 9440 5110
label BLB2 center metal4
port make 39 n
rect metal4 12190 5090 12210 5110
box values 12190 5090 12210 5110
label BL3 center metal4
port make 40 n
rect metal4 12870 5090 12890 5110
box values 12870 5090 12890 5110
label BLB3 center metal4
port make 41 n
rect metal4 15640 5090 15660 5110
box values 15640 5090 15660 5110
label BL4 center metal4
port make 42 n
rect metal4 16320 5090 16340 5110
box values 16320 5090 16340 5110
label BLB4 center metal4
port make 43 n
rect metal4 19090 5090 19110 5110
box values 19090 5090 19110 5110
label BL5 center metal4
port make 44 n
rect metal4 19770 5090 19790 5110
box values 19770 5090 19790 5110
label BLB5 center metal4
port make 45 n
rect metal4 22540 5090 22560 5110
box values 22540 5090 22560 5110
label BL6 center metal4
port make 46 n
rect metal4 23220 5090 23240 5110
box values 23220 5090 23240 5110
label BLB6 center metal4
port make 47 n
rect metal4 25990 5090 26010 5110
box values 25990 5090 26010 5110
label BL7 center metal4
port make 48 n
rect metal4 26670 5090 26690 5110
box values 26670 5090 26690 5110
label BLB7 center metal4
port make 49 n

save array_32x8_wl_drivers
select top cell
expand
flatten array_32x8_wl_drivers_flat
load array_32x8_wl_drivers_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save array_32x8_wl_drivers_flat
load array_32x8_wl_drivers
gds write array_32x8_wl_drivers.gds
load array_32x8_wl_drivers_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
