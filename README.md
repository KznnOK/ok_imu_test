# Seeed Studio XIAO ESP32C3 + GY-BNO055（BNO055）ヨー角テスト

## 目的

Seeed Studio XIAO ESP32C3 と GY-BNO055（BNO055）を I2C 接続し、NDOF モードの姿勢クォータニオンからヨー・ピッチ・ロールを計算して USB シリアルへ CSV 出力するテストプロジェクトです。起動時の向きをヨー 0 度とし、シリアルから `z` を送ると、その時点の向きを新しい 0 度にします。`yaw_unwrapped_deg` は 0 度境界をまたいだ回転を連続値で確認するための列です。

ヨー角の座標系はセンサー座標系の Z 軸まわり、右手系です。センサーの Z 軸正方向から見て反時計回りを正とします。センサーの取り付け方向や搭載姿勢によって機体上の「ヨー」と一致する軸・符号は変わります。回転方向が逆なら `src/main.cpp` の `YAW_DIRECTION_SIGN` を `-1.0f` に変更してください。

## 使用部品

- Seeed Studio XIAO ESP32C3
- GY-BNO055（BNO055 搭載 I2C ブレークアウトボード）
- データ通信対応 USB Type-C ケーブル
- VS Code と PlatformIO IDE 拡張機能

## 配線

| XIAO ESP32C3 | GY-BNO055 |
|---|---|
| 3V3 | VIN（基板印字 `UIN`）または 3V3 |
| GND | GND |
| GPIO6 (D4) | SDA（基板印字 `SDA\Tx`） |
| GPIO7 (D5) | SCL（基板印字 `SCL\Rx`） |

電源ピンの接続先は必ず基板の仕様に従ってください。SDA/SCL のピンは `src/main.cpp` の `SDA_PIN` / `SCL_PIN` で変更できます。I2C アドレスは一般的な `0x28` と `0x29` の両方を試します。

## VS Code / PlatformIO での準備

1. VS Code を起動し、Extensions から **PlatformIO IDE** をインストールします。
2. このリポジトリのフォルダを VS Code で開きます（すでに `platformio.ini` と `src/main.cpp` が配置されているため、新規プロジェクト作成は不要です）。
3. ボード環境は `seeed_xiao_esp32c3`（Framework: `arduino`）に設定されています。
4. PlatformIO は `platformio.ini` の `lib_deps` から `adafruit/Adafruit BNO055` およびその依存ライブラリを自動で解決します。

## Build、Upload、Serial Monitor

USB で XIAO ESP32C3 を PC へ接続します。PlatformIO の Project Tasks から **Build** を実行してコンパイルし、**Upload** で書き込みます。**Monitor** を開き、速度が 115200 baud であることを確認してください。設定ファイルにも `monitor_speed = 115200` が指定されています。

CLI を使う場合、プロジェクトのルートディレクトリで実行します。

```sh
pio run
pio run --target upload
pio device monitor --baud 115200
```

シリアルモニターで `z` を送信すると現在方向が新しい 0 度になり、`# Yaw zero updated` が表示されます。モニターの送信設定が改行付きでも、`z` 以外の文字は無視されます。

## Windows / WSL2 のシリアルポート

- Windows では PlatformIO のデバイスリストまたはデバイスマネージャーで XIAO ESP32C3 の COM ポートを確認し、`pio device monitor --port COM3 --baud 115200` のように実際のポート名を指定します。COM 番号は環境に合わせてください。
- Windows 上の VS Code / PlatformIO は、Windows 側で認識された COM ポートを使用できます。ポートを別アプリが開いている場合は先に閉じます。
- WSL2 から USB シリアルを使う場合、Windows 側で `usbipd-win` を使って USB デバイスを WSL へ attach し、WSL 内に `/dev/ttyACM0`（環境により `/dev/ttyUSB0`）が見えることを確認してください。
- WSL / Ubuntu で Python リーダーを使う場合:

```sh
python3 -m pip install pyserial
python3 tools/read_yaw.py --port /dev/ttyACM0 --baudrate 115200
```

デバイスを開けない場合は、ポート名とユーザーのシリアルデバイス権限（`sudo usermod -aG dialout $USER` 後に再ログイン）を確認してください。

