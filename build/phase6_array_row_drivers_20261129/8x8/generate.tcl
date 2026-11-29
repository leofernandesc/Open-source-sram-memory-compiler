snap internal
path search +.
load array_8x8_wl_drivers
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
getcell wl_driver child 0 0 parent -6800 4600
getcell bitcell_6t_abut child 0 0 parent 0 7800
getcell bitcell_6t_abut child 0 0 parent 3450 7800
getcell bitcell_6t_abut child 0 0 parent 6900 7800
getcell bitcell_6t_abut child 0 0 parent 10350 7800
getcell bitcell_6t_abut child 0 0 parent 13800 7800
getcell bitcell_6t_abut child 0 0 parent 17250 7800
getcell bitcell_6t_abut child 0 0 parent 20700 7800
getcell bitcell_6t_abut child 0 0 parent 24150 7800
getcell wl_driver child 0 0 parent -6800 9600
getcell bitcell_6t_abut child 0 0 parent 0 10600
getcell bitcell_6t_abut child 0 0 parent 3450 10600
getcell bitcell_6t_abut child 0 0 parent 6900 10600
getcell bitcell_6t_abut child 0 0 parent 10350 10600
getcell bitcell_6t_abut child 0 0 parent 13800 10600
getcell bitcell_6t_abut child 0 0 parent 17250 10600
getcell bitcell_6t_abut child 0 0 parent 20700 10600
getcell bitcell_6t_abut child 0 0 parent 24150 10600
getcell wl_driver child 0 0 parent -6800 14600
getcell bitcell_6t_abut child 0 0 parent 0 13400
getcell bitcell_6t_abut child 0 0 parent 3450 13400
getcell bitcell_6t_abut child 0 0 parent 6900 13400
getcell bitcell_6t_abut child 0 0 parent 10350 13400
getcell bitcell_6t_abut child 0 0 parent 13800 13400
getcell bitcell_6t_abut child 0 0 parent 17250 13400
getcell bitcell_6t_abut child 0 0 parent 20700 13400
getcell bitcell_6t_abut child 0 0 parent 24150 13400
getcell wl_driver child 0 0 parent -6800 19600
getcell bitcell_6t_abut child 0 0 parent 0 16200
getcell bitcell_6t_abut child 0 0 parent 3450 16200
getcell bitcell_6t_abut child 0 0 parent 6900 16200
getcell bitcell_6t_abut child 0 0 parent 10350 16200
getcell bitcell_6t_abut child 0 0 parent 13800 16200
getcell bitcell_6t_abut child 0 0 parent 17250 16200
getcell bitcell_6t_abut child 0 0 parent 20700 16200
getcell bitcell_6t_abut child 0 0 parent 24150 16200
getcell wl_driver child 0 0 parent -6800 24600
getcell bitcell_6t_abut child 0 0 parent 0 19000
getcell bitcell_6t_abut child 0 0 parent 3450 19000
getcell bitcell_6t_abut child 0 0 parent 6900 19000
getcell bitcell_6t_abut child 0 0 parent 10350 19000
getcell bitcell_6t_abut child 0 0 parent 13800 19000
getcell bitcell_6t_abut child 0 0 parent 17250 19000
getcell bitcell_6t_abut child 0 0 parent 20700 19000
getcell bitcell_6t_abut child 0 0 parent 24150 19000
getcell wl_driver child 0 0 parent -6800 29600
getcell bitcell_6t_abut child 0 0 parent 0 21800
getcell bitcell_6t_abut child 0 0 parent 3450 21800
getcell bitcell_6t_abut child 0 0 parent 6900 21800
getcell bitcell_6t_abut child 0 0 parent 10350 21800
getcell bitcell_6t_abut child 0 0 parent 13800 21800
getcell bitcell_6t_abut child 0 0 parent 17250 21800
getcell bitcell_6t_abut child 0 0 parent 20700 21800
getcell bitcell_6t_abut child 0 0 parent 24150 21800
getcell wl_driver child 0 0 parent -6800 34600
getcell bitcell_6t_abut child 0 0 parent 0 24600
getcell bitcell_6t_abut child 0 0 parent 3450 24600
getcell bitcell_6t_abut child 0 0 parent 6900 24600
getcell bitcell_6t_abut child 0 0 parent 10350 24600
getcell bitcell_6t_abut child 0 0 parent 13800 24600
getcell bitcell_6t_abut child 0 0 parent 17250 24600
getcell bitcell_6t_abut child 0 0 parent 20700 24600
getcell bitcell_6t_abut child 0 0 parent 24150 24600
getcell wl_driver child 0 0 parent -6800 39600
promote34 -7030 2400
rect metal4 -7078 2400 -6982 5800
via45 -7030 5800
rect metal5 -7210 5600 -3020 6000
via45 -3200 5800
rect metal4 -3248 5450 -3152 5800
promote34 -3200 5450
rect metal3 -3248 5402 100 5498
promote34 -5800 4100
promote34 -7030 7400
rect metal4 -7078 7400 -6982 10800
via45 -7030 10800
rect metal5 -7210 10600 -2620 11000
via45 -2800 10800
rect metal4 -2848 8250 -2752 10800
promote34 -2800 8250
rect metal3 -2848 8202 100 8298
promote34 -5800 9100
promote34 -7030 12400
rect metal4 -7078 12400 -6982 15800
via45 -7030 15800
rect metal5 -7210 15600 -2220 16000
via45 -2400 15800
rect metal4 -2448 11050 -2352 15800
promote34 -2400 11050
rect metal3 -2448 11002 100 11098
promote34 -5800 14100
promote34 -7030 17400
rect metal4 -7078 17400 -6982 20800
via45 -7030 20800
rect metal5 -7210 20600 -1820 21000
via45 -2000 20800
rect metal4 -2048 13850 -1952 20800
promote34 -2000 13850
rect metal3 -2048 13802 100 13898
promote34 -5800 19100
promote34 -7030 22400
rect metal4 -7078 22400 -6982 25800
via45 -7030 25800
rect metal5 -7210 25600 -1420 26000
via45 -1600 25800
rect metal4 -1648 16650 -1552 25800
promote34 -1600 16650
rect metal3 -1648 16602 100 16698
promote34 -5800 24100
promote34 -7030 27400
rect metal4 -7078 27400 -6982 30800
via45 -7030 30800
rect metal5 -7210 30600 -1020 31000
via45 -1200 30800
rect metal4 -1248 19450 -1152 30800
promote34 -1200 19450
rect metal3 -1248 19402 100 19498
promote34 -5800 29100
promote34 -7030 32400
rect metal4 -7078 32400 -6982 35800
via45 -7030 35800
rect metal5 -7210 35600 -620 36000
via45 -800 35800
rect metal4 -848 22250 -752 35800
promote34 -800 22250
rect metal3 -848 22202 100 22298
promote34 -5800 34100
promote34 -7030 37400
rect metal4 -7078 37400 -6982 40800
via45 -7030 40800
rect metal5 -7210 40600 -220 41000
via45 -400 40800
rect metal4 -448 25050 -352 40800
promote34 -400 25050
rect metal3 -448 25002 100 25098
promote34 -5800 39100
rect metal4 -5048 4252 -4952 44440
promote34 -5000 4300
promote34 -5000 9300
promote34 -5000 14300
promote34 -5000 19300
promote34 -5000 24300
promote34 -5000 29300
promote34 -5000 34300
promote34 -5000 39300
via45 -5000 44300
rect metal4 2890 27400 3010 28260
rect metal4 1440 28140 3010 28260
rect metal4 1440 28200 1560 44300
via45 1500 44300
rect metal5 -5180 44100 1680 44500
rect metal4 -4448 952 -4352 45940
promote34 -4400 1000
promote34 -4400 6000
promote34 -4400 11000
promote34 -4400 16000
promote34 -4400 21000
promote34 -4400 26000
promote34 -4400 31000
promote34 -4400 36000
via45 -4400 45800
rect metal4 3090 27400 3210 28860
rect metal4 3090 28740 4060 28860
rect metal4 3940 28800 4060 45800
via45 4000 45800
rect metal5 -4580 45600 4180 46000
rect metal4 -5010 44290 -4990 44310
box values -5010 44290 -4990 44310
label VDD center metal4
port make 0 n
rect metal4 -4410 45790 -4390 45810
box values -4410 45790 -4390 45810
label VSS center metal4
port make 1 n
rect metal4 -5810 4090 -5790 4110
box values -5810 4090 -5790 4110
label ROW0 center metal4
port make 2 n
rect metal4 -5810 9090 -5790 9110
box values -5810 9090 -5790 9110
label ROW1 center metal4
port make 3 n
rect metal4 -5810 14090 -5790 14110
box values -5810 14090 -5790 14110
label ROW2 center metal4
port make 4 n
rect metal4 -5810 19090 -5790 19110
box values -5810 19090 -5790 19110
label ROW3 center metal4
port make 5 n
rect metal4 -5810 24090 -5790 24110
box values -5810 24090 -5790 24110
label ROW4 center metal4
port make 6 n
rect metal4 -5810 29090 -5790 29110
box values -5810 29090 -5790 29110
label ROW5 center metal4
port make 7 n
rect metal4 -5810 34090 -5790 34110
box values -5810 34090 -5790 34110
label ROW6 center metal4
port make 8 n
rect metal4 -5810 39090 -5790 39110
box values -5810 39090 -5790 39110
label ROW7 center metal4
port make 9 n
rect metal4 1840 5090 1860 5110
box values 1840 5090 1860 5110
label BL0 center metal4
port make 10 n
rect metal4 2520 5090 2540 5110
box values 2520 5090 2540 5110
label BLB0 center metal4
port make 11 n
rect metal4 5290 5090 5310 5110
box values 5290 5090 5310 5110
label BL1 center metal4
port make 12 n
rect metal4 5970 5090 5990 5110
box values 5970 5090 5990 5110
label BLB1 center metal4
port make 13 n
rect metal4 8740 5090 8760 5110
box values 8740 5090 8760 5110
label BL2 center metal4
port make 14 n
rect metal4 9420 5090 9440 5110
box values 9420 5090 9440 5110
label BLB2 center metal4
port make 15 n
rect metal4 12190 5090 12210 5110
box values 12190 5090 12210 5110
label BL3 center metal4
port make 16 n
rect metal4 12870 5090 12890 5110
box values 12870 5090 12890 5110
label BLB3 center metal4
port make 17 n
rect metal4 15640 5090 15660 5110
box values 15640 5090 15660 5110
label BL4 center metal4
port make 18 n
rect metal4 16320 5090 16340 5110
box values 16320 5090 16340 5110
label BLB4 center metal4
port make 19 n
rect metal4 19090 5090 19110 5110
box values 19090 5090 19110 5110
label BL5 center metal4
port make 20 n
rect metal4 19770 5090 19790 5110
box values 19770 5090 19790 5110
label BLB5 center metal4
port make 21 n
rect metal4 22540 5090 22560 5110
box values 22540 5090 22560 5110
label BL6 center metal4
port make 22 n
rect metal4 23220 5090 23240 5110
box values 23220 5090 23240 5110
label BLB6 center metal4
port make 23 n
rect metal4 25990 5090 26010 5110
box values 25990 5090 26010 5110
label BL7 center metal4
port make 24 n
rect metal4 26670 5090 26690 5110
box values 26670 5090 26690 5110
label BLB7 center metal4
port make 25 n

save array_8x8_wl_drivers
select top cell
expand
flatten array_8x8_wl_drivers_flat
load array_8x8_wl_drivers_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save array_8x8_wl_drivers_flat
load array_8x8_wl_drivers
gds write array_8x8_wl_drivers.gds
load array_8x8_wl_drivers_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
