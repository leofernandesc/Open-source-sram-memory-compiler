snap internal
path search +.
load fabric_32x8_external_rows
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

getcell bitcell_6t_abut child 0 0 parent 0 36000
getcell bitcell_6t_abut child 0 0 parent 3450 36000
getcell bitcell_6t_abut child 0 0 parent 6900 36000
getcell bitcell_6t_abut child 0 0 parent 10350 36000
getcell bitcell_6t_abut child 0 0 parent 13800 36000
getcell bitcell_6t_abut child 0 0 parent 17250 36000
getcell bitcell_6t_abut child 0 0 parent 20700 36000
getcell bitcell_6t_abut child 0 0 parent 24150 36000
getcell wl_driver child 0 0 parent -16400 35600
getcell bitcell_6t_abut child 0 0 parent 0 38800
getcell bitcell_6t_abut child 0 0 parent 3450 38800
getcell bitcell_6t_abut child 0 0 parent 6900 38800
getcell bitcell_6t_abut child 0 0 parent 10350 38800
getcell bitcell_6t_abut child 0 0 parent 13800 38800
getcell bitcell_6t_abut child 0 0 parent 17250 38800
getcell bitcell_6t_abut child 0 0 parent 20700 38800
getcell bitcell_6t_abut child 0 0 parent 24150 38800
getcell wl_driver child 0 0 parent -16400 40600
getcell bitcell_6t_abut child 0 0 parent 0 41600
getcell bitcell_6t_abut child 0 0 parent 3450 41600
getcell bitcell_6t_abut child 0 0 parent 6900 41600
getcell bitcell_6t_abut child 0 0 parent 10350 41600
getcell bitcell_6t_abut child 0 0 parent 13800 41600
getcell bitcell_6t_abut child 0 0 parent 17250 41600
getcell bitcell_6t_abut child 0 0 parent 20700 41600
getcell bitcell_6t_abut child 0 0 parent 24150 41600
getcell wl_driver child 0 0 parent -16400 45600
getcell bitcell_6t_abut child 0 0 parent 0 44400
getcell bitcell_6t_abut child 0 0 parent 3450 44400
getcell bitcell_6t_abut child 0 0 parent 6900 44400
getcell bitcell_6t_abut child 0 0 parent 10350 44400
getcell bitcell_6t_abut child 0 0 parent 13800 44400
getcell bitcell_6t_abut child 0 0 parent 17250 44400
getcell bitcell_6t_abut child 0 0 parent 20700 44400
getcell bitcell_6t_abut child 0 0 parent 24150 44400
getcell wl_driver child 0 0 parent -16400 50600
getcell bitcell_6t_abut child 0 0 parent 0 47200
getcell bitcell_6t_abut child 0 0 parent 3450 47200
getcell bitcell_6t_abut child 0 0 parent 6900 47200
getcell bitcell_6t_abut child 0 0 parent 10350 47200
getcell bitcell_6t_abut child 0 0 parent 13800 47200
getcell bitcell_6t_abut child 0 0 parent 17250 47200
getcell bitcell_6t_abut child 0 0 parent 20700 47200
getcell bitcell_6t_abut child 0 0 parent 24150 47200
getcell wl_driver child 0 0 parent -16400 55600
getcell bitcell_6t_abut child 0 0 parent 0 50000
getcell bitcell_6t_abut child 0 0 parent 3450 50000
getcell bitcell_6t_abut child 0 0 parent 6900 50000
getcell bitcell_6t_abut child 0 0 parent 10350 50000
getcell bitcell_6t_abut child 0 0 parent 13800 50000
getcell bitcell_6t_abut child 0 0 parent 17250 50000
getcell bitcell_6t_abut child 0 0 parent 20700 50000
getcell bitcell_6t_abut child 0 0 parent 24150 50000
getcell wl_driver child 0 0 parent -16400 60600
getcell bitcell_6t_abut child 0 0 parent 0 52800
getcell bitcell_6t_abut child 0 0 parent 3450 52800
getcell bitcell_6t_abut child 0 0 parent 6900 52800
getcell bitcell_6t_abut child 0 0 parent 10350 52800
getcell bitcell_6t_abut child 0 0 parent 13800 52800
getcell bitcell_6t_abut child 0 0 parent 17250 52800
getcell bitcell_6t_abut child 0 0 parent 20700 52800
getcell bitcell_6t_abut child 0 0 parent 24150 52800
getcell wl_driver child 0 0 parent -16400 65600
getcell bitcell_6t_abut child 0 0 parent 0 55600
getcell bitcell_6t_abut child 0 0 parent 3450 55600
getcell bitcell_6t_abut child 0 0 parent 6900 55600
getcell bitcell_6t_abut child 0 0 parent 10350 55600
getcell bitcell_6t_abut child 0 0 parent 13800 55600
getcell bitcell_6t_abut child 0 0 parent 17250 55600
getcell bitcell_6t_abut child 0 0 parent 20700 55600
getcell bitcell_6t_abut child 0 0 parent 24150 55600
getcell wl_driver child 0 0 parent -16400 70600
getcell bitcell_6t_abut child 0 0 parent 0 58400
getcell bitcell_6t_abut child 0 0 parent 3450 58400
getcell bitcell_6t_abut child 0 0 parent 6900 58400
getcell bitcell_6t_abut child 0 0 parent 10350 58400
getcell bitcell_6t_abut child 0 0 parent 13800 58400
getcell bitcell_6t_abut child 0 0 parent 17250 58400
getcell bitcell_6t_abut child 0 0 parent 20700 58400
getcell bitcell_6t_abut child 0 0 parent 24150 58400
getcell wl_driver child 0 0 parent -16400 75600
getcell bitcell_6t_abut child 0 0 parent 0 61200
getcell bitcell_6t_abut child 0 0 parent 3450 61200
getcell bitcell_6t_abut child 0 0 parent 6900 61200
getcell bitcell_6t_abut child 0 0 parent 10350 61200
getcell bitcell_6t_abut child 0 0 parent 13800 61200
getcell bitcell_6t_abut child 0 0 parent 17250 61200
getcell bitcell_6t_abut child 0 0 parent 20700 61200
getcell bitcell_6t_abut child 0 0 parent 24150 61200
getcell wl_driver child 0 0 parent -16400 80600
getcell bitcell_6t_abut child 0 0 parent 0 64000
getcell bitcell_6t_abut child 0 0 parent 3450 64000
getcell bitcell_6t_abut child 0 0 parent 6900 64000
getcell bitcell_6t_abut child 0 0 parent 10350 64000
getcell bitcell_6t_abut child 0 0 parent 13800 64000
getcell bitcell_6t_abut child 0 0 parent 17250 64000
getcell bitcell_6t_abut child 0 0 parent 20700 64000
getcell bitcell_6t_abut child 0 0 parent 24150 64000
getcell wl_driver child 0 0 parent -16400 85600
getcell bitcell_6t_abut child 0 0 parent 0 66800
getcell bitcell_6t_abut child 0 0 parent 3450 66800
getcell bitcell_6t_abut child 0 0 parent 6900 66800
getcell bitcell_6t_abut child 0 0 parent 10350 66800
getcell bitcell_6t_abut child 0 0 parent 13800 66800
getcell bitcell_6t_abut child 0 0 parent 17250 66800
getcell bitcell_6t_abut child 0 0 parent 20700 66800
getcell bitcell_6t_abut child 0 0 parent 24150 66800
getcell wl_driver child 0 0 parent -16400 90600
getcell bitcell_6t_abut child 0 0 parent 0 69600
getcell bitcell_6t_abut child 0 0 parent 3450 69600
getcell bitcell_6t_abut child 0 0 parent 6900 69600
getcell bitcell_6t_abut child 0 0 parent 10350 69600
getcell bitcell_6t_abut child 0 0 parent 13800 69600
getcell bitcell_6t_abut child 0 0 parent 17250 69600
getcell bitcell_6t_abut child 0 0 parent 20700 69600
getcell bitcell_6t_abut child 0 0 parent 24150 69600
getcell wl_driver child 0 0 parent -16400 95600
getcell bitcell_6t_abut child 0 0 parent 0 72400
getcell bitcell_6t_abut child 0 0 parent 3450 72400
getcell bitcell_6t_abut child 0 0 parent 6900 72400
getcell bitcell_6t_abut child 0 0 parent 10350 72400
getcell bitcell_6t_abut child 0 0 parent 13800 72400
getcell bitcell_6t_abut child 0 0 parent 17250 72400
getcell bitcell_6t_abut child 0 0 parent 20700 72400
getcell bitcell_6t_abut child 0 0 parent 24150 72400
getcell wl_driver child 0 0 parent -16400 100600
getcell bitcell_6t_abut child 0 0 parent 0 75200
getcell bitcell_6t_abut child 0 0 parent 3450 75200
getcell bitcell_6t_abut child 0 0 parent 6900 75200
getcell bitcell_6t_abut child 0 0 parent 10350 75200
getcell bitcell_6t_abut child 0 0 parent 13800 75200
getcell bitcell_6t_abut child 0 0 parent 17250 75200
getcell bitcell_6t_abut child 0 0 parent 20700 75200
getcell bitcell_6t_abut child 0 0 parent 24150 75200
getcell wl_driver child 0 0 parent -16400 105600
getcell bitcell_6t_abut child 0 0 parent 0 78000
getcell bitcell_6t_abut child 0 0 parent 3450 78000
getcell bitcell_6t_abut child 0 0 parent 6900 78000
getcell bitcell_6t_abut child 0 0 parent 10350 78000
getcell bitcell_6t_abut child 0 0 parent 13800 78000
getcell bitcell_6t_abut child 0 0 parent 17250 78000
getcell bitcell_6t_abut child 0 0 parent 20700 78000
getcell bitcell_6t_abut child 0 0 parent 24150 78000
getcell wl_driver child 0 0 parent -16400 110600
getcell bitcell_6t_abut child 0 0 parent 0 80800
getcell bitcell_6t_abut child 0 0 parent 3450 80800
getcell bitcell_6t_abut child 0 0 parent 6900 80800
getcell bitcell_6t_abut child 0 0 parent 10350 80800
getcell bitcell_6t_abut child 0 0 parent 13800 80800
getcell bitcell_6t_abut child 0 0 parent 17250 80800
getcell bitcell_6t_abut child 0 0 parent 20700 80800
getcell bitcell_6t_abut child 0 0 parent 24150 80800
getcell wl_driver child 0 0 parent -16400 115600
getcell bitcell_6t_abut child 0 0 parent 0 83600
getcell bitcell_6t_abut child 0 0 parent 3450 83600
getcell bitcell_6t_abut child 0 0 parent 6900 83600
getcell bitcell_6t_abut child 0 0 parent 10350 83600
getcell bitcell_6t_abut child 0 0 parent 13800 83600
getcell bitcell_6t_abut child 0 0 parent 17250 83600
getcell bitcell_6t_abut child 0 0 parent 20700 83600
getcell bitcell_6t_abut child 0 0 parent 24150 83600
getcell wl_driver child 0 0 parent -16400 120600
getcell bitcell_6t_abut child 0 0 parent 0 86400
getcell bitcell_6t_abut child 0 0 parent 3450 86400
getcell bitcell_6t_abut child 0 0 parent 6900 86400
getcell bitcell_6t_abut child 0 0 parent 10350 86400
getcell bitcell_6t_abut child 0 0 parent 13800 86400
getcell bitcell_6t_abut child 0 0 parent 17250 86400
getcell bitcell_6t_abut child 0 0 parent 20700 86400
getcell bitcell_6t_abut child 0 0 parent 24150 86400
getcell wl_driver child 0 0 parent -16400 125600
getcell bitcell_6t_abut child 0 0 parent 0 89200
getcell bitcell_6t_abut child 0 0 parent 3450 89200
getcell bitcell_6t_abut child 0 0 parent 6900 89200
getcell bitcell_6t_abut child 0 0 parent 10350 89200
getcell bitcell_6t_abut child 0 0 parent 13800 89200
getcell bitcell_6t_abut child 0 0 parent 17250 89200
getcell bitcell_6t_abut child 0 0 parent 20700 89200
getcell bitcell_6t_abut child 0 0 parent 24150 89200
getcell wl_driver child 0 0 parent -16400 130600
getcell bitcell_6t_abut child 0 0 parent 0 92000
getcell bitcell_6t_abut child 0 0 parent 3450 92000
getcell bitcell_6t_abut child 0 0 parent 6900 92000
getcell bitcell_6t_abut child 0 0 parent 10350 92000
getcell bitcell_6t_abut child 0 0 parent 13800 92000
getcell bitcell_6t_abut child 0 0 parent 17250 92000
getcell bitcell_6t_abut child 0 0 parent 20700 92000
getcell bitcell_6t_abut child 0 0 parent 24150 92000
getcell wl_driver child 0 0 parent -16400 135600
getcell bitcell_6t_abut child 0 0 parent 0 94800
getcell bitcell_6t_abut child 0 0 parent 3450 94800
getcell bitcell_6t_abut child 0 0 parent 6900 94800
getcell bitcell_6t_abut child 0 0 parent 10350 94800
getcell bitcell_6t_abut child 0 0 parent 13800 94800
getcell bitcell_6t_abut child 0 0 parent 17250 94800
getcell bitcell_6t_abut child 0 0 parent 20700 94800
getcell bitcell_6t_abut child 0 0 parent 24150 94800
getcell wl_driver child 0 0 parent -16400 140600
getcell bitcell_6t_abut child 0 0 parent 0 97600
getcell bitcell_6t_abut child 0 0 parent 3450 97600
getcell bitcell_6t_abut child 0 0 parent 6900 97600
getcell bitcell_6t_abut child 0 0 parent 10350 97600
getcell bitcell_6t_abut child 0 0 parent 13800 97600
getcell bitcell_6t_abut child 0 0 parent 17250 97600
getcell bitcell_6t_abut child 0 0 parent 20700 97600
getcell bitcell_6t_abut child 0 0 parent 24150 97600
getcell wl_driver child 0 0 parent -16400 145600
getcell bitcell_6t_abut child 0 0 parent 0 100400
getcell bitcell_6t_abut child 0 0 parent 3450 100400
getcell bitcell_6t_abut child 0 0 parent 6900 100400
getcell bitcell_6t_abut child 0 0 parent 10350 100400
getcell bitcell_6t_abut child 0 0 parent 13800 100400
getcell bitcell_6t_abut child 0 0 parent 17250 100400
getcell bitcell_6t_abut child 0 0 parent 20700 100400
getcell bitcell_6t_abut child 0 0 parent 24150 100400
getcell wl_driver child 0 0 parent -16400 150600
getcell bitcell_6t_abut child 0 0 parent 0 103200
getcell bitcell_6t_abut child 0 0 parent 3450 103200
getcell bitcell_6t_abut child 0 0 parent 6900 103200
getcell bitcell_6t_abut child 0 0 parent 10350 103200
getcell bitcell_6t_abut child 0 0 parent 13800 103200
getcell bitcell_6t_abut child 0 0 parent 17250 103200
getcell bitcell_6t_abut child 0 0 parent 20700 103200
getcell bitcell_6t_abut child 0 0 parent 24150 103200
getcell wl_driver child 0 0 parent -16400 155600
getcell bitcell_6t_abut child 0 0 parent 0 106000
getcell bitcell_6t_abut child 0 0 parent 3450 106000
getcell bitcell_6t_abut child 0 0 parent 6900 106000
getcell bitcell_6t_abut child 0 0 parent 10350 106000
getcell bitcell_6t_abut child 0 0 parent 13800 106000
getcell bitcell_6t_abut child 0 0 parent 17250 106000
getcell bitcell_6t_abut child 0 0 parent 20700 106000
getcell bitcell_6t_abut child 0 0 parent 24150 106000
getcell wl_driver child 0 0 parent -16400 160600
getcell bitcell_6t_abut child 0 0 parent 0 108800
getcell bitcell_6t_abut child 0 0 parent 3450 108800
getcell bitcell_6t_abut child 0 0 parent 6900 108800
getcell bitcell_6t_abut child 0 0 parent 10350 108800
getcell bitcell_6t_abut child 0 0 parent 13800 108800
getcell bitcell_6t_abut child 0 0 parent 17250 108800
getcell bitcell_6t_abut child 0 0 parent 20700 108800
getcell bitcell_6t_abut child 0 0 parent 24150 108800
getcell wl_driver child 0 0 parent -16400 165600
getcell bitcell_6t_abut child 0 0 parent 0 111600
getcell bitcell_6t_abut child 0 0 parent 3450 111600
getcell bitcell_6t_abut child 0 0 parent 6900 111600
getcell bitcell_6t_abut child 0 0 parent 10350 111600
getcell bitcell_6t_abut child 0 0 parent 13800 111600
getcell bitcell_6t_abut child 0 0 parent 17250 111600
getcell bitcell_6t_abut child 0 0 parent 20700 111600
getcell bitcell_6t_abut child 0 0 parent 24150 111600
getcell wl_driver child 0 0 parent -16400 170600
getcell bitcell_6t_abut child 0 0 parent 0 114400
getcell bitcell_6t_abut child 0 0 parent 3450 114400
getcell bitcell_6t_abut child 0 0 parent 6900 114400
getcell bitcell_6t_abut child 0 0 parent 10350 114400
getcell bitcell_6t_abut child 0 0 parent 13800 114400
getcell bitcell_6t_abut child 0 0 parent 17250 114400
getcell bitcell_6t_abut child 0 0 parent 20700 114400
getcell bitcell_6t_abut child 0 0 parent 24150 114400
getcell wl_driver child 0 0 parent -16400 175600
getcell bitcell_6t_abut child 0 0 parent 0 117200
getcell bitcell_6t_abut child 0 0 parent 3450 117200
getcell bitcell_6t_abut child 0 0 parent 6900 117200
getcell bitcell_6t_abut child 0 0 parent 10350 117200
getcell bitcell_6t_abut child 0 0 parent 13800 117200
getcell bitcell_6t_abut child 0 0 parent 17250 117200
getcell bitcell_6t_abut child 0 0 parent 20700 117200
getcell bitcell_6t_abut child 0 0 parent 24150 117200
getcell wl_driver child 0 0 parent -16400 180600
getcell bitcell_6t_abut child 0 0 parent 0 120000
getcell bitcell_6t_abut child 0 0 parent 3450 120000
getcell bitcell_6t_abut child 0 0 parent 6900 120000
getcell bitcell_6t_abut child 0 0 parent 10350 120000
getcell bitcell_6t_abut child 0 0 parent 13800 120000
getcell bitcell_6t_abut child 0 0 parent 17250 120000
getcell bitcell_6t_abut child 0 0 parent 20700 120000
getcell bitcell_6t_abut child 0 0 parent 24150 120000
getcell wl_driver child 0 0 parent -16400 185600
getcell bitcell_6t_abut child 0 0 parent 0 122800
getcell bitcell_6t_abut child 0 0 parent 3450 122800
getcell bitcell_6t_abut child 0 0 parent 6900 122800
getcell bitcell_6t_abut child 0 0 parent 10350 122800
getcell bitcell_6t_abut child 0 0 parent 13800 122800
getcell bitcell_6t_abut child 0 0 parent 17250 122800
getcell bitcell_6t_abut child 0 0 parent 20700 122800
getcell bitcell_6t_abut child 0 0 parent 24150 122800
getcell wl_driver child 0 0 parent -16400 190600
promote34 -16630 33400
rect metal4 -16678 33400 -16582 36800
via45 -16630 36800
rect metal5 -16810 36600 -12620 37000
via45 -12800 36800
rect metal4 -12848 36450 -12752 36800
promote34 -12800 36450
rect metal3 -12848 36402 100 36498
promote34 -15400 35100
promote34 -16630 38400
rect metal4 -16678 38400 -16582 41800
via45 -16630 41800
rect metal5 -16810 41600 -12220 42000
via45 -12400 41800
rect metal4 -12448 39250 -12352 41800
promote34 -12400 39250
rect metal3 -12448 39202 100 39298
promote34 -15400 40100
promote34 -16630 43400
rect metal4 -16678 43400 -16582 46800
via45 -16630 46800
rect metal5 -16810 46600 -11820 47000
via45 -12000 46800
rect metal4 -12048 42050 -11952 46800
promote34 -12000 42050
rect metal3 -12048 42002 100 42098
promote34 -15400 45100
promote34 -16630 48400
rect metal4 -16678 48400 -16582 51800
via45 -16630 51800
rect metal5 -16810 51600 -11420 52000
via45 -11600 51800
rect metal4 -11648 44850 -11552 51800
promote34 -11600 44850
rect metal3 -11648 44802 100 44898
promote34 -15400 50100
promote34 -16630 53400
rect metal4 -16678 53400 -16582 56800
via45 -16630 56800
rect metal5 -16810 56600 -11020 57000
via45 -11200 56800
rect metal4 -11248 47650 -11152 56800
promote34 -11200 47650
rect metal3 -11248 47602 100 47698
promote34 -15400 55100
promote34 -16630 58400
rect metal4 -16678 58400 -16582 61800
via45 -16630 61800
rect metal5 -16810 61600 -10620 62000
via45 -10800 61800
rect metal4 -10848 50450 -10752 61800
promote34 -10800 50450
rect metal3 -10848 50402 100 50498
promote34 -15400 60100
promote34 -16630 63400
rect metal4 -16678 63400 -16582 66800
via45 -16630 66800
rect metal5 -16810 66600 -10220 67000
via45 -10400 66800
rect metal4 -10448 53250 -10352 66800
promote34 -10400 53250
rect metal3 -10448 53202 100 53298
promote34 -15400 65100
promote34 -16630 68400
rect metal4 -16678 68400 -16582 71800
via45 -16630 71800
rect metal5 -16810 71600 -9820 72000
via45 -10000 71800
rect metal4 -10048 56050 -9952 71800
promote34 -10000 56050
rect metal3 -10048 56002 100 56098
promote34 -15400 70100
promote34 -16630 73400
rect metal4 -16678 73400 -16582 76800
via45 -16630 76800
rect metal5 -16810 76600 -9420 77000
via45 -9600 76800
rect metal4 -9648 58850 -9552 76800
promote34 -9600 58850
rect metal3 -9648 58802 100 58898
promote34 -15400 75100
promote34 -16630 78400
rect metal4 -16678 78400 -16582 81800
via45 -16630 81800
rect metal5 -16810 81600 -9020 82000
via45 -9200 81800
rect metal4 -9248 61650 -9152 81800
promote34 -9200 61650
rect metal3 -9248 61602 100 61698
promote34 -15400 80100
promote34 -16630 83400
rect metal4 -16678 83400 -16582 86800
via45 -16630 86800
rect metal5 -16810 86600 -8620 87000
via45 -8800 86800
rect metal4 -8848 64450 -8752 86800
promote34 -8800 64450
rect metal3 -8848 64402 100 64498
promote34 -15400 85100
promote34 -16630 88400
rect metal4 -16678 88400 -16582 91800
via45 -16630 91800
rect metal5 -16810 91600 -8220 92000
via45 -8400 91800
rect metal4 -8448 67250 -8352 91800
promote34 -8400 67250
rect metal3 -8448 67202 100 67298
promote34 -15400 90100
promote34 -16630 93400
rect metal4 -16678 93400 -16582 96800
via45 -16630 96800
rect metal5 -16810 96600 -7820 97000
via45 -8000 96800
rect metal4 -8048 70050 -7952 96800
promote34 -8000 70050
rect metal3 -8048 70002 100 70098
promote34 -15400 95100
promote34 -16630 98400
rect metal4 -16678 98400 -16582 101800
via45 -16630 101800
rect metal5 -16810 101600 -7420 102000
via45 -7600 101800
rect metal4 -7648 72850 -7552 101800
promote34 -7600 72850
rect metal3 -7648 72802 100 72898
promote34 -15400 100100
promote34 -16630 103400
rect metal4 -16678 103400 -16582 106800
via45 -16630 106800
rect metal5 -16810 106600 -7020 107000
via45 -7200 106800
rect metal4 -7248 75650 -7152 106800
promote34 -7200 75650
rect metal3 -7248 75602 100 75698
promote34 -15400 105100
promote34 -16630 108400
rect metal4 -16678 108400 -16582 111800
via45 -16630 111800
rect metal5 -16810 111600 -6620 112000
via45 -6800 111800
rect metal4 -6848 78450 -6752 111800
promote34 -6800 78450
rect metal3 -6848 78402 100 78498
promote34 -15400 110100
promote34 -16630 113400
rect metal4 -16678 113400 -16582 116800
via45 -16630 116800
rect metal5 -16810 116600 -6220 117000
via45 -6400 116800
rect metal4 -6448 81250 -6352 116800
promote34 -6400 81250
rect metal3 -6448 81202 100 81298
promote34 -15400 115100
promote34 -16630 118400
rect metal4 -16678 118400 -16582 121800
via45 -16630 121800
rect metal5 -16810 121600 -5820 122000
via45 -6000 121800
rect metal4 -6048 84050 -5952 121800
promote34 -6000 84050
rect metal3 -6048 84002 100 84098
promote34 -15400 120100
promote34 -16630 123400
rect metal4 -16678 123400 -16582 126800
via45 -16630 126800
rect metal5 -16810 126600 -5420 127000
via45 -5600 126800
rect metal4 -5648 86850 -5552 126800
promote34 -5600 86850
rect metal3 -5648 86802 100 86898
promote34 -15400 125100
promote34 -16630 128400
rect metal4 -16678 128400 -16582 131800
via45 -16630 131800
rect metal5 -16810 131600 -5020 132000
via45 -5200 131800
rect metal4 -5248 89650 -5152 131800
promote34 -5200 89650
rect metal3 -5248 89602 100 89698
promote34 -15400 130100
promote34 -16630 133400
rect metal4 -16678 133400 -16582 136800
via45 -16630 136800
rect metal5 -16810 136600 -4620 137000
via45 -4800 136800
rect metal4 -4848 92450 -4752 136800
promote34 -4800 92450
rect metal3 -4848 92402 100 92498
promote34 -15400 135100
promote34 -16630 138400
rect metal4 -16678 138400 -16582 141800
via45 -16630 141800
rect metal5 -16810 141600 -4220 142000
via45 -4400 141800
rect metal4 -4448 95250 -4352 141800
promote34 -4400 95250
rect metal3 -4448 95202 100 95298
promote34 -15400 140100
promote34 -16630 143400
rect metal4 -16678 143400 -16582 146800
via45 -16630 146800
rect metal5 -16810 146600 -3820 147000
via45 -4000 146800
rect metal4 -4048 98050 -3952 146800
promote34 -4000 98050
rect metal3 -4048 98002 100 98098
promote34 -15400 145100
promote34 -16630 148400
rect metal4 -16678 148400 -16582 151800
via45 -16630 151800
rect metal5 -16810 151600 -3420 152000
via45 -3600 151800
rect metal4 -3648 100850 -3552 151800
promote34 -3600 100850
rect metal3 -3648 100802 100 100898
promote34 -15400 150100
promote34 -16630 153400
rect metal4 -16678 153400 -16582 156800
via45 -16630 156800
rect metal5 -16810 156600 -3020 157000
via45 -3200 156800
rect metal4 -3248 103650 -3152 156800
promote34 -3200 103650
rect metal3 -3248 103602 100 103698
promote34 -15400 155100
promote34 -16630 158400
rect metal4 -16678 158400 -16582 161800
via45 -16630 161800
rect metal5 -16810 161600 -2620 162000
via45 -2800 161800
rect metal4 -2848 106450 -2752 161800
promote34 -2800 106450
rect metal3 -2848 106402 100 106498
promote34 -15400 160100
promote34 -16630 163400
rect metal4 -16678 163400 -16582 166800
via45 -16630 166800
rect metal5 -16810 166600 -2220 167000
via45 -2400 166800
rect metal4 -2448 109250 -2352 166800
promote34 -2400 109250
rect metal3 -2448 109202 100 109298
promote34 -15400 165100
promote34 -16630 168400
rect metal4 -16678 168400 -16582 171800
via45 -16630 171800
rect metal5 -16810 171600 -1820 172000
via45 -2000 171800
rect metal4 -2048 112050 -1952 171800
promote34 -2000 112050
rect metal3 -2048 112002 100 112098
promote34 -15400 170100
promote34 -16630 173400
rect metal4 -16678 173400 -16582 176800
via45 -16630 176800
rect metal5 -16810 176600 -1420 177000
via45 -1600 176800
rect metal4 -1648 114850 -1552 176800
promote34 -1600 114850
rect metal3 -1648 114802 100 114898
promote34 -15400 175100
promote34 -16630 178400
rect metal4 -16678 178400 -16582 181800
via45 -16630 181800
rect metal5 -16810 181600 -1020 182000
via45 -1200 181800
rect metal4 -1248 117650 -1152 181800
promote34 -1200 117650
rect metal3 -1248 117602 100 117698
promote34 -15400 180100
promote34 -16630 183400
rect metal4 -16678 183400 -16582 186800
via45 -16630 186800
rect metal5 -16810 186600 -620 187000
via45 -800 186800
rect metal4 -848 120450 -752 186800
promote34 -800 120450
rect metal3 -848 120402 100 120498
promote34 -15400 185100
promote34 -16630 188400
rect metal4 -16678 188400 -16582 191800
via45 -16630 191800
rect metal5 -16810 191600 -220 192000
via45 -400 191800
rect metal4 -448 123250 -352 191800
promote34 -400 123250
rect metal3 -448 123202 100 123298
promote34 -15400 190100
rect metal4 -14648 35252 -14552 195440
promote34 -14600 35300
promote34 -14600 40300
promote34 -14600 45300
promote34 -14600 50300
promote34 -14600 55300
promote34 -14600 60300
promote34 -14600 65300
promote34 -14600 70300
promote34 -14600 75300
promote34 -14600 80300
promote34 -14600 85300
promote34 -14600 90300
promote34 -14600 95300
promote34 -14600 100300
promote34 -14600 105300
promote34 -14600 110300
promote34 -14600 115300
promote34 -14600 120300
promote34 -14600 125300
promote34 -14600 130300
promote34 -14600 135300
promote34 -14600 140300
promote34 -14600 145300
promote34 -14600 150300
promote34 -14600 155300
promote34 -14600 160300
promote34 -14600 165300
promote34 -14600 170300
promote34 -14600 175300
promote34 -14600 180300
promote34 -14600 185300
promote34 -14600 190300
via45 -14600 195300
rect metal4 2890 125600 3010 126460
rect metal4 1440 126340 3010 126460
rect metal4 1440 126400 1560 195300
via45 1500 195300
rect metal5 -14780 195100 1680 195500
rect metal4 -14048 31952 -13952 196940
promote34 -14000 32000
promote34 -14000 37000
promote34 -14000 42000
promote34 -14000 47000
promote34 -14000 52000
promote34 -14000 57000
promote34 -14000 62000
promote34 -14000 67000
promote34 -14000 72000
promote34 -14000 77000
promote34 -14000 82000
promote34 -14000 87000
promote34 -14000 92000
promote34 -14000 97000
promote34 -14000 102000
promote34 -14000 107000
promote34 -14000 112000
promote34 -14000 117000
promote34 -14000 122000
promote34 -14000 127000
promote34 -14000 132000
promote34 -14000 137000
promote34 -14000 142000
promote34 -14000 147000
promote34 -14000 152000
promote34 -14000 157000
promote34 -14000 162000
promote34 -14000 167000
promote34 -14000 172000
promote34 -14000 177000
promote34 -14000 182000
promote34 -14000 187000
via45 -14000 196800
rect metal4 3090 125600 3210 127060
rect metal4 3090 126940 4060 127060
rect metal4 3940 127000 4060 196800
via45 4000 196800
rect metal5 -14180 196600 4180 197000
getcell precharge child 0 0 parent 0 30000
getcell write_driver child 0 0 parent 0 15000
getcell sense_amp child 0 0 parent 0 23000
getcell precharge child 0 0 parent 6000 30000
getcell write_driver child 0 0 parent 6000 15000
getcell sense_amp child 0 0 parent 6000 23000
getcell precharge child 0 0 parent 12000 30000
getcell write_driver child 0 0 parent 12000 15000
getcell sense_amp child 0 0 parent 12000 23000
getcell precharge child 0 0 parent 18000 30000
getcell write_driver child 0 0 parent 18000 15000
getcell precharge child 0 0 parent 24000 30000
getcell write_driver child 0 0 parent 24000 15000
getcell sense_amp child 0 0 parent 24000 23000
getcell precharge child 0 0 parent 30000 30000
getcell write_driver child 0 0 parent 30000 15000
getcell sense_amp child 0 0 parent 30000 23000
getcell precharge child 0 0 parent 36000 30000
getcell write_driver child 0 0 parent 36000 15000
getcell precharge child 0 0 parent 42000 30000
getcell write_driver child 0 0 parent 42000 15000
promote34 1800 29700
promote34 2400 28150
promote34 600 28500
promote34 1200 28350
promote34 1800 14700
promote34 2400 9300
promote34 600 12700
promote34 1200 12550
promote34 1800 22700
promote34 2400 19400
promote34 600 22500
promote34 1200 22350
promote34 7800 29700
promote34 8400 28150
promote34 6600 28500
promote34 7200 28350
promote34 7800 14700
promote34 8400 9300
promote34 6600 12700
promote34 7200 12550
promote34 7800 22700
promote34 8400 19400
promote34 6600 22500
promote34 7200 22350
promote34 13800 29700
promote34 14400 28150
promote34 12600 28500
promote34 13200 28350
promote34 13800 14700
promote34 14400 9300
promote34 12600 12700
promote34 13200 12550
promote34 13800 22700
promote34 14400 19400
promote34 12600 22500
promote34 13200 22350
promote34 19800 29700
promote34 20400 28150
promote34 18600 28500
promote34 19200 28350
promote34 19800 14700
promote34 20400 9300
promote34 18600 12700
promote34 19200 12550
promote34 25800 29700
promote34 26400 28150
promote34 24600 28500
promote34 25200 28350
promote34 25800 14700
promote34 26400 9300
promote34 24600 12700
promote34 25200 12550
promote34 25800 22700
promote34 26400 19400
promote34 24600 22500
promote34 25200 22350
promote34 31800 29700
promote34 32400 28150
promote34 30600 28500
promote34 31200 28350
promote34 31800 14700
promote34 32400 9300
promote34 30600 12700
promote34 31200 12550
promote34 31800 22700
promote34 32400 19400
promote34 30600 22500
promote34 31200 22350
promote34 37800 29700
promote34 38400 28150
promote34 36600 28500
promote34 37200 28350
promote34 37800 14700
promote34 38400 9300
promote34 36600 12700
promote34 37200 12550
promote34 43800 29700
promote34 44400 28150
promote34 42600 28500
promote34 43200 28350
promote34 43800 14700
promote34 44400 9300
promote34 42600 12700
promote34 43200 12550
rect metal4 552 9000 648 33248
promote34 600 33200
promote34 1850 33200
rect metal3 552 33152 1898 33248
rect metal4 1790 33200 1910 36000
rect metal4 1152 9000 1248 33428
promote34 1200 33380
promote34 2530 33380
rect metal3 1152 33332 2578 33428
rect metal4 2470 33380 2590 36000
rect metal4 1752 9000 1848 31540
via45 1800 31400
rect metal4 2352 9000 2448 32540
via45 2400 32400
rect metal4 6552 9000 6648 33608
promote34 6600 33560
promote34 5300 33560
rect metal3 5252 33512 6648 33608
rect metal4 5240 33560 5360 36000
rect metal4 7152 9000 7248 33788
promote34 7200 33740
promote34 5980 33740
rect metal3 5932 33692 7248 33788
rect metal4 5920 33740 6040 36000
rect metal4 7752 9000 7848 31540
via45 7800 31400
rect metal4 8352 9000 8448 32540
via45 8400 32400
rect metal4 12552 9000 12648 33968
promote34 12600 33920
promote34 8750 33920
rect metal3 8702 33872 12648 33968
rect metal4 8690 33920 8810 36000
rect metal4 13152 9000 13248 34148
promote34 13200 34100
promote34 9430 34100
rect metal3 9382 34052 13248 34148
rect metal4 9370 34100 9490 36000
rect metal4 13752 9000 13848 31540
via45 13800 31400
rect metal4 14352 9000 14448 32540
via45 14400 32400
rect metal4 18552 9000 18648 34328
promote34 18600 34280
promote34 12200 34280
rect metal3 12152 34232 18648 34328
rect metal4 12140 34280 12260 36000
rect metal4 19152 9000 19248 34508
promote34 19200 34460
promote34 12880 34460
rect metal3 12832 34412 19248 34508
rect metal4 12820 34460 12940 36000
rect metal4 19752 9000 19848 31540
via45 19800 31400
rect metal4 20352 9000 20448 32540
via45 20400 32400
rect metal4 24552 9000 24648 34688
promote34 24600 34640
promote34 15650 34640
rect metal3 15602 34592 24648 34688
rect metal4 15590 34640 15710 36000
rect metal4 25152 9000 25248 34868
promote34 25200 34820
promote34 16330 34820
rect metal3 16282 34772 25248 34868
rect metal4 16270 34820 16390 36000
rect metal4 25752 9000 25848 31540
via45 25800 31400
rect metal4 26352 9000 26448 32540
via45 26400 32400
rect metal4 30552 9000 30648 35048
promote34 30600 35000
promote34 19100 35000
rect metal3 19052 34952 30648 35048
rect metal4 19040 35000 19160 36000
rect metal4 31152 9000 31248 35228
promote34 31200 35180
promote34 19780 35180
rect metal3 19732 35132 31248 35228
rect metal4 19720 35180 19840 36000
rect metal4 31752 9000 31848 31540
via45 31800 31400
rect metal4 32352 9000 32448 32540
via45 32400 32400
rect metal4 36552 9000 36648 35408
promote34 36600 35360
promote34 22550 35360
rect metal3 22502 35312 36648 35408
rect metal4 22490 35360 22610 36000
rect metal4 37152 9000 37248 35588
promote34 37200 35540
promote34 23230 35540
rect metal3 23182 35492 37248 35588
rect metal4 23170 35540 23290 36000
rect metal4 37752 9000 37848 31540
via45 37800 31400
rect metal4 38352 9000 38448 32540
via45 38400 32400
rect metal4 42552 9000 42648 35768
promote34 42600 35720
promote34 26000 35720
rect metal3 25952 35672 42648 35768
rect metal4 25940 35720 26060 36000
rect metal4 43152 9000 43248 35948
promote34 43200 35900
promote34 26680 35900
rect metal3 26632 35852 43248 35948
rect metal4 26620 35900 26740 36000
rect metal4 43752 9000 43848 31540
via45 43800 31400
rect metal4 44352 9000 44448 32540
via45 44400 32400
rect metal5 -27000 31200 44800 31600
via45 -25500 31400
rect metal5 -27000 32200 44800 32600
via45 -24500 32400
rect metal5 -410 30300 42180 30700
promote34 -230 29500
rect metal4 -278 29500 -182 30500
via45 -230 30500
promote34 5770 29500
rect metal4 5722 29500 5818 30500
via45 5770 30500
promote34 11770 29500
rect metal4 11722 29500 11818 30500
via45 11770 30500
promote34 17770 29500
rect metal4 17722 29500 17818 30500
via45 17770 30500
promote34 23770 29500
rect metal4 23722 29500 23818 30500
via45 23770 30500
promote34 29770 29500
rect metal4 29722 29500 29818 30500
via45 29770 30500
promote34 35770 29500
rect metal4 35722 29500 35818 30500
via45 35770 30500
promote34 41770 29500
rect metal4 41722 29500 41818 30500
via45 41770 30500
rect metal5 -410 23300 42180 23700
promote34 -230 20650
rect metal4 -278 20650 -182 23500
via45 -230 23500
promote34 5770 20650
rect metal4 5722 20650 5818 23500
via45 5770 23500
promote34 11770 20650
rect metal4 11722 20650 11818 23500
via45 11770 23500
promote34 23770 20650
rect metal4 23722 20650 23818 23500
via45 23770 23500
promote34 29770 20650
rect metal4 29722 20650 29818 23500
via45 29770 23500
rect metal5 -410 15300 42180 15700
promote34 -230 13300
rect metal4 -278 13300 -182 15500
via45 -230 15500
promote34 5770 13300
rect metal4 5722 13300 5818 15500
via45 5770 15500
promote34 11770 13300
rect metal4 11722 13300 11818 15500
via45 11770 15500
promote34 17770 13300
rect metal4 17722 13300 17818 15500
via45 17770 15500
promote34 23770 13300
rect metal4 23722 13300 23818 15500
via45 23770 15500
promote34 29770 13300
rect metal4 29722 13300 29818 15500
via45 29770 15500
promote34 35770 13300
rect metal4 35722 13300 35818 15500
via45 35770 15500
promote34 41770 13300
rect metal4 41722 13300 41818 15500
via45 41770 15500
promote34 4000 12850
promote34 3600 13000
promote34 170 20995
promote34 10000 12850
promote34 9600 13000
promote34 6170 20995
promote34 16000 12850
promote34 15600 13000
promote34 12170 20995
promote34 22000 12850
promote34 21600 13000
promote34 18170 20995
promote34 28000 12850
promote34 27600 13000
promote34 24170 20995
promote34 34000 12850
promote34 33600 13000
promote34 30170 20995
promote34 40000 12850
promote34 39600 13000
promote34 36170 20995
promote34 46000 12850
promote34 45600 13000
promote34 42170 20995
rect metal4 -25548 31400 -25452 195300
via45 -25500 195300
rect metal5 -25680 195100 -14420 195500
pin VDD 1 -25500 195300
rect metal4 -24548 32400 -24452 196800
via45 -24500 196800
rect metal5 -24680 196600 -13820 197000
pin VSS 2 -24500 196800
rect metal4 -350 30420 -110 30580
pin PRECH 3 -230 30500
rect metal4 -350 23420 -110 23580
pin SCLK 4 -230 23500
rect metal4 -350 15420 -110 15580
pin WE 5 -230 15500
rect metal4 3880 12770 4120 12930
pin DIN0 6 4000 12850
rect metal4 9880 12770 10120 12930
pin DIN1 7 10000 12850
rect metal4 15880 12770 16120 12930
pin DIN2 8 16000 12850
rect metal4 21880 12770 22120 12930
pin DIN3 9 22000 12850
rect metal4 27880 12770 28120 12930
pin DIN4 10 28000 12850
rect metal4 33880 12770 34120 12930
pin DIN5 11 34000 12850
rect metal4 39880 12770 40120 12930
pin DIN6 12 40000 12850
rect metal4 45880 12770 46120 12930
pin DIN7 13 46000 12850
rect metal4 3480 12920 3720 13080
pin DIN_B0 14 3600 13000
rect metal4 9480 12920 9720 13080
pin DIN_B1 15 9600 13000
rect metal4 15480 12920 15720 13080
pin DIN_B2 16 15600 13000
rect metal4 21480 12920 21720 13080
pin DIN_B3 17 21600 13000
rect metal4 27480 12920 27720 13080
pin DIN_B4 18 27600 13000
rect metal4 33480 12920 33720 13080
pin DIN_B5 19 33600 13000
rect metal4 39480 12920 39720 13080
pin DIN_B6 20 39600 13000
rect metal4 45480 12920 45720 13080
pin DIN_B7 21 45600 13000
rect metal4 50 20915 290 21075
pin DOUT0 22 170 20995
rect metal4 6050 20915 6290 21075
pin DOUT1 23 6170 20995
rect metal4 12050 20915 12290 21075
pin DOUT2 24 12170 20995
rect metal4 18050 20915 18290 21075
pin DOUT3 25 18170 20995
rect metal4 24050 20915 24290 21075
pin DOUT4 26 24170 20995
rect metal4 30050 20915 30290 21075
pin DOUT5 27 30170 20995
rect metal4 36050 20915 36290 21075
pin DOUT6 28 36170 20995
rect metal4 42050 20915 42290 21075
pin DOUT7 29 42170 20995
rect metal4 -15520 35020 -15280 35180
pin ROW0 30 -15400 35100
rect metal4 -15520 40020 -15280 40180
pin ROW1 31 -15400 40100
rect metal4 -15520 45020 -15280 45180
pin ROW2 32 -15400 45100
rect metal4 -15520 50020 -15280 50180
pin ROW3 33 -15400 50100
rect metal4 -15520 55020 -15280 55180
pin ROW4 34 -15400 55100
rect metal4 -15520 60020 -15280 60180
pin ROW5 35 -15400 60100
rect metal4 -15520 65020 -15280 65180
pin ROW6 36 -15400 65100
rect metal4 -15520 70020 -15280 70180
pin ROW7 37 -15400 70100
rect metal4 -15520 75020 -15280 75180
pin ROW8 38 -15400 75100
rect metal4 -15520 80020 -15280 80180
pin ROW9 39 -15400 80100
rect metal4 -15520 85020 -15280 85180
pin ROW10 40 -15400 85100
rect metal4 -15520 90020 -15280 90180
pin ROW11 41 -15400 90100
rect metal4 -15520 95020 -15280 95180
pin ROW12 42 -15400 95100
rect metal4 -15520 100020 -15280 100180
pin ROW13 43 -15400 100100
rect metal4 -15520 105020 -15280 105180
pin ROW14 44 -15400 105100
rect metal4 -15520 110020 -15280 110180
pin ROW15 45 -15400 110100
rect metal4 -15520 115020 -15280 115180
pin ROW16 46 -15400 115100
rect metal4 -15520 120020 -15280 120180
pin ROW17 47 -15400 120100
rect metal4 -15520 125020 -15280 125180
pin ROW18 48 -15400 125100
rect metal4 -15520 130020 -15280 130180
pin ROW19 49 -15400 130100
rect metal4 -15520 135020 -15280 135180
pin ROW20 50 -15400 135100
rect metal4 -15520 140020 -15280 140180
pin ROW21 51 -15400 140100
rect metal4 -15520 145020 -15280 145180
pin ROW22 52 -15400 145100
rect metal4 -15520 150020 -15280 150180
pin ROW23 53 -15400 150100
rect metal4 -15520 155020 -15280 155180
pin ROW24 54 -15400 155100
rect metal4 -15520 160020 -15280 160180
pin ROW25 55 -15400 160100
rect metal4 -15520 165020 -15280 165180
pin ROW26 56 -15400 165100
rect metal4 -15520 170020 -15280 170180
pin ROW27 57 -15400 170100
rect metal4 -15520 175020 -15280 175180
pin ROW28 58 -15400 175100
rect metal4 -15520 180020 -15280 180180
pin ROW29 59 -15400 180100
rect metal4 -15520 185020 -15280 185180
pin ROW30 60 -15400 185100
rect metal4 -15520 190020 -15280 190180
pin ROW31 61 -15400 190100
proc vwire {layer x y0 y1 half} {
    rect $layer [expr {$x-$half}] [expr {min($y0,$y1)-$half}] [expr {$x+$half}] [expr {max($y0,$y1)+$half}]
}
proc hwire {layer x0 x1 y half} {
    rect $layer [expr {min($x0,$x1)-$half}] [expr {$y-$half}] [expr {max($x0,$x1)+$half}] [expr {$y+$half}]
}
proc mcon_at {x y} {
    rect metal1 [expr {$x-32}] [expr {$y-32}] [expr {$x+32}] [expr {$y+32}]
    box values [expr {$x-18}] [expr {$y-18}] [expr {$x+18}] [expr {$y+18}]
    contact mcon
}
proc eco_label {name layer x y} {
    box values [expr {$x-16}] [expr {$y-16}] [expr {$x+16}] [expr {$y+16}]
    label $name center $layer
}

