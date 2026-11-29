snap internal
path search +.
load array_16x8_wl_drivers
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
getcell wl_driver child 0 0 parent -10000 4600
getcell bitcell_6t_abut child 0 0 parent 0 7800
getcell bitcell_6t_abut child 0 0 parent 3450 7800
getcell bitcell_6t_abut child 0 0 parent 6900 7800
getcell bitcell_6t_abut child 0 0 parent 10350 7800
getcell bitcell_6t_abut child 0 0 parent 13800 7800
getcell bitcell_6t_abut child 0 0 parent 17250 7800
getcell bitcell_6t_abut child 0 0 parent 20700 7800
getcell bitcell_6t_abut child 0 0 parent 24150 7800
getcell wl_driver child 0 0 parent -10000 9600
getcell bitcell_6t_abut child 0 0 parent 0 10600
getcell bitcell_6t_abut child 0 0 parent 3450 10600
getcell bitcell_6t_abut child 0 0 parent 6900 10600
getcell bitcell_6t_abut child 0 0 parent 10350 10600
getcell bitcell_6t_abut child 0 0 parent 13800 10600
getcell bitcell_6t_abut child 0 0 parent 17250 10600
getcell bitcell_6t_abut child 0 0 parent 20700 10600
getcell bitcell_6t_abut child 0 0 parent 24150 10600
getcell wl_driver child 0 0 parent -10000 14600
getcell bitcell_6t_abut child 0 0 parent 0 13400
getcell bitcell_6t_abut child 0 0 parent 3450 13400
getcell bitcell_6t_abut child 0 0 parent 6900 13400
getcell bitcell_6t_abut child 0 0 parent 10350 13400
getcell bitcell_6t_abut child 0 0 parent 13800 13400
getcell bitcell_6t_abut child 0 0 parent 17250 13400
getcell bitcell_6t_abut child 0 0 parent 20700 13400
getcell bitcell_6t_abut child 0 0 parent 24150 13400
getcell wl_driver child 0 0 parent -10000 19600
getcell bitcell_6t_abut child 0 0 parent 0 16200
getcell bitcell_6t_abut child 0 0 parent 3450 16200
getcell bitcell_6t_abut child 0 0 parent 6900 16200
getcell bitcell_6t_abut child 0 0 parent 10350 16200
getcell bitcell_6t_abut child 0 0 parent 13800 16200
getcell bitcell_6t_abut child 0 0 parent 17250 16200
getcell bitcell_6t_abut child 0 0 parent 20700 16200
getcell bitcell_6t_abut child 0 0 parent 24150 16200
getcell wl_driver child 0 0 parent -10000 24600
getcell bitcell_6t_abut child 0 0 parent 0 19000
getcell bitcell_6t_abut child 0 0 parent 3450 19000
getcell bitcell_6t_abut child 0 0 parent 6900 19000
getcell bitcell_6t_abut child 0 0 parent 10350 19000
getcell bitcell_6t_abut child 0 0 parent 13800 19000
getcell bitcell_6t_abut child 0 0 parent 17250 19000
getcell bitcell_6t_abut child 0 0 parent 20700 19000
getcell bitcell_6t_abut child 0 0 parent 24150 19000
getcell wl_driver child 0 0 parent -10000 29600
getcell bitcell_6t_abut child 0 0 parent 0 21800
getcell bitcell_6t_abut child 0 0 parent 3450 21800
getcell bitcell_6t_abut child 0 0 parent 6900 21800
getcell bitcell_6t_abut child 0 0 parent 10350 21800
getcell bitcell_6t_abut child 0 0 parent 13800 21800
getcell bitcell_6t_abut child 0 0 parent 17250 21800
getcell bitcell_6t_abut child 0 0 parent 20700 21800
getcell bitcell_6t_abut child 0 0 parent 24150 21800
getcell wl_driver child 0 0 parent -10000 34600
getcell bitcell_6t_abut child 0 0 parent 0 24600
getcell bitcell_6t_abut child 0 0 parent 3450 24600
getcell bitcell_6t_abut child 0 0 parent 6900 24600
getcell bitcell_6t_abut child 0 0 parent 10350 24600
getcell bitcell_6t_abut child 0 0 parent 13800 24600
getcell bitcell_6t_abut child 0 0 parent 17250 24600
getcell bitcell_6t_abut child 0 0 parent 20700 24600
getcell bitcell_6t_abut child 0 0 parent 24150 24600
getcell wl_driver child 0 0 parent -10000 39600
getcell bitcell_6t_abut child 0 0 parent 0 27400
getcell bitcell_6t_abut child 0 0 parent 3450 27400
getcell bitcell_6t_abut child 0 0 parent 6900 27400
getcell bitcell_6t_abut child 0 0 parent 10350 27400
getcell bitcell_6t_abut child 0 0 parent 13800 27400
getcell bitcell_6t_abut child 0 0 parent 17250 27400
getcell bitcell_6t_abut child 0 0 parent 20700 27400
getcell bitcell_6t_abut child 0 0 parent 24150 27400
getcell wl_driver child 0 0 parent -10000 44600
getcell bitcell_6t_abut child 0 0 parent 0 30200
getcell bitcell_6t_abut child 0 0 parent 3450 30200
getcell bitcell_6t_abut child 0 0 parent 6900 30200
getcell bitcell_6t_abut child 0 0 parent 10350 30200
getcell bitcell_6t_abut child 0 0 parent 13800 30200
getcell bitcell_6t_abut child 0 0 parent 17250 30200
getcell bitcell_6t_abut child 0 0 parent 20700 30200
getcell bitcell_6t_abut child 0 0 parent 24150 30200
getcell wl_driver child 0 0 parent -10000 49600
getcell bitcell_6t_abut child 0 0 parent 0 33000
getcell bitcell_6t_abut child 0 0 parent 3450 33000
getcell bitcell_6t_abut child 0 0 parent 6900 33000
getcell bitcell_6t_abut child 0 0 parent 10350 33000
getcell bitcell_6t_abut child 0 0 parent 13800 33000
getcell bitcell_6t_abut child 0 0 parent 17250 33000
getcell bitcell_6t_abut child 0 0 parent 20700 33000
getcell bitcell_6t_abut child 0 0 parent 24150 33000
getcell wl_driver child 0 0 parent -10000 54600
getcell bitcell_6t_abut child 0 0 parent 0 35800
getcell bitcell_6t_abut child 0 0 parent 3450 35800
getcell bitcell_6t_abut child 0 0 parent 6900 35800
getcell bitcell_6t_abut child 0 0 parent 10350 35800
getcell bitcell_6t_abut child 0 0 parent 13800 35800
getcell bitcell_6t_abut child 0 0 parent 17250 35800
getcell bitcell_6t_abut child 0 0 parent 20700 35800
getcell bitcell_6t_abut child 0 0 parent 24150 35800
getcell wl_driver child 0 0 parent -10000 59600
getcell bitcell_6t_abut child 0 0 parent 0 38600
getcell bitcell_6t_abut child 0 0 parent 3450 38600
getcell bitcell_6t_abut child 0 0 parent 6900 38600
getcell bitcell_6t_abut child 0 0 parent 10350 38600
getcell bitcell_6t_abut child 0 0 parent 13800 38600
getcell bitcell_6t_abut child 0 0 parent 17250 38600
getcell bitcell_6t_abut child 0 0 parent 20700 38600
getcell bitcell_6t_abut child 0 0 parent 24150 38600
getcell wl_driver child 0 0 parent -10000 64600
getcell bitcell_6t_abut child 0 0 parent 0 41400
getcell bitcell_6t_abut child 0 0 parent 3450 41400
getcell bitcell_6t_abut child 0 0 parent 6900 41400
getcell bitcell_6t_abut child 0 0 parent 10350 41400
getcell bitcell_6t_abut child 0 0 parent 13800 41400
getcell bitcell_6t_abut child 0 0 parent 17250 41400
getcell bitcell_6t_abut child 0 0 parent 20700 41400
getcell bitcell_6t_abut child 0 0 parent 24150 41400
getcell wl_driver child 0 0 parent -10000 69600
getcell bitcell_6t_abut child 0 0 parent 0 44200
getcell bitcell_6t_abut child 0 0 parent 3450 44200
getcell bitcell_6t_abut child 0 0 parent 6900 44200
getcell bitcell_6t_abut child 0 0 parent 10350 44200
getcell bitcell_6t_abut child 0 0 parent 13800 44200
getcell bitcell_6t_abut child 0 0 parent 17250 44200
getcell bitcell_6t_abut child 0 0 parent 20700 44200
getcell bitcell_6t_abut child 0 0 parent 24150 44200
getcell wl_driver child 0 0 parent -10000 74600
getcell bitcell_6t_abut child 0 0 parent 0 47000
getcell bitcell_6t_abut child 0 0 parent 3450 47000
getcell bitcell_6t_abut child 0 0 parent 6900 47000
getcell bitcell_6t_abut child 0 0 parent 10350 47000
getcell bitcell_6t_abut child 0 0 parent 13800 47000
getcell bitcell_6t_abut child 0 0 parent 17250 47000
getcell bitcell_6t_abut child 0 0 parent 20700 47000
getcell bitcell_6t_abut child 0 0 parent 24150 47000
getcell wl_driver child 0 0 parent -10000 79600
promote34 -10230 2400
rect metal4 -10278 2400 -10182 5800
via45 -10230 5800
rect metal5 -10410 5600 -6220 6000
via45 -6400 5800
rect metal4 -6448 5450 -6352 5800
promote34 -6400 5450
rect metal3 -6448 5402 100 5498
promote34 -9000 4100
promote34 -10230 7400
rect metal4 -10278 7400 -10182 10800
via45 -10230 10800
rect metal5 -10410 10600 -5820 11000
via45 -6000 10800
rect metal4 -6048 8250 -5952 10800
promote34 -6000 8250
rect metal3 -6048 8202 100 8298
promote34 -9000 9100
promote34 -10230 12400
rect metal4 -10278 12400 -10182 15800
via45 -10230 15800
rect metal5 -10410 15600 -5420 16000
via45 -5600 15800
rect metal4 -5648 11050 -5552 15800
promote34 -5600 11050
rect metal3 -5648 11002 100 11098
promote34 -9000 14100
promote34 -10230 17400
rect metal4 -10278 17400 -10182 20800
via45 -10230 20800
rect metal5 -10410 20600 -5020 21000
via45 -5200 20800
rect metal4 -5248 13850 -5152 20800
promote34 -5200 13850
rect metal3 -5248 13802 100 13898
promote34 -9000 19100
promote34 -10230 22400
rect metal4 -10278 22400 -10182 25800
via45 -10230 25800
rect metal5 -10410 25600 -4620 26000
via45 -4800 25800
rect metal4 -4848 16650 -4752 25800
promote34 -4800 16650
rect metal3 -4848 16602 100 16698
promote34 -9000 24100
promote34 -10230 27400
rect metal4 -10278 27400 -10182 30800
via45 -10230 30800
rect metal5 -10410 30600 -4220 31000
via45 -4400 30800
rect metal4 -4448 19450 -4352 30800
promote34 -4400 19450
rect metal3 -4448 19402 100 19498
promote34 -9000 29100
promote34 -10230 32400
rect metal4 -10278 32400 -10182 35800
via45 -10230 35800
rect metal5 -10410 35600 -3820 36000
via45 -4000 35800
rect metal4 -4048 22250 -3952 35800
promote34 -4000 22250
rect metal3 -4048 22202 100 22298
promote34 -9000 34100
promote34 -10230 37400
rect metal4 -10278 37400 -10182 40800
via45 -10230 40800
rect metal5 -10410 40600 -3420 41000
via45 -3600 40800
rect metal4 -3648 25050 -3552 40800
promote34 -3600 25050
rect metal3 -3648 25002 100 25098
promote34 -9000 39100
promote34 -10230 42400
rect metal4 -10278 42400 -10182 45800
via45 -10230 45800
rect metal5 -10410 45600 -3020 46000
via45 -3200 45800
rect metal4 -3248 27850 -3152 45800
promote34 -3200 27850
rect metal3 -3248 27802 100 27898
promote34 -9000 44100
promote34 -10230 47400
rect metal4 -10278 47400 -10182 50800
via45 -10230 50800
rect metal5 -10410 50600 -2620 51000
via45 -2800 50800
rect metal4 -2848 30650 -2752 50800
promote34 -2800 30650
rect metal3 -2848 30602 100 30698
promote34 -9000 49100
promote34 -10230 52400
rect metal4 -10278 52400 -10182 55800
via45 -10230 55800
rect metal5 -10410 55600 -2220 56000
via45 -2400 55800
rect metal4 -2448 33450 -2352 55800
promote34 -2400 33450
rect metal3 -2448 33402 100 33498
promote34 -9000 54100
promote34 -10230 57400
rect metal4 -10278 57400 -10182 60800
via45 -10230 60800
rect metal5 -10410 60600 -1820 61000
via45 -2000 60800
rect metal4 -2048 36250 -1952 60800
promote34 -2000 36250
rect metal3 -2048 36202 100 36298
promote34 -9000 59100
promote34 -10230 62400
rect metal4 -10278 62400 -10182 65800
via45 -10230 65800
rect metal5 -10410 65600 -1420 66000
via45 -1600 65800
rect metal4 -1648 39050 -1552 65800
promote34 -1600 39050
rect metal3 -1648 39002 100 39098
promote34 -9000 64100
promote34 -10230 67400
rect metal4 -10278 67400 -10182 70800
via45 -10230 70800
rect metal5 -10410 70600 -1020 71000
via45 -1200 70800
rect metal4 -1248 41850 -1152 70800
promote34 -1200 41850
rect metal3 -1248 41802 100 41898
promote34 -9000 69100
promote34 -10230 72400
rect metal4 -10278 72400 -10182 75800
via45 -10230 75800
rect metal5 -10410 75600 -620 76000
via45 -800 75800
rect metal4 -848 44650 -752 75800
promote34 -800 44650
rect metal3 -848 44602 100 44698
promote34 -9000 74100
promote34 -10230 77400
rect metal4 -10278 77400 -10182 80800
via45 -10230 80800
rect metal5 -10410 80600 -220 81000
via45 -400 80800
rect metal4 -448 47450 -352 80800
promote34 -400 47450
rect metal3 -448 47402 100 47498
promote34 -9000 79100
rect metal4 -8248 4252 -8152 84440
promote34 -8200 4300
promote34 -8200 9300
promote34 -8200 14300
promote34 -8200 19300
promote34 -8200 24300
promote34 -8200 29300
promote34 -8200 34300
promote34 -8200 39300
promote34 -8200 44300
promote34 -8200 49300
promote34 -8200 54300
promote34 -8200 59300
promote34 -8200 64300
promote34 -8200 69300
promote34 -8200 74300
promote34 -8200 79300
via45 -8200 84300
rect metal4 2890 49800 3010 50660
rect metal4 1440 50540 3010 50660
rect metal4 1440 50600 1560 84300
via45 1500 84300
rect metal5 -8380 84100 1680 84500
rect metal4 -7648 952 -7552 85940
promote34 -7600 1000
promote34 -7600 6000
promote34 -7600 11000
promote34 -7600 16000
promote34 -7600 21000
promote34 -7600 26000
promote34 -7600 31000
promote34 -7600 36000
promote34 -7600 41000
promote34 -7600 46000
promote34 -7600 51000
promote34 -7600 56000
promote34 -7600 61000
promote34 -7600 66000
promote34 -7600 71000
promote34 -7600 76000
via45 -7600 85800
rect metal4 3090 49800 3210 51260
rect metal4 3090 51140 4060 51260
rect metal4 3940 51200 4060 85800
via45 4000 85800
rect metal5 -7780 85600 4180 86000
rect metal4 -8210 84290 -8190 84310
box values -8210 84290 -8190 84310
label VDD center metal4
port make 0 n
rect metal4 -7610 85790 -7590 85810
box values -7610 85790 -7590 85810
label VSS center metal4
port make 1 n
rect metal4 -9010 4090 -8990 4110
box values -9010 4090 -8990 4110
label ROW0 center metal4
port make 2 n
rect metal4 -9010 9090 -8990 9110
box values -9010 9090 -8990 9110
label ROW1 center metal4
port make 3 n
rect metal4 -9010 14090 -8990 14110
box values -9010 14090 -8990 14110
label ROW2 center metal4
port make 4 n
rect metal4 -9010 19090 -8990 19110
box values -9010 19090 -8990 19110
label ROW3 center metal4
port make 5 n
rect metal4 -9010 24090 -8990 24110
box values -9010 24090 -8990 24110
label ROW4 center metal4
port make 6 n
rect metal4 -9010 29090 -8990 29110
box values -9010 29090 -8990 29110
label ROW5 center metal4
port make 7 n
rect metal4 -9010 34090 -8990 34110
box values -9010 34090 -8990 34110
label ROW6 center metal4
port make 8 n
rect metal4 -9010 39090 -8990 39110
box values -9010 39090 -8990 39110
label ROW7 center metal4
port make 9 n
rect metal4 -9010 44090 -8990 44110
box values -9010 44090 -8990 44110
label ROW8 center metal4
port make 10 n
rect metal4 -9010 49090 -8990 49110
box values -9010 49090 -8990 49110
label ROW9 center metal4
port make 11 n
rect metal4 -9010 54090 -8990 54110
box values -9010 54090 -8990 54110
label ROW10 center metal4
port make 12 n
rect metal4 -9010 59090 -8990 59110
box values -9010 59090 -8990 59110
label ROW11 center metal4
port make 13 n
rect metal4 -9010 64090 -8990 64110
box values -9010 64090 -8990 64110
label ROW12 center metal4
port make 14 n
rect metal4 -9010 69090 -8990 69110
box values -9010 69090 -8990 69110
label ROW13 center metal4
port make 15 n
rect metal4 -9010 74090 -8990 74110
box values -9010 74090 -8990 74110
label ROW14 center metal4
port make 16 n
rect metal4 -9010 79090 -8990 79110
box values -9010 79090 -8990 79110
label ROW15 center metal4
port make 17 n
rect metal4 1840 5090 1860 5110
box values 1840 5090 1860 5110
label BL0 center metal4
port make 18 n
rect metal4 2520 5090 2540 5110
box values 2520 5090 2540 5110
label BLB0 center metal4
port make 19 n
rect metal4 5290 5090 5310 5110
box values 5290 5090 5310 5110
label BL1 center metal4
port make 20 n
rect metal4 5970 5090 5990 5110
box values 5970 5090 5990 5110
label BLB1 center metal4
port make 21 n
rect metal4 8740 5090 8760 5110
box values 8740 5090 8760 5110
label BL2 center metal4
port make 22 n
rect metal4 9420 5090 9440 5110
box values 9420 5090 9440 5110
label BLB2 center metal4
port make 23 n
rect metal4 12190 5090 12210 5110
box values 12190 5090 12210 5110
label BL3 center metal4
port make 24 n
rect metal4 12870 5090 12890 5110
box values 12870 5090 12890 5110
label BLB3 center metal4
port make 25 n
rect metal4 15640 5090 15660 5110
box values 15640 5090 15660 5110
label BL4 center metal4
port make 26 n
rect metal4 16320 5090 16340 5110
box values 16320 5090 16340 5110
label BLB4 center metal4
port make 27 n
rect metal4 19090 5090 19110 5110
box values 19090 5090 19110 5110
label BL5 center metal4
port make 28 n
rect metal4 19770 5090 19790 5110
box values 19770 5090 19790 5110
label BLB5 center metal4
port make 29 n
rect metal4 22540 5090 22560 5110
box values 22540 5090 22560 5110
label BL6 center metal4
port make 30 n
rect metal4 23220 5090 23240 5110
box values 23220 5090 23240 5110
label BLB6 center metal4
port make 31 n
rect metal4 25990 5090 26010 5110
box values 25990 5090 26010 5110
label BL7 center metal4
port make 32 n
rect metal4 26670 5090 26690 5110
box values 26670 5090 26690 5110
label BLB7 center metal4
port make 33 n

save array_16x8_wl_drivers
select top cell
expand
flatten array_16x8_wl_drivers_flat
load array_16x8_wl_drivers_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save array_16x8_wl_drivers_flat
load array_16x8_wl_drivers
gds write array_16x8_wl_drivers.gds
load array_16x8_wl_drivers_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
