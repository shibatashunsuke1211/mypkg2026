#!/bin/bash
# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

set -eo pipefail

cd "$(dirname "$0")/.."

tmpdir=$(mktemp -d)
trap 'rm -rf "$tmpdir"' EXIT

python3 generate_spring_data.py > "$tmpdir/spring_torque.dat"

cp spring_torque.gp "$tmpdir/"
cd "$tmpdir"

# 計算データの確認
python3 - <<'PY'
import math

with open('spring_torque.dat') as f:
    rows = [line.split() for line in f]

assert len(rows) == 91

for degree, row in enumerate(rows):
    assert len(row) == 5

    angle, zero, weak, strong, nonlinear = map(float, row)

    assert angle == degree

    error = math.radians(degree - 20)

    expected = [
        0.0,
        -2.0 * error,
        -10.0 * error,
        -2.0 * error - 50.0 * error**3,
    ]

    for actual, target in zip(
        [zero, weak, strong, nonlinear], expected
    ):
        assert math.isclose(
            actual, target, rel_tol=1e-12, abs_tol=1e-12
        ), (degree, actual, target)

print('All 91 angles and 364 torque values verified')
PY

# グラフの生成
gnuplot spring_torque.gp

# 画像形式とサイズの確認
test -s spring_torque.png

size=$(identify -format '%m %wx%h' spring_torque.png)
echo "$size"
test "$size" = "PNG 1600x750"

# 凡例を除いた領域の描画色の確認
for color in '#555555' '#0072B2' '#009E73' '#D55E00'
do
    threshold=0.001

    if [ "$color" = '#555555' ]; then
        threshold=0.0005
    fi

    result=$(convert spring_torque.png \
        -crop 550x315+960+260 +repage \
        -fill black +opaque "$color" \
        -fill white -opaque "$color" \
        -format "%[fx:mean>=$threshold]" info:)

    test "$result" = "1"
    echo "$color verified"
done

echo "Plot tests passed"