## 出力形式

起動時に次のヘッダーを 1 回出力します。`#` で始まる行はデバッグ情報で、CSV データではありません。

```text
timestamp_ms,yaw_deg,yaw_unwrapped_deg,pitch_deg,roll_deg,status
1020,0.42,0.42,-0.15,1.03,3
1040,1.15,1.15,-0.14,1.01,3
1060,2.38,2.38,-0.16,1.02,3
```

出力は約 50Hz を目安とします。`yaw_deg` は起動時または最後に `z` を受信した向きからの相対角で、0 以上 360 未満です。`yaw_unwrapped_deg` はその相対角を連続値にしたものです。`status` は BNO055 のシステムキャリブレーション状態（`0`=未較正〜`3`=較正完了）です。精度が低い場合は、センサーを静止させたり 8 の字に動かしてキャリブレーションが進むか確認してください。

## 動作確認手順と合格条件

1. センサーを動かさずにシリアル出力を確認します。静止中にヨーが大きく飛ばないことを確認します。
2. `z` を送信し、`# Yaw zero updated` の後に `yaw_deg` が 0 度付近になることを確認します。
3. 水平面上で機体を約 90 度回転させ、変化量が約 90 度か確認します。
4. 同じ方向へ約 180 度、270 度、360 度と回転させ、それぞれのおよその変化を確認します。360 度後は `yaw_deg` が開始角付近へ戻り、`yaw_unwrapped_deg` は 360 度付近まで連続して増えるはずです。
5. 逆方向にも回転させ、`yaw_unwrapped_deg` が連続して減少することを確認します。
6. 再度 `z` を送り、新しい現在方向が 0 度になることを確認します。
7. CSV に `NaN`、`Infinity`、不正な数値が出ていないことを確認します。

まず ±5 度を暫定合格範囲とします。試験時には `status`、センサーの固定状態、周囲の磁気環境も記録してください。

## 動作モードの選択と磁気環境

このテストは BNO055 の **NDOF モード**（9 軸フュージョン）を使います。NDOF モードは磁気センサーを含む姿勢推定に基づくため、地磁気を基準とする絶対方位を得る用途に向きます。一方、**IMUPLUS モード**（`OPERATION_MODE_IMUPLUS`）は磁気センサーを使わないため、モーター等の磁気干渉が強い環境での滑らかな姿勢変化に向きますが、yaw の絶対方位は時間とともにドリフトします。

磁気センサーはモーター、モーター電流が流れる電源線、磁石、スピーカー、鉄製部品などの影響を受けます。IMU をこれらからできるだけ離し、配線や搭載位置を変えた場合は再キャリブレーションして確認してください。機体の実際の制御に使う前に、搭載状態のままで十分な試験を行ってください。

センサー基板の向きにより、センサー X/Y/Z 軸と機体の前後左右上下の対応が変わります。正方向の規約は右手系の Z 軸正方向から見た反時計回りです。時計回りを正として使う機体では、`src/main.cpp` の `YAW_DIRECTION_SIGN` を `-1.0f` に変更します。

## トラブルシューティング

- **センサーが見つからない:** `3V3`/`VIN` と `GND`、`SDA=GPIO6 (D4)`、`SCL=GPIO7 (D5)` を確認します。電源入力仕様と I2C アドレス設定も確認し、SDA/SCL が交差していないか確認してください。起動後は 3 秒ごとに再初期化を試します。
- **PlatformIO でライブラリが取得できない:** ネットワーク接続を確認し、`platformio.ini` の依存名が `adafruit/Adafruit BNO055@^1.6.4` であること、プロジェクト環境が `seeed_xiao_esp32c3` になっていることを確認してから再度 Build します。
- **書き込みできない:** データ通信対応の USB-C ケーブルか確認し、シリアルモニターなどポートを使用中のアプリを閉じます。認識しない場合は XIAO ESP32C3 の `B`（BOOT）ボタンを押しながら接続・リセットしてダウンロードモードに入れます。
- **yaw が逆方向:** `src/main.cpp` の `YAW_DIRECTION_SIGN` を `1.0f` から `-1.0f` に変更します。取り付け方向によって軸自体が異なる場合は、基板の軸向きも確認してください。
