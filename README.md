# NoteCue

パワポ（.pptx）の発表者ノートを、iPhone・iPad・iPhone Duo で大きく読むカンペアプリ。

- 設計書：[`docs/design-spec.md`](docs/design-spec.md)
- デザインの決まり：[`DESIGN.md`](DESIGN.md)
- 作業の引き継ぎ：[`docs/HANDOFF.md`](docs/HANDOFF.md)

## 中身

```
iOS/
  Core/            画面を持たない部分（pptx の読み取り、保存、めくり、タイマー）。Swift Package
  NoteCue/         アプリ本体（SwiftUI）
  NoteCueUITests/  シミュレータで全画面を開いて画面写真を撮るテスト
  project.yml      XcodeGen の設定（.xcodeproj はコミットしない）
  tools/           文面・色・サンプル資料を作るスクリプト
design/            画面の見本（SVG・PNG）とアイコンの案
docs/              設計書、引き継ぎ書、App Store の文面の下書き
```

## 確かめ方

Mac は要らない。GitHub Actions が、取り込みのテスト（Linux）と、シミュレータでのビルド・画面写真（Mac）を行う。

```bash
swift test --package-path iOS/Core     # 取り込み・めくり・タイマーのテスト（Linux でも動く）
python3 iOS/tools/strings.py           # 文面（日・英）を Localizable.xcstrings に書き出す
python3 iOS/tools/assets.py            # 色をアセットカタログに書き出す
python3 iOS/tools/make_samples.py      # 同梱のサンプル資料とテスト用の pptx を作る（中身は架空）
```

## 使っているもの

- Swift 6 ／ SwiftUI（iOS 26 以降）
- [ZIPFoundation](https://github.com/weichsel/ZIPFoundation) 0.9.21（MIT）