getcell strongarm_tt_v0 child 0 0 parent 17738 25114
vwire metal2 18888 23020 23784 34
via23 18888 23020
promote34 18600 23020
hwire metal3 18888 18600 23020 48
eco_label ECO_BL3 metal2 18888 23784
vwire metal2 22888 23250 23784 34
via23 22888 23250
promote34 19200 23250
hwire metal3 22888 19200 23250 48
eco_label ECO_BLB3 metal2 22888 23784
hwire metal3 18048 18048 25904 48
hwire metal3 18048 18048 26094 48
promote34 18048 25904
vwire metal4 18048 25904 23500 48
via45 18048 23500
promote34 18048 26094
vwire metal4 18048 26094 31400 48
via45 18048 31400
promote34 20400 24764
hwire metal3 18048 20400 24764 48
eco_label ECO_SCLK3 metal4 18048 25904
eco_label ECO_VDD3 metal4 18048 26094
eco_label ECO_VSS3 metal4 20400 24764
promote34 18398 25714
vwire metal4 18398 25714 27710 48
promote34 18398 27710
eco_label ECO_SAB3 metal4 18398 25714
getcell sky130_fd_sc_hd__buf_1 child 0 0 parent 19230 27472
getcell sky130_fd_sc_hd__tapvpwrvgnd_1 child 0 0 parent 19506 27472
hwire locali 19120 19282 27710 22
mcon_at 19120 27710
hwire metal1 19024 19120 27710 30
via12 19024 27710
hwire metal2 19024 18892 27710 42
via23 18892 27710
hwire metal3 18892 18398 27710 48
hwire locali 19471 19471 27692 18
mcon_at 19471 27692
eco_label ECO_BUF_SAB3 metal1 19471 27692
hwire metal1 19530 19660 27472 34
hwire metal1 19530 19660 28016 34
via12 19660 27472
vwire metal2 19660 27332 27472 42
via23 19660 27332
hwire metal3 19660 20400 27332 48
via12 19660 28016
vwire metal2 19660 27905 28016 42
via23 19660 27905
hwire metal3 19660 18048 27905 48
promote34 18048 27905
promote34 20400 27332
promote34 23718 25524
vwire metal4 23718 25524 27710 48
promote34 23718 27710
eco_label ECO_SA3 metal4 23718 25524
getcell sky130_fd_sc_hd__buf_1 child 0 0 parent 22930 27472
getcell sky130_fd_sc_hd__tapvpwrvgnd_1 child 0 0 parent 23206 27472
hwire locali 22820 22982 27710 22
mcon_at 22820 27710
hwire metal1 22724 22820 27710 30
via12 22724 27710
hwire metal2 22724 22592 27710 42
via23 22592 27710
hwire metal3 22592 23718 27710 48
hwire locali 23171 23171 27692 18
mcon_at 23171 27692
eco_label ECO_BUF_SA3 metal1 23171 27692
hwire metal1 23230 23360 27472 34
hwire metal1 23230 23360 28016 34
via12 23360 27472
vwire metal2 23360 27332 27472 42
via23 23360 27332
hwire metal3 23360 20400 27332 48
via12 23360 28016
vwire metal2 23360 27905 28016 42
via23 23360 27905
hwire metal3 23360 18048 27905 48
promote34 18048 27905
promote34 20400 27332
vwire metal1 23171 27692 27607 38
via12 23171 27607
vwire metal2 23171 27507 27607 42
via23 23171 27507
hwire metal3 23171 17550 27507 48
promote34 17550 27507
vwire metal4 17550 20995 27507 48
promote34 17550 20995
hwire metal3 17550 18170 20995 48
getcell strongarm_tt_v0 child 0 0 parent 34258 25114
vwire metal2 35408 23020 23784 34
via23 35408 23020
promote34 36600 23020
hwire metal3 35408 36600 23020 48
eco_label ECO_BL6 metal2 35408 23784
vwire metal2 39408 23250 23784 34
via23 39408 23250
promote34 37200 23250
hwire metal3 39408 37200 23250 48
eco_label ECO_BLB6 metal2 39408 23784
hwire metal3 34568 34568 25904 48
hwire metal3 34568 34568 26094 48
promote34 34568 25904
vwire metal4 34568 25904 23500 48
via45 34568 23500
promote34 34568 26094
vwire metal4 34568 26094 31400 48
via45 34568 31400
promote34 38400 24764
hwire metal3 34568 38400 24764 48
eco_label ECO_SCLK6 metal4 34568 25904
eco_label ECO_VDD6 metal4 34568 26094
eco_label ECO_VSS6 metal4 38400 24764
promote34 34918 25714
vwire metal4 34918 25714 27710 48
promote34 34918 27710
eco_label ECO_SAB6 metal4 34918 25714
getcell sky130_fd_sc_hd__buf_1 child 0 0 parent 35750 27472
getcell sky130_fd_sc_hd__tapvpwrvgnd_1 child 0 0 parent 36026 27472
hwire locali 35640 35802 27710 22
mcon_at 35640 27710
hwire metal1 35544 35640 27710 30
via12 35544 27710
hwire metal2 35544 35412 27710 42
via23 35412 27710
hwire metal3 35412 34918 27710 48
hwire locali 35991 35991 27692 18
mcon_at 35991 27692
eco_label ECO_BUF_SAB6 metal1 35991 27692
hwire metal1 36050 36180 27472 34
hwire metal1 36050 36180 28016 34
via12 36180 27472
vwire metal2 36180 27332 27472 42
via23 36180 27332
hwire metal3 36180 38400 27332 48
via12 36180 28016
vwire metal2 36180 27905 28016 42
via23 36180 27905
hwire metal3 36180 34568 27905 48
promote34 34568 27905
promote34 38400 27332
promote34 40000 25524
vwire metal4 40000 25524 27710 48
promote34 40000 27710
eco_label ECO_SA6 metal4 40000 25524
getcell sky130_fd_sc_hd__buf_1 child 0 0 parent 39450 27472
getcell sky130_fd_sc_hd__tapvpwrvgnd_1 child 0 0 parent 39726 27472
hwire locali 39340 39502 27710 22
mcon_at 39340 27710
hwire metal1 39244 39340 27710 30
via12 39244 27710
hwire metal2 39244 39112 27710 42
via23 39112 27710
hwire metal3 39112 40000 27710 48
hwire locali 39691 39691 27692 18
mcon_at 39691 27692
eco_label ECO_BUF_SA6 metal1 39691 27692
hwire metal1 39750 39880 27472 34
hwire metal1 39750 39880 28016 34
via12 39880 27472
vwire metal2 39880 27332 27472 42
via23 39880 27332
hwire metal3 39880 38400 27332 48
via12 39880 28016
vwire metal2 39880 27905 28016 42
via23 39880 27905
hwire metal3 39880 34568 27905 48
promote34 34568 27905
promote34 38400 27332
vwire metal1 39691 27692 27607 38
via12 39691 27607
vwire metal2 39691 27507 27607 42
via23 39691 27507
hwire metal3 39691 35550 27507 48
promote34 35550 27507
vwire metal4 35550 20995 27507 48
promote34 35550 20995
hwire metal3 35550 36170 20995 48
getcell strongarm_tt_v0 child 0 0 parent 40258 25114
vwire metal2 41408 23020 23784 34
via23 41408 23020
promote34 42600 23020
hwire metal3 41408 42600 23020 48
eco_label ECO_BL7 metal2 41408 23784
vwire metal2 45408 23250 23784 34
via23 45408 23250
promote34 43200 23250
hwire metal3 45408 43200 23250 48
eco_label ECO_BLB7 metal2 45408 23784
hwire metal3 40568 41110 25904 48
hwire metal3 40568 41110 26094 48
promote34 41110 25904
vwire metal4 41110 25904 23500 48
via45 41110 23500
promote34 41110 26094
vwire metal4 41110 26094 31400 48
via45 41110 31400
promote34 44400 24764
hwire metal3 40568 44400 24764 48
eco_label ECO_SCLK7 metal4 41110 25904
eco_label ECO_VDD7 metal4 41110 26094
eco_label ECO_VSS7 metal4 44400 24764
promote34 40918 25714
vwire metal4 40918 25714 27710 48
promote34 40918 27710
eco_label ECO_SAB7 metal4 40918 25714
getcell sky130_fd_sc_hd__buf_1 child 0 0 parent 41750 27472
getcell sky130_fd_sc_hd__tapvpwrvgnd_1 child 0 0 parent 42026 27472
hwire locali 41640 41802 27710 22
mcon_at 41640 27710
hwire metal1 41544 41640 27710 30
via12 41544 27710
hwire metal2 41544 41412 27710 42
via23 41412 27710
hwire metal3 41412 40918 27710 48
hwire locali 41991 41991 27692 18
mcon_at 41991 27692
eco_label ECO_BUF_SAB7 metal1 41991 27692
hwire metal1 42050 42180 27472 34
hwire metal1 42050 42180 28016 34
via12 42180 27472
vwire metal2 42180 27332 27472 42
via23 42180 27332
hwire metal3 42180 44400 27332 48
via12 42180 28016
vwire metal2 42180 27905 28016 42
via23 42180 27905
hwire metal3 42180 41110 27905 48
promote34 41110 27905
promote34 44400 27332
promote34 46238 25524
vwire metal4 46238 25524 27710 48
promote34 46238 27710
eco_label ECO_SA7 metal4 46238 25524
getcell sky130_fd_sc_hd__buf_1 child 0 0 parent 45450 27472
getcell sky130_fd_sc_hd__tapvpwrvgnd_1 child 0 0 parent 45726 27472
hwire locali 45340 45502 27710 22
mcon_at 45340 27710
hwire metal1 45244 45340 27710 30
via12 45244 27710
hwire metal2 45244 45112 27710 42
via23 45112 27710
hwire metal3 45112 46238 27710 48
hwire locali 45691 45691 27692 18
mcon_at 45691 27692
eco_label ECO_BUF_SA7 metal1 45691 27692
hwire metal1 45750 45880 27472 34
hwire metal1 45750 45880 28016 34
via12 45880 27472
vwire metal2 45880 27332 27472 42
via23 45880 27332
hwire metal3 45880 44400 27332 48
via12 45880 28016
vwire metal2 45880 27905 28016 42
via23 45880 27905
hwire metal3 45880 41110 27905 48
promote34 41110 27905
promote34 44400 27332
vwire metal1 45691 27692 27607 38
via12 45691 27607
vwire metal2 45691 27507 27607 42
via23 45691 27507
hwire metal3 45691 41550 27507 48
promote34 41550 27507
vwire metal4 41550 20995 27507 48
promote34 41550 20995
hwire metal3 41550 42170 20995 48

save fabric_32x8_external_rows
select top cell
expand
flatten fabric_32x8_external_rows_flat
load fabric_32x8_external_rows_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save fabric_32x8_external_rows_flat
load fabric_32x8_external_rows
gds write fabric_32x8_external_rows.gds
load fabric_32x8_external_rows_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
