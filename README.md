# ESP32 GY-BNO055（BNO055）ヨー角テスト

## 目的

ESP32 Dev ModuleとGY-BNO055（BNO055）をI2C接続し、NDOFモードの姿勢クォータニオンからヨー・ピッチ・ロールを計算してUSBシリアルへCSV出力するテストプロジェクトです。起動時の向きをヨー0度とし、シリアルから `z` を送ると、その時点の向きを新しい0度にします。`yaw_unwrapped_deg` は0度境界をまたいだ回転を連続値で確認するための列です。

ヨー角の座標系はセンサー座標系のZ軸まわり、右手系です。センサーのZ軸正方向から見て反時計回りを正とします。センサーの取り付け方向や搭載姿勢によって機体上の「ヨー」と一致する軸・符号は変わります。回転方向が逆なら `src/main.cpp` の `YAW_DIRECTION_SIGN` を `-1.0f` に変更してください。

## 使用部品

- ESP32 Dev Module
- GY-BNO055（BNO055搭載I2Cブレークアウトボード）
- USBデータ通信対応ケーブル
- VS CodeとPlatformIO IDE拡張機能

## 配線

| XIAO ESP32C3 | GY-BNO055 |
|---|---|
| 3V3 | VIN（基板印字 `UIN`）または 3V3 |
| GND | GND |
| GPIO6 (D4) | SDA（基板印字 `SDA\Tx`） |
| GPIO7 (D5) | SCL（基板印字 `SCL\Rx`） |

電源ピンの接続先は必ず基板の仕様に従ってください。SDA/SCLのピンは `src/main.cpp` の `SDA_PIN` / `SCL_PIN` で変更できます。I2Cアドレスは一般的な `0x28` と `0x29` の両方を試します。

## VS Code / PlatformIOでの準備

1. VS Codeを起動し、Extensionsから **PlatformIO IDE** をインストールします。
2. PlatformIO Homeを開いて **New Project** を選びます。
3. プロジェクト名を入力し、Boardに **Espressif ESP32 Dev Module**（`esp32dev`）を選び、Frameworkに **Arduino** を選択して作成します。
4. プロジェクト内の `platformio.ini` をこのプロジェクトの `platformio.ini` に置き換えます。
5. `src/main.cpp` をこのプロジェクトの `src/main.cpp` に置き換えます。Pythonシリアルリーダーを使う場合は `tools/read_yaw.py` も同じ配置で追加します。
6. PlatformIOは `platformio.ini` の `lib_deps` からAdafruit BNO055およびその依存ライブラリを解決します。

## Build、Upload、Serial Monitor

USBでESP32をPCへ接続します。PlatformIOのProject Tasksから **Build** を実行してコンパイルし、**Upload** で書き込みます。**Monitor** を開き、速度が115200 baudであることを確認してください。設定ファイルにも `monitor_speed = 115200` が指定されています。

CLIを使う場合、プロジェクトのルートディレクトリで実行します。

```sh
pio run
pio run --target upload
pio device monitor --baud 115200
```

シリアルモニターで `z` を送信すると現在方向が新しい0度になり、`# Yaw zero updated` が表示されます。モニターの送信設定が改行付きでも、`z` 以外の文字は無視されます。

## Windows / WSL2のシリアルポート

- WindowsではPlatformIOのデバイスリストまたはデバイスマネージャーでESP32のCOMポートを確認し、`pio device monitor --port COM3 --baud 115200` のように実際のポート名を指定します。COM番号は環境に合わせてください。
- Windows上のVS Code/PlatformIOは、Windows側で認識されたCOMポートを使用できます。ポートを別アプリが開いている場合は先に閉じます。
- WSL2からUSBシリアルを使う場合、USBデバイスは通常そのままWSL内に現れません。Windows側でusbipd-winを使ってUSBデバイスをWSLへattachし、WSL内に `/dev/ttyUSB0` または `/dev/ttyACM0` が見えることを確認してください。WSLディストリビューション、usbipd-win、USBデバイスの権限設定が必要です。接続・切断後はデバイス名が変わる場合があります。
- WSL/UbuntuでPythonリーダーを使う場合:

```sh
python3 -m pip install pyserial
python3 tools/read_yaw.py --port /dev/ttyUSB0 --baudrate 115200
```

