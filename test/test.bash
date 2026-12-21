#!/bin/bash
# SPDX-FileCopyrightText: 2026 Shunsuke Shibata <s23C1068BM@chibatech.ac.jp>
# SPDX-License-Identifier: BSD-3-Clause

set -eo pipefail

dir=${1:-$HOME}
ws="$dir/ros2_ws"
package=knee_spring_analyzer
pid=''
mode=''

stop_nodes() {
    if [ -n "$pid" ]; then
        if [ "$mode" = "launch" ]; then
            kill -INT "$pid" 2>/dev/null || true
        else
            kill -INT -- "-$pid" 2>/dev/null || true
        fi

        for i in {1..100}; do
            if ! kill -0 -- "-$pid" 2>/dev/null; then
                break
            fi
            sleep 0.1
        done

        if kill -0 -- "-$pid" 2>/dev/null; then
            echo "Node shutdown timed out" >&2
            kill -TERM -- "-$pid" 2>/dev/null || true
            sleep 1
            kill -KILL -- "-$pid" 2>/dev/null || true
            wait "$pid" 2>/dev/null || true
            pid=''
            return 1
        fi

        local status=0
        wait "$pid" || status=$?
        pid=''

        if [ "$status" -ne 0 ]; then
            echo "Unexpected exit status: $status" >&2
            return 1
        fi
    fi
}


trap stop_nodes EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

cd "$ws"
source /opt/ros/jazzy/setup.bash

colcon build --packages-select "$package"

source install/setup.bash

cd "$ws/src/mypkg"

echo "Running unit tests and style checks"

python3 -m pytest -v \
    test/test_copyright.py \
    test/test_flake8.py \
    test/test_pep257.py \
    test/test_spring_model.py

echo "Running communication test"

export ROS_DOMAIN_ID=71

mode='launch'
setsid env --default-signal=INT \
    ros2 launch "$package" spring_analysis.launch.py &
pid=$!

timeout 30 python3 -m pytest -v test/test_communication.py

stop_nodes

echo "Running invalid communication test"

export ROS_DOMAIN_ID=72
mode='run'

setsid env --default-signal=INT \
    ros2 run "$package" spring_torque_calculator &
pid=$!

timeout 30 python3 -m pytest -v test/test_invalid_communication.py

stop_nodes

echo "All tests passed"
