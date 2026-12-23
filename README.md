# knee_spring_analyzer

[![test](https://github.com/shibatashunsuke1211/mypkg2026/actions/workflows/test.yml/badge.svg)](https://github.com/shibatashunsuke1211/mypkg2026/actions/workflows/test.yml)

## 膝関節のばね特性の比較

膝関節の角度から、ばねによって生じる復元トルクを計算するROS 2パッケージです。

ばねなし、弱い線形ばね、強い線形ばね、非線形ばねの4条件で復元トルクを比較できます。
歩行支援機構やロボットの膝関節に使用するばねの特性を検討する際に利用できます。

## 使用方法

Ubuntu 24.04にROS 2 Jazzy、Python 3、Git、colconがインストールされている環境を想定しています。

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
$ source /opt/ros/jazzy/setup.bash
$ source ~/ros2_ws/install/setup.bash
```

### 2つのノードを同時に起動する場合

ターミナル1で2つのノードを起動します。

```bash
$ ros2 launch knee_spring_analyzer spring_analysis.launch.py
```

ターミナル2で計算結果を確認します。

```bash
$ ros2 topic echo /spring_torques
```

`effort`に4種類の復元トルク（N·m）が表示されます。

### ノードを個別に起動する場合

ターミナル1で膝関節角度を配信します。

```bash
$ ros2 run knee_spring_analyzer knee_angle_publisher
```

ターミナル2で復元トルクを計算して配信します。

```bash
$ ros2 run knee_spring_analyzer spring_torque_calculator
```

ターミナル3で計算結果を確認します。

```bash
$ ros2 topic echo /spring_torques
```

同時起動の場合と同様に、`effort`に4種類の復元トルク（N·m）が表示されます。

## ノードとトピック

両トピックのメッセージ型は`sensor_msgs/msg/JointState`です。

| ノード名 | サブスクライブ | パブリッシュ |
|---|---|---|
| `knee_angle_publisher` | なし | `/joint_states` |
| `spring_torque_calculator` | `/joint_states` | `/spring_torques` |

- `knee_angle_publisher`
  - 10°から30°の範囲で周期的に変化する膝関節角度を生成し、ラジアンに変換して配信します。
  - 振動周期は2秒、配信周波数は20 Hzです。
- `spring_torque_calculator`
  - 受信した関節角度から`knee_joint`の角度を取得し、4種類の復元トルクを計算して配信します。

### 入出力

入力の`name`と`position`には、関節名と関節角度（rad）を同じ順序で同じ個数だけ指定します。
`knee_joint`を1つ含めれば、複数の関節を指定できます。

出力では各ばねモデルを仮想関節として扱い、`name`にモデル名、`position`に膝関節角度（rad）、`effort`に復元トルク（N·m）を同じ順序で格納します。
入力メッセージのタイムスタンプは出力に引き継がれます。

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
$ ros2 topic pub --once /joint_states sensor_msgs/msg/JointState \
  "{header: {stamp: {sec: 123, nanosec: 456}},
    name: ['hip_joint', 'knee_joint', 'ankle_joint'],
    position: [0.1, 0.5235987755982988, 0.2]}"
```

ターミナル2の出力（`name`と`effort`を抜粋）

```yaml
name:
- no_spring
- linear_weak
- linear_strong
- nonlinear
effort:
- -0.0
- -0.34906585039886584
- -1.7453292519943293
- -0.614894697109255
```

## 計算式

膝関節角度 $q$ とばねの自然角度 $q_0$ の差から復元トルク $\tau$（N·m）を求めます。

$$
\tau=-k_1(q-q_0)-k_3(q-q_0)^3
$$

角度の単位はradとし、自然角度は20°（約0.3491 rad）としています。

| モデル名 | ばね特性 | $k_1$（N·m/rad） | $k_3$（N·m/rad³） |
|---|---|---:|---:|
| `no_spring` | ばねなし | 0 | 0 |
| `linear_weak` | 弱い線形ばね | 2 | 0 |
| `linear_strong` | 強い線形ばね | 10 | 0 |
| `nonlinear` | 非線形ばね | 2 | 50 |

$k_1$ は線形ばね係数、$k_3$ は非線形ばね係数です。

なお、計算には関節の摩擦、粘性抵抗、重力、慣性力を含みません。

## 膝関節角度による復元トルクの比較

![膝関節角度と復元トルクの関係](spring_torque.png)

左図は膝関節角度を0°から90°まで変化させた場合の計算結果です。
右図は`knee_angle_publisher`が配信する10°から30°の範囲を拡大したものです。

自然角度の20°では、すべての条件で復元トルクが0になります。

非線形ばねは、自然角度からの変位が大きくなるほど3次の項の影響が大きくなります。
今回の設定では、膝関節角度が約42.92°を超えると、非線形ばねの復元トルクの絶対値が強い線形ばねを上回ります。

### gnuplotを用いたグラフの生成

```bash
$ sudo apt update
$ sudo apt install gnuplot-nox fonts-dejavu-core
$ cd ~/ros2_ws/src/mypkg
$ python3 generate_spring_data.py > spring_torque.dat
$ gnuplot spring_torque.gp
```

膝関節角度を0°から90°まで1°ずつ変化させ、`spring_model.py`を用いて復元トルクを計算します。

計算結果は`spring_torque.dat`に保存され、グラフは`spring_torque.png`として出力されます。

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
- Git
- colcon（ビルドに使用）
- Bash、pytest、util-linux、coreutils（テストに使用）
- [gnuplot](https://www.gnuplot.info/)、fonts-dejavu-core（グラフの描画に使用）
- [ImageMagick](https://imagemagick.org/)（グラフの検証に使用）

## テスト環境

- Ubuntu 24.04.5 LTS
- ROS 2 Jazzy
- Python 3.12.3
- pytest 7.4.4
- gnuplot 6.0
- ImageMagick 6.9.12-98

## テスト方法

グラフの生成に必要なソフトウェアをインストールした上で、以下を実行してください。

```bash
$ sudo apt install python3-pytest imagemagick
$ cd ~/ros2_ws/src/mypkg
$ bash test/test.bash
$ bash test/test_plot.bash
```

### 復元トルクの計算とROS 2の通信テスト

- 各ばねモデルの復元トルクが計算式と一致すること
- 自然角度で復元トルクが0になること
- 入出力のタイムスタンプが一致するメッセージを20組以上取得できること
- 7種類の異常入力に対して計算結果を配信しないこと
- 異常入力後も正常な入力に対して計算結果を配信できること

### グラフの検証

- 91点の膝関節角度に対する364個の復元トルクが理論値と一致すること
- 1600×750ピクセルのPNG画像が生成されること
- 凡例を除いた検査領域に4種類のばねモデルの描画色が含まれること

GitHub Actionsでは、リポジトリへのpush時に上記のテストを実行しています。

## 参考文献

- 衣笠哲也、大須賀公一、土師貴史 共著『受動歩行ロボットのすすめ ―重力だけで2足歩行するロボットのつくりかた―』コロナ社、2016年。
  - 回転運動におけるトルク（p. 73）と線形ばねの復元力（p. 84）について参考にしました。

- Haider, Z., Ajaj, R. M., Seneviratne, L. (2022).
  [On the Aeroelasticity of the Active Span and Passive Pitching Polymorphing Wing: A Parametric Study](https://doi.org/10.3390/aerospace9090483).
  Aerospace, 9(9), 483.
  - 非線形ねじりばねの剛性と硬化特性（式（19）、（20））について参照しました。

- Etenzi, E., Borzuola, R., Grabowski, A. M. (2020).
  [Passive-elastic knee-ankle exoskeleton reduces the metabolic cost of walking](https://doi.org/10.1186/s12984-020-00719-w).
  Journal of NeuroEngineering and Rehabilitation, 17, 104.
  - 歩行支援機構におけるばね剛性の比較とトルクの算出方法について参照しました。

## ライセンス

このソフトウェアパッケージは、3条項BSDライセンスの下、
再頒布および使用が許可されます。

- ノード、launchファイル、テストスクリプトおよびGitHub Actionsの授業由来のコードは、
下記のスライド（CC BY-SA 4.0 by Taro Suzuki）のものを、
本人の許可を得て自身の著作としたものです。
  - https://github.com/tarolab-cit/lectures/tree/main/robosys2026
- © 2026 Shunsuke Shibata