`/dev/ttyACM0` の場合は `--port /dev/ttyACM0` を指定します。デバイスを開けない場合は、ポート名とユーザーのシリアルデバイス権限を確認し、必要ならログインし直してください。

## 出力形式

起動時に次のヘッダーを1回出力します。`#` で始まる行はデバッグ情報で、CSVデータではありません。

```text
timestamp_ms,yaw_deg,yaw_unwrapped_deg,pitch_deg,roll_deg,status
1020,0.42,0.42,-0.15,1.03,3
1040,1.15,1.15,-0.14,1.01,3
1060,2.38,2.38,-0.16,1.02,3
```

出力は約50Hzを目安とします。`yaw_deg` は起動時または最後に `z` を受信した向きからの相対角で、0以上360未満です。`yaw_unwrapped_deg` はその相対角を連続値にしたものです。`status` はBNO08xのデータ精度で、一般に0=Unreliable、1=Low、2=Medium、3=Highです。精度が低い場合は、センサーを静止させてキャリブレーションが進むか確認してください。

## 動作確認手順と合格条件

1. センサーを動かさずにシリアル出力を確認します。静止中にヨーが大きく飛ばないことを確認します。
2. `z` を送信し、`# Yaw zero updated` の後に `yaw_deg` が0度付近になることを確認します。
3. 水平面上で機体を時計回りに約90度回転させ、変化量が約90度か確認します。
4. 同じ方向へ約180度、270度、360度と回転させ、それぞれのおよその変化を確認します。360度後は `yaw_deg` が開始角付近へ戻り、`yaw_unwrapped_deg` は360度付近まで連続して増えるはずです。
5. 逆方向にも回転させ、`yaw_unwrapped_deg` が連続して減少することを確認します。
6. 再度 `z` を送り、新しい現在方向が0度になることを確認します。
7. CSVに `NaN`、`Infinity`、不正な数値が出ていないことを確認します。

まず±5度を暫定合格範囲とします。試験時にはstatus、センサーの固定状態、周囲の磁気環境も記録してください。合格の目安は、静止時に大きく飛ばないこと、90/180/270/360度回転が概ね一致すること、unwrap値が連続すること、ゼロ設定が機能することです。

## レポートの選択と磁気環境

このテストは **Rotation Vector** を使います。Rotation Vectorは磁気センサーを含む姿勢推定に基づくため、地磁気を基準とする絶対方位を得る用途に向きます。一方、**Game Rotation Vector** は磁気センサーを使わないため、短時間の滑らかな姿勢変化を優先する用途に向きますが、yawの絶対方位は時間とともにドリフトします。このテストの目的が地磁気基準のヨー確認なので、現在のレポートはRotation Vectorです。

磁気センサーはモーター、モーター電流が流れる電源線、磁石、スピーカー、鉄製部品などの影響を受けます。IMUをこれらからできるだけ離し、配線や搭載位置を変えた場合は再キャリブレーションして確認してください。機体の実際の制御に使う前に、搭載状態のままで十分な試験を行ってください。

センサー基板の向きにより、センサーX/Y/Z軸と機体の前後左右上下の対応が変わります。センサーを固定した状態で機体の向きを変え、どの軸が動くかを確認してください。正方向の規約は右手系のZ軸正方向から見た反時計回りです。時計回りを正として使う機体では、`src/main.cpp` の `YAW_DIRECTION_SIGN` を `-1.0f` に変更します。

## トラブルシューティング

- **センサーが見つからない:** VIN/3.3VとGND、SDA=GPIO21、SCL=GPIO22を確認します。ボードの電源入力仕様とI2Cアドレス設定も確認し、SDA/SCLが交差していないか確認してください。起動後は3秒ごとに再初期化を試します。
- **PlatformIOでライブラリが取得できない:** ネットワーク接続を確認し、`platformio.ini` の依存名が `adafruit/Adafruit BNO055@^1.6.4` であることを確認してから再度Buildします。PlatformIOのプロジェクト環境が `esp32dev` になっているかも確認してください。
- **書き込みできない:** COMポートを選び、シリアルモニターなどポートを使用中のアプリを閉じます。必要に応じてUSBケーブル、USBポート、ボードのBOOTボタン操作を確認してください。
- **yawが逆方向:** `src/main.cpp` の `YAW_DIRECTION_SIGN` を `1.0f` から `-1.0f` に変更します。取り付け方向によって軸自体が異なる場合は、基板の軸向きも確認してください。
