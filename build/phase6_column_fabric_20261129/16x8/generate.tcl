snap internal
path search +.
load fabric_16x8_external_rows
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
getcell wl_driver child 0 0 parent -10000 35600
getcell bitcell_6t_abut child 0 0 parent 0 38800
getcell bitcell_6t_abut child 0 0 parent 3450 38800
getcell bitcell_6t_abut child 0 0 parent 6900 38800
getcell bitcell_6t_abut child 0 0 parent 10350 38800
getcell bitcell_6t_abut child 0 0 parent 13800 38800
getcell bitcell_6t_abut child 0 0 parent 17250 38800
getcell bitcell_6t_abut child 0 0 parent 20700 38800
getcell bitcell_6t_abut child 0 0 parent 24150 38800
getcell wl_driver child 0 0 parent -10000 40600
getcell bitcell_6t_abut child 0 0 parent 0 41600
getcell bitcell_6t_abut child 0 0 parent 3450 41600
getcell bitcell_6t_abut child 0 0 parent 6900 41600
getcell bitcell_6t_abut child 0 0 parent 10350 41600
getcell bitcell_6t_abut child 0 0 parent 13800 41600
getcell bitcell_6t_abut child 0 0 parent 17250 41600
getcell bitcell_6t_abut child 0 0 parent 20700 41600
getcell bitcell_6t_abut child 0 0 parent 24150 41600
getcell wl_driver child 0 0 parent -10000 45600
getcell bitcell_6t_abut child 0 0 parent 0 44400
getcell bitcell_6t_abut child 0 0 parent 3450 44400
getcell bitcell_6t_abut child 0 0 parent 6900 44400
getcell bitcell_6t_abut child 0 0 parent 10350 44400
getcell bitcell_6t_abut child 0 0 parent 13800 44400
getcell bitcell_6t_abut child 0 0 parent 17250 44400
getcell bitcell_6t_abut child 0 0 parent 20700 44400
getcell bitcell_6t_abut child 0 0 parent 24150 44400
getcell wl_driver child 0 0 parent -10000 50600
getcell bitcell_6t_abut child 0 0 parent 0 47200
getcell bitcell_6t_abut child 0 0 parent 3450 47200
getcell bitcell_6t_abut child 0 0 parent 6900 47200
getcell bitcell_6t_abut child 0 0 parent 10350 47200
getcell bitcell_6t_abut child 0 0 parent 13800 47200
getcell bitcell_6t_abut child 0 0 parent 17250 47200
getcell bitcell_6t_abut child 0 0 parent 20700 47200
getcell bitcell_6t_abut child 0 0 parent 24150 47200
getcell wl_driver child 0 0 parent -10000 55600
getcell bitcell_6t_abut child 0 0 parent 0 50000
getcell bitcell_6t_abut child 0 0 parent 3450 50000
getcell bitcell_6t_abut child 0 0 parent 6900 50000
getcell bitcell_6t_abut child 0 0 parent 10350 50000
getcell bitcell_6t_abut child 0 0 parent 13800 50000
getcell bitcell_6t_abut child 0 0 parent 17250 50000
getcell bitcell_6t_abut child 0 0 parent 20700 50000
getcell bitcell_6t_abut child 0 0 parent 24150 50000
getcell wl_driver child 0 0 parent -10000 60600
getcell bitcell_6t_abut child 0 0 parent 0 52800
getcell bitcell_6t_abut child 0 0 parent 3450 52800
getcell bitcell_6t_abut child 0 0 parent 6900 52800
getcell bitcell_6t_abut child 0 0 parent 10350 52800
getcell bitcell_6t_abut child 0 0 parent 13800 52800
getcell bitcell_6t_abut child 0 0 parent 17250 52800
getcell bitcell_6t_abut child 0 0 parent 20700 52800
getcell bitcell_6t_abut child 0 0 parent 24150 52800
getcell wl_driver child 0 0 parent -10000 65600
getcell bitcell_6t_abut child 0 0 parent 0 55600
getcell bitcell_6t_abut child 0 0 parent 3450 55600
getcell bitcell_6t_abut child 0 0 parent 6900 55600
getcell bitcell_6t_abut child 0 0 parent 10350 55600
getcell bitcell_6t_abut child 0 0 parent 13800 55600
getcell bitcell_6t_abut child 0 0 parent 17250 55600
getcell bitcell_6t_abut child 0 0 parent 20700 55600
getcell bitcell_6t_abut child 0 0 parent 24150 55600
getcell wl_driver child 0 0 parent -10000 70600
getcell bitcell_6t_abut child 0 0 parent 0 58400
getcell bitcell_6t_abut child 0 0 parent 3450 58400
getcell bitcell_6t_abut child 0 0 parent 6900 58400
getcell bitcell_6t_abut child 0 0 parent 10350 58400
getcell bitcell_6t_abut child 0 0 parent 13800 58400
getcell bitcell_6t_abut child 0 0 parent 17250 58400
getcell bitcell_6t_abut child 0 0 parent 20700 58400
getcell bitcell_6t_abut child 0 0 parent 24150 58400
getcell wl_driver child 0 0 parent -10000 75600
getcell bitcell_6t_abut child 0 0 parent 0 61200
getcell bitcell_6t_abut child 0 0 parent 3450 61200
getcell bitcell_6t_abut child 0 0 parent 6900 61200
getcell bitcell_6t_abut child 0 0 parent 10350 61200
getcell bitcell_6t_abut child 0 0 parent 13800 61200
getcell bitcell_6t_abut child 0 0 parent 17250 61200
getcell bitcell_6t_abut child 0 0 parent 20700 61200
getcell bitcell_6t_abut child 0 0 parent 24150 61200
getcell wl_driver child 0 0 parent -10000 80600
getcell bitcell_6t_abut child 0 0 parent 0 64000
getcell bitcell_6t_abut child 0 0 parent 3450 64000
getcell bitcell_6t_abut child 0 0 parent 6900 64000
getcell bitcell_6t_abut child 0 0 parent 10350 64000
getcell bitcell_6t_abut child 0 0 parent 13800 64000
getcell bitcell_6t_abut child 0 0 parent 17250 64000
getcell bitcell_6t_abut child 0 0 parent 20700 64000
getcell bitcell_6t_abut child 0 0 parent 24150 64000
getcell wl_driver child 0 0 parent -10000 85600
getcell bitcell_6t_abut child 0 0 parent 0 66800
getcell bitcell_6t_abut child 0 0 parent 3450 66800
getcell bitcell_6t_abut child 0 0 parent 6900 66800
getcell bitcell_6t_abut child 0 0 parent 10350 66800
getcell bitcell_6t_abut child 0 0 parent 13800 66800
getcell bitcell_6t_abut child 0 0 parent 17250 66800
getcell bitcell_6t_abut child 0 0 parent 20700 66800
getcell bitcell_6t_abut child 0 0 parent 24150 66800
getcell wl_driver child 0 0 parent -10000 90600
getcell bitcell_6t_abut child 0 0 parent 0 69600
getcell bitcell_6t_abut child 0 0 parent 3450 69600
getcell bitcell_6t_abut child 0 0 parent 6900 69600
getcell bitcell_6t_abut child 0 0 parent 10350 69600
getcell bitcell_6t_abut child 0 0 parent 13800 69600
getcell bitcell_6t_abut child 0 0 parent 17250 69600
getcell bitcell_6t_abut child 0 0 parent 20700 69600
getcell bitcell_6t_abut child 0 0 parent 24150 69600
getcell wl_driver child 0 0 parent -10000 95600
getcell bitcell_6t_abut child 0 0 parent 0 72400
getcell bitcell_6t_abut child 0 0 parent 3450 72400
getcell bitcell_6t_abut child 0 0 parent 6900 72400
getcell bitcell_6t_abut child 0 0 parent 10350 72400
getcell bitcell_6t_abut child 0 0 parent 13800 72400
getcell bitcell_6t_abut child 0 0 parent 17250 72400
getcell bitcell_6t_abut child 0 0 parent 20700 72400
getcell bitcell_6t_abut child 0 0 parent 24150 72400
getcell wl_driver child 0 0 parent -10000 100600
getcell bitcell_6t_abut child 0 0 parent 0 75200
getcell bitcell_6t_abut child 0 0 parent 3450 75200
getcell bitcell_6t_abut child 0 0 parent 6900 75200
getcell bitcell_6t_abut child 0 0 parent 10350 75200
getcell bitcell_6t_abut child 0 0 parent 13800 75200
getcell bitcell_6t_abut child 0 0 parent 17250 75200
getcell bitcell_6t_abut child 0 0 parent 20700 75200
getcell bitcell_6t_abut child 0 0 parent 24150 75200
getcell wl_driver child 0 0 parent -10000 105600
getcell bitcell_6t_abut child 0 0 parent 0 78000
getcell bitcell_6t_abut child 0 0 parent 3450 78000
getcell bitcell_6t_abut child 0 0 parent 6900 78000
getcell bitcell_6t_abut child 0 0 parent 10350 78000
getcell bitcell_6t_abut child 0 0 parent 13800 78000
getcell bitcell_6t_abut child 0 0 parent 17250 78000
getcell bitcell_6t_abut child 0 0 parent 20700 78000
getcell bitcell_6t_abut child 0 0 parent 24150 78000
getcell wl_driver child 0 0 parent -10000 110600
promote34 -10230 33400
rect metal4 -10278 33400 -10182 36800
via45 -10230 36800
rect metal5 -10410 36600 -6220 37000
via45 -6400 36800
rect metal4 -6448 36450 -6352 36800
promote34 -6400 36450
rect metal3 -6448 36402 100 36498
promote34 -9000 35100
promote34 -10230 38400
rect metal4 -10278 38400 -10182 41800
via45 -10230 41800
rect metal5 -10410 41600 -5820 42000
via45 -6000 41800
rect metal4 -6048 39250 -5952 41800
promote34 -6000 39250
rect metal3 -6048 39202 100 39298
promote34 -9000 40100
promote34 -10230 43400
rect metal4 -10278 43400 -10182 46800
via45 -10230 46800
rect metal5 -10410 46600 -5420 47000
via45 -5600 46800
rect metal4 -5648 42050 -5552 46800
promote34 -5600 42050
rect metal3 -5648 42002 100 42098
promote34 -9000 45100
promote34 -10230 48400
rect metal4 -10278 48400 -10182 51800
via45 -10230 51800
rect metal5 -10410 51600 -5020 52000
via45 -5200 51800
rect metal4 -5248 44850 -5152 51800
promote34 -5200 44850
rect metal3 -5248 44802 100 44898
promote34 -9000 50100
promote34 -10230 53400
rect metal4 -10278 53400 -10182 56800
via45 -10230 56800
rect metal5 -10410 56600 -4620 57000
via45 -4800 56800
rect metal4 -4848 47650 -4752 56800
promote34 -4800 47650
rect metal3 -4848 47602 100 47698
promote34 -9000 55100
promote34 -10230 58400
rect metal4 -10278 58400 -10182 61800
via45 -10230 61800
rect metal5 -10410 61600 -4220 62000
via45 -4400 61800
rect metal4 -4448 50450 -4352 61800
promote34 -4400 50450
rect metal3 -4448 50402 100 50498
promote34 -9000 60100
promote34 -10230 63400
rect metal4 -10278 63400 -10182 66800
via45 -10230 66800
rect metal5 -10410 66600 -3820 67000
via45 -4000 66800
rect metal4 -4048 53250 -3952 66800
promote34 -4000 53250
rect metal3 -4048 53202 100 53298
promote34 -9000 65100
promote34 -10230 68400
rect metal4 -10278 68400 -10182 71800
via45 -10230 71800
rect metal5 -10410 71600 -3420 72000
via45 -3600 71800
rect metal4 -3648 56050 -3552 71800
promote34 -3600 56050
rect metal3 -3648 56002 100 56098
promote34 -9000 70100
promote34 -10230 73400
rect metal4 -10278 73400 -10182 76800
via45 -10230 76800
rect metal5 -10410 76600 -3020 77000
via45 -3200 76800
rect metal4 -3248 58850 -3152 76800
promote34 -3200 58850
rect metal3 -3248 58802 100 58898
promote34 -9000 75100
promote34 -10230 78400
rect metal4 -10278 78400 -10182 81800
via45 -10230 81800
rect metal5 -10410 81600 -2620 82000
via45 -2800 81800
rect metal4 -2848 61650 -2752 81800
promote34 -2800 61650
rect metal3 -2848 61602 100 61698
promote34 -9000 80100
promote34 -10230 83400
rect metal4 -10278 83400 -10182 86800
via45 -10230 86800
rect metal5 -10410 86600 -2220 87000
via45 -2400 86800
rect metal4 -2448 64450 -2352 86800
promote34 -2400 64450
rect metal3 -2448 64402 100 64498
promote34 -9000 85100
promote34 -10230 88400
rect metal4 -10278 88400 -10182 91800
via45 -10230 91800
rect metal5 -10410 91600 -1820 92000
via45 -2000 91800
rect metal4 -2048 67250 -1952 91800
promote34 -2000 67250
rect metal3 -2048 67202 100 67298
promote34 -9000 90100
promote34 -10230 93400
rect metal4 -10278 93400 -10182 96800
via45 -10230 96800
rect metal5 -10410 96600 -1420 97000
via45 -1600 96800
rect metal4 -1648 70050 -1552 96800
promote34 -1600 70050
rect metal3 -1648 70002 100 70098
promote34 -9000 95100
promote34 -10230 98400
rect metal4 -10278 98400 -10182 101800
via45 -10230 101800
rect metal5 -10410 101600 -1020 102000
via45 -1200 101800
rect metal4 -1248 72850 -1152 101800
promote34 -1200 72850
rect metal3 -1248 72802 100 72898
promote34 -9000 100100
promote34 -10230 103400
rect metal4 -10278 103400 -10182 106800
via45 -10230 106800
rect metal5 -10410 106600 -620 107000
via45 -800 106800
rect metal4 -848 75650 -752 106800
promote34 -800 75650
rect metal3 -848 75602 100 75698
promote34 -9000 105100
promote34 -10230 108400
rect metal4 -10278 108400 -10182 111800
via45 -10230 111800
rect metal5 -10410 111600 -220 112000
via45 -400 111800
rect metal4 -448 78450 -352 111800
promote34 -400 78450
rect metal3 -448 78402 100 78498
promote34 -9000 110100
rect metal4 -8248 35252 -8152 115440
promote34 -8200 35300
promote34 -8200 40300
promote34 -8200 45300
promote34 -8200 50300
promote34 -8200 55300
promote34 -8200 60300
promote34 -8200 65300
promote34 -8200 70300
promote34 -8200 75300
promote34 -8200 80300
promote34 -8200 85300
promote34 -8200 90300
promote34 -8200 95300
promote34 -8200 100300
promote34 -8200 105300
promote34 -8200 110300
via45 -8200 115300
rect metal4 2890 80800 3010 81660
rect metal4 1440 81540 3010 81660
rect metal4 1440 81600 1560 115300
via45 1500 115300
rect metal5 -8380 115100 1680 115500
rect metal4 -7648 31952 -7552 116940
promote34 -7600 32000
promote34 -7600 37000
promote34 -7600 42000
promote34 -7600 47000
promote34 -7600 52000
promote34 -7600 57000
promote34 -7600 62000
promote34 -7600 67000
promote34 -7600 72000
promote34 -7600 77000
promote34 -7600 82000
promote34 -7600 87000
promote34 -7600 92000
promote34 -7600 97000
promote34 -7600 102000
promote34 -7600 107000
via45 -7600 116800
rect metal4 3090 80800 3210 82260
rect metal4 3090 82140 4060 82260
rect metal4 3940 82200 4060 116800
via45 4000 116800
rect metal5 -7780 116600 4180 117000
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
rect metal4 -25548 31400 -25452 115300
via45 -25500 115300
rect metal5 -25680 115100 -8020 115500
pin VDD 1 -25500 115300
rect metal4 -24548 32400 -24452 116800
via45 -24500 116800
rect metal5 -24680 116600 -7420 117000
pin VSS 2 -24500 116800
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
rect metal4 -9120 35020 -8880 35180
pin ROW0 30 -9000 35100
rect metal4 -9120 40020 -8880 40180
pin ROW1 31 -9000 40100
rect metal4 -9120 45020 -8880 45180
pin ROW2 32 -9000 45100
rect metal4 -9120 50020 -8880 50180
pin ROW3 33 -9000 50100
rect metal4 -9120 55020 -8880 55180
pin ROW4 34 -9000 55100
rect metal4 -9120 60020 -8880 60180
pin ROW5 35 -9000 60100
rect metal4 -9120 65020 -8880 65180
pin ROW6 36 -9000 65100
rect metal4 -9120 70020 -8880 70180
pin ROW7 37 -9000 70100
rect metal4 -9120 75020 -8880 75180
pin ROW8 38 -9000 75100
rect metal4 -9120 80020 -8880 80180
pin ROW9 39 -9000 80100
rect metal4 -9120 85020 -8880 85180
pin ROW10 40 -9000 85100
rect metal4 -9120 90020 -8880 90180
pin ROW11 41 -9000 90100
rect metal4 -9120 95020 -8880 95180
pin ROW12 42 -9000 95100
rect metal4 -9120 100020 -8880 100180
pin ROW13 43 -9000 100100
rect metal4 -9120 105020 -8880 105180
pin ROW14 44 -9000 105100
rect metal4 -9120 110020 -8880 110180
pin ROW15 45 -9000 110100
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

save fabric_16x8_external_rows
select top cell
expand
flatten fabric_16x8_external_rows_flat
load fabric_16x8_external_rows_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "ABUT_DRC=[llength [drc listall why]]"
puts "ABUT_DETAILS=[drc listall why]"
save fabric_16x8_external_rows_flat
load fabric_16x8_external_rows
gds write fabric_16x8_external_rows.gds
load fabric_16x8_external_rows_flat
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o extracted.spice
quit -noprompt
