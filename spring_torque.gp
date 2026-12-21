# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

set terminal pngcairo enhanced size 1600,750 font "DejaVu Sans,16"
set output "spring_torque.png"

set multiplot layout 1,2 title "Knee joint spring torque comparison" font ",22"

set grid xtics ytics lc rgb "#DDDDDD"
set border lw 1.5
set tics out
set xlabel "Knee angle (deg)"
set ylabel "Spring torque (N·m)"

set style line 1 lc rgb "#555555" lw 2 dt 2
set style line 2 lc rgb "#0072B2" lw 3
set style line 3 lc rgb "#009E73" lw 3
set style line 4 lc rgb "#D55E00" lw 3

# 全角度範囲の比較
set title "Full range"
set xrange [0:90]
set yrange [-100:10]
set xtics 10
set ytics 10
set key bottom left

plot "spring_torque.dat" using 1:2 with lines ls 1 title "No spring", \
     "" using 1:3 with lines ls 2 title "Weak linear", \
     "" using 1:4 with lines ls 3 title "Strong linear", \
     "" using 1:5 with lines ls 4 title "Nonlinear"

# 模擬膝関節角度の範囲を拡大
set title "Simulated knee angle range"
set xrange [10:30]
set yrange [-2:2]
set xtics 2
set ytics 0.5
set key top right

plot "spring_torque.dat" using 1:2 with lines ls 1 title "No spring", \
     "" using 1:3 with lines ls 2 title "Weak linear", \
     "" using 1:4 with lines ls 3 title "Strong linear", \
     "" using 1:5 with lines ls 4 title "Nonlinear"

unset multiplot
unset output
