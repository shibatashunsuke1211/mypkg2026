# knee_spring_analyzer

[![test](https://github.com/shibatashunsuke1211/mypkg2026/actions/workflows/test.yml/badge.svg)](https://github.com/shibatashunsuke1211/mypkg2026/actions/workflows/test.yml)

## 膝関節のばね特性の比較

膝関節の角度から、ばねによって生じる復元トルクを計算するROS 2パッケージです。

ばねなし、弱い線形ばね、強い線形ばね、非線形ばねの4条件で復元トルクを比較できます。歩行支援機構やロボットの膝関節に使用するばねの特性を検討する際に利用できます。

## 計算式

膝関節角度とばねの自然角度との差から復元トルクを求めます。

$$
\tau=-k_1(q-q_0)-k_3(q-q_0)^3
$$

| 記号 | 内容 | 単位 |
|---|---|---|
| $\tau$ | 復元トルク | N·m |
| $q$ | 膝関節角度 | rad |
| $q_0$ | ばねの自然角度 | rad |
| $k_1$ | 線形ばね係数 | N·m/rad |
| $k_3$ | 非線形ばね係数 | N·m/rad³ |

自然角度は20°（約0.3491 rad）としています。

| モデル名 | ばね特性 | $k_1$ | $k_3$ |
|---|---|---:|---:|
| `no_spring` | ばねなし | 0 | 0 |
| `linear_weak` | 弱い線形ばね | 2 | 0 |
| `linear_strong` | 強い線形ばね | 10 | 0 |
| `nonlinear` | 非線形ばね | 2 | 50 |

## ノードとトピック

### knee_angle_publisher

10°から30°の範囲で周期的に変化する膝関節角度を生成し、ラジアンに変換して配信します。振動周期は2秒、配信周波数は20 Hzです。

- パブリッシュ
  - `/joint_states`（`sensor_msgs/msg/JointState`）

### spring_torque_calculator

受信した関節角度から`knee_joint`の角度を取得し、4種類のばねの復元トルクを計算して配信します。

- サブスクライブ
  - `/joint_states`（`sensor_msgs/msg/JointState`）
- パブリッシュ
  - `/spring_torques`（`sensor_msgs/msg/JointState`）

### 入出力

| トピック名 | フィールド | 内容 |
|---|---|---|
| `/joint_states` | `name` | 関節名 |
| `/joint_states` | `position` | 関節角度（rad） |
| `/spring_torques` | `name` | ばねモデル名 |
| `/spring_torques` | `position` | 膝関節角度（rad） |
| `/spring_torques` | `effort` | 復元トルク（N·m） |

入力には複数の関節を指定できます。`name`と`position`の要素数を一致させ、`knee_joint`を1つ含めてください。

出力では各ばねモデルを仮想関節として扱い、`name`と同じ順序で`position`と`effort`に値を格納します。入力メッセージのタイムスタンプは出力に引き継がれます。

## 使用方法

ROS 2 Jazzyがインストールされている環境を想定しています。

### パッケージの取得とビルド

```bash
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/shibatashunsuke1211/mypkg2026.git mypkg
$ cd ~/ros2_ws
$ source /opt/ros/jazzy/setup.bash
$ colcon build --packages-select knee_spring_analyzer
```

### 環境の設定

各ターミナルで以下を実行してください。

```bash
$ cd ~/ros2_ws
$ source /opt/ros/jazzy/setup.bash
$ source install/setup.bash
```

### 2つのノードを同時に起動する場合

ターミナル1

```bash
$ ros2 launch knee_spring_analyzer spring_analysis.launch.py
```

ターミナル2

```bash
$ ros2 topic echo /spring_torques
```

模擬的な膝関節角度に対する4種類の復元トルクが表示されます。

### ノードを個別に起動する場合

膝関節角度の配信

```bash
$ ros2 run knee_spring_analyzer knee_angle_publisher
```

復元トルクの計算（別のターミナルで実行）

```bash
$ ros2 run knee_spring_analyzer spring_torque_calculator
```

各ノードは`Ctrl+C`で終了できます。

## 実行例

### 膝関節角度を30°とした場合

起動中のノードを終了し、以下の順に実行します。

ターミナル1で復元トルクの計算ノードを起動します。

```bash
$ ros2 run knee_spring_analyzer spring_torque_calculator
```

ターミナル2で計算結果の受信を待ちます。

```bash
$ ros2 topic echo /spring_torques --once
```

ターミナル3で股関節、膝関節、足関節の角度を配信します。

```bash
$ ros2 topic pub --once /joint_states sensor_msgs/msg/JointState "{header: {stamp: {sec: 123, nanosec: 456}}, name: ['hip_joint', 'knee_joint', 'ankle_joint'], position: [0.1, 0.5235987755982988, 0.2]}"
```

ターミナル2の出力

```yaml
header:
  stamp:
    sec: 123
    nanosec: 456
  frame_id: ''
name:
- no_spring
- linear_weak
- linear_strong
- nonlinear
position:
- 0.5235987755982988
- 0.5235987755982988
- 0.5235987755982988
- 0.5235987755982988
velocity: []
effort:
- -0.0
- -0.34906585039886584
- -1.7453292519943293
- -0.614894697109255
---
```

## 膝関節角度による復元トルクの比較

![膝関節角度と復元トルクの関係](spring_torque.png)

左図は膝関節角度を0°から90°まで変化させた場合、
右図は`knee_angle_publisher`が配信する10°から30°の範囲を拡大したものです。

各膝関節角度における復元トルク（N·m）を小数第3位まで示します。

| 膝関節角度 | ばねなし | 弱い線形ばね | 強い線形ばね | 非線形ばね |
|---:|---:|---:|---:|---:|
| 0° | 0.000 | 0.698 | 3.491 | 2.825 |
| 10° | 0.000 | 0.349 | 1.745 | 0.615 |
| 20° | 0.000 | 0.000 | 0.000 | 0.000 |
| 30° | 0.000 | -0.349 | -1.745 | -0.615 |
| 40° | 0.000 | -0.698 | -3.491 | -2.825 |
| 60° | 0.000 | -1.396 | -6.981 | -18.409 |
| 90° | 0.000 | -2.443 | -12.217 | -93.623 |

自然角度の20°では、すべての条件で復元トルクが0になります。

非線形ばねは、自然角度からの変位が大きくなるほど3次の項の影響が大きくなります。
今回の設定では、膝関節角度が約42.92°を超えると、非線形ばねの復元トルクの絶対値が強い線形ばねを上回ります。

なお、計算には関節の摩擦、粘性抵抗、重力、慣性力を含みません。

### gnuplotを用いた復元トルクの可視化

#### gnuplotのインストール

```bash
$ sudo apt update
$ sudo apt install gnuplot-nox fonts-dejavu-core
```

#### 実行例

```bash
$ cd ~/ros2_ws/src/mypkg
$ python3 generate_spring_data.py > spring_torque.dat
$ gnuplot spring_torque.gp
```

膝関節角度を0°から90°まで1°ずつ変化させ、
4種類のばねの復元トルクを計算します。

計算結果は`spring_torque.dat`に保存され、
グラフは`spring_torque.png`として出力されます。

## 異常入力

以下の場合は警告を表示し、該当するメッセージに対する計算結果を配信しません。

| 原因 | 警告メッセージ |
|---|---|
| 膝関節名の不足・重複 | `Expected exactly one knee_joint.` |
| 関節名と関節角度の要素数が異なる | `Invalid joint state dimensions.` |
| 膝関節角度がNaNまたは無限大 | `All inputs must be finite.` |
| 計算結果が表現範囲を超える | `Spring torque is out of range.` |

異常入力後もノードは動作を継続し、正常な入力を受信すると配信を再開します。

## 必要なソフトウェア

- ROS 2 Jazzy
- Python 3
- colcon（ビルドに使用）
- Bash（テストに使用）
- pytest（テストに使用）
- ament_copyright、ament_flake8、ament_pep257（テストに使用）
- util-linux、coreutils（テストに使用）
- gnuplot（グラフの描画に使用）
- fonts-dejavu-core（グラフのフォントに使用）
- ImageMagick（グラフの検証に使用）

## テスト環境

- Ubuntu 24.04.5 LTS
- ROS 2 Jazzy
- Python 3.12.3
- pytest 7.4.4
- gnuplot 6.0
- ImageMagick 6.9.12-98

## テスト方法

リポジトリを`~/ros2_ws/src/mypkg`に配置した場合、以下のコマンドでテストを実行できます。

### 復元トルクの計算とROS 2の通信テスト

```bash
$ cd ~/ros2_ws/src/mypkg
$ bash test/test.bash
```

以下の項目を確認しています。

- 各ばねモデルの復元トルクが計算式と一致すること
- 自然角度で復元トルクが0になること
- 自然角度から正負に同じ角度だけ変位させたとき、復元トルクの大きさが等しく、符号が反対になること
- 非線形ばねの3次項が角度の変位の3乗に比例すること
- 入出力のタイムスタンプが一致するメッセージを20組以上取得できること
- 7種類の異常入力に対して計算結果を配信しないこと
- 異常入力後も正常な入力に対して計算結果を配信できること

### グラフの検証

```bash
$ sudo apt install imagemagick
$ cd ~/ros2_ws/src/mypkg
$ bash test/test_plot.bash
```

以下の項目を確認しています。

- 0°から90°まで1°刻みで91点のデータが生成されること
- 4種類のばねモデルの計算結果364個が理論値と一致すること
- PNG形式の画像が生成されること
- 画像サイズが1600×750ピクセルであること
- 凡例を除いた検査領域に4種類のばねモデルの描画色が含まれること

GitHub Actionsでは、リポジトリへのpush時に上記のテストを実行しています。

## 使用した外部ソフトウェア

- [gnuplot](https://www.gnuplot.info/)
  - 膝関節角度と復元トルクの関係の描画に使用しています。
  - 掲載しているグラフは`spring_model.py`の計算結果から生成したものです。
- [ImageMagick](https://imagemagick.org/)
  - 生成された画像の形式、サイズおよび描画色の検証に使用しています。

## ライセンス

本パッケージの自作部分は、[3条項BSDライセンス](LICENSE)の下、再頒布および使用が許可されます。

- ノード、launchファイル、テストスクリプトおよびGitHub Actionsの作成にあたり、以下の講義資料を参考にしています。
  - https://github.com/tarolab-cit/lectures/tree/main/robosys2026
- 以下のテストファイルには[Apache License 2.0](LICENSES/Apache-2.0.txt)が適用されます。
  - `test/test_copyright.py`
  - `test/test_flake8.py`
  - `test/test_pep257.py`
  - Copyright 2015, 2017 Open Source Robotics Foundation, Inc.
- © 2026 Shunsuke Shibata
