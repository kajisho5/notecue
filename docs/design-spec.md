# NoteCue 詳細設計書（承認待ち）

2026-12-17 時点。パワポ（pptx）を入れると、発表者ノートを手元の iPhone・iPad で大きく読めるカンペアプリ。
**実装はまだ承認されていない。** 状況は `docs/HANDOFF.md` を先に読むこと。

## 1. 持ち主が決めたこと

- 使う人：話す本人が、演台に置いた iPhone・iPad で見る
- 最初のバージョンは pptx だけ。Keynote は次のバージョン
- ノートの文字が主役。スライドの絵は小さな目印（崩れても、今どのページか分かればよい）
- App Store で買い切り（有料アプリ）。金額は未定
- 日本語と英語に対応
- プライバシーポリシーは seventh-well.com に置く
- リポは `kajisho5/notecue`、アプリ名は「NoteCue」
- **iPhone Duo（折りたたみ）の設計を最初から入れる**
- デザインは「おまかせ」。**一般の人に分かりやすく**

## 2. 要件

### 入れるもの（バージョン 1.0）

1. 取り込み：ファイルアプリから選ぶ／ほかのアプリの共有メニューから「NoteCue で開く」／iPad はドラッグ＆ドロップ
2. 資料の一覧：取り込んだ資料をアプリ内に保存。名前・枚数・最後に開いた日。削除と名前の変更
3. カンペ表示：今のスライドのノートを大きく表示。スライド番号・題名・小さな絵。次のスライドの出だし
4. めくる：ボタン、スワイプ、Bluetooth のキーボードやクリッカー（矢印キー・スペース）。ジェスチャだけの操作は作らない
5. 文字の大きさ：表示中に変えられる。iPhone の文字サイズ設定（Dynamic Type）にも従う
6. 時間：経過時間。持ち時間を入れた場合は残り時間。残り2分で「あと2分」とオレンジ、超過で「＋0:35 超過」と赤（色だけに頼らず文字でも出す）
7. 画面を消さない：カンペ表示中は自動ロックを止める
8. 非表示スライド：飛ばす／出すを選べる（初期値は飛ばす）
9. ノートが空のスライド：「このスライドにノートはありません」と題名を表示
10. サンプルで試す：架空の資料を1つ同梱（初回の案内と App Store 審査用）
11. ライト／ダーク：iPhone の設定に従う。アプリ内の切り替えは作らない
12. 対応端末：iPhone、iPhone Duo（外側・内側、開いた状態・半分折った状態）、iPad。縦・横の両方

### 入れないもの（バージョン 1.0）

- Keynote（.key）の読み込み
- ノートの編集、pptx の書き出し
- PC 側のスライド送りとの連動（カンペは自分の手でめくる）
- 外部モニター出力、自動スクロール、音声に合わせた送り
- アカウント、クラウド同期、広告、解析

## 3. 技術選定

| 候補 | 軽さ | 配布サイズ | 作りやすさ | 対応OS | 将来性 | AIでの書きやすさ |
|---|---|---|---|---|---|---|
| **Swift＋SwiftUI**（採用案） | ◎ | ◎ 数MB | ○ | iPhone・iPad・Duo | ◎ Apple 標準 | ○ |
| React Native（Expo） | ○ | △ 数十MB | ○ | iPhone・iPad・Android | ○ | ◎ |
| PWA（React） | ○ | ◎ | ◎ | ブラウザ | ○ | ◎ |

理由：App Store の有料アプリとして出せる（PWA は不可）。ファイルアプリ・共有メニュー・iPhone Duo への対応が標準の部品でできる。Android の予定がない。

| 部品 | バージョン | 根拠 |
|---|---|---|
| Xcode | 27.2（2026-10-29 公開。27.3 は RC なので使わない） | https://developer.apple.com/news/releases/ |
| Swift | 6.4 | https://developer.apple.com/documentation/xcode-release-notes/xcode-27_1-release-notes |
| 画面 | SwiftUI（iOS 27 SDK） | 同上 |
| zip の展開 | ZIPFoundation 0.9.x（MIT） | https://github.com/weichsel/ZIPFoundation/releases |
| XML の解析 | Foundation の XMLParser（標準） | 追加ライブラリなし |
| プロジェクト生成 | XcodeGen | kajisho5/runway `docs/playbook.md` |

- 情報の食い違い：ZIPFoundation の最新は GitHub のリリース一覧では 0.9.19、CocoaPods のページでは 0.9.20。実装時に GitHub のタグで確定する
- 未確認：Xcode 27.2 に入っている Swift のバージョン（27.1 は 6.4 と公式に記載）。GitHub Actions の macOS ランナーの Xcode のバージョン。Xcode 27 で指定できる最低 OS（iOS 26 以上を予定）
- **着手前に、上の表を公式ページで確かめ直すこと**（記憶で決めない）

## 4. pptx からノートを読む方法

pptx は公開仕様の zip＋XML。

1. `ppt/presentation.xml` の `sldIdLst` でスライドの順番を得る
2. `ppt/_rels/presentation.xml.rels` で各スライドのファイルを引く
3. 各スライドの `_rels` から `notesSlide` を引く
4. `ppt/notesSlides/notesSlideN.xml` の本文プレースホルダー（`type="body"`）から段落（`a:p`）・文字（`a:t`）・改行（`a:br`）を取り出す
5. スライドの題名はタイトルのプレースホルダーから。非表示は `show="0"`

### スライドの小さな絵（未確認・試作で決める）

pptx の中にスライドごとの画像は入っていない（1枚目の縮小画像だけ入っている場合がある）。iPhone には pptx を正確に絵にする公式の仕組みもない。

- 第1候補：iOS 標準のプレビュー機能で pptx を描かせ、1枚ずつ縮小画像にする（スライド単位で切り出せるか、崩れの程度は未確認）
- 第2候補：題名とスライド内の一番大きい画像だけで「目印」を自前で描く
- どちらも無理なスライドは、番号と題名だけ出す

### Keynote（次のバージョン）

- .key の中身は Apple が仕様を公開していない形式（IWA）。有志の解析はある
- Apple が公開仕様の「Keynote Interchange Format（.keyx）」を出している（1.0 はベータ）: https://developer.apple.com/documentation/keynoteinterchangeformat
- 未確認：.keyx に発表者ノートの本文が入るか、iPhone の Keynote から書き出せるか

## 5. 画面構成

| ID | 画面 | 内容 |
|---|---|---|
| S-01 | 資料の一覧 | 取り込んだ資料。「＋」で取り込み。空のときは「パワポを選ぶ」「サンプルで試す」 |
| S-02 | カンペ表示 | 主役の画面 |
| S-03 | 表示の調整（シート） | 文字の大きさ、行間、持ち時間、非表示スライドの扱い |
| S-04 | 設定 | 使い方、プライバシーポリシー、バージョン、ライセンス表示 |
| S-05 | スライド一覧（シート） | 全スライドの番号・題名・絵。選んで飛ぶ |

状態：読み込み中／読めないファイル（パスワード付き、壊れている、古い ppt 形式）／ノートが1つもない資料／ノートが空のスライド／時間の残りわずか・超過。エラーは直し方が分かる文にする（例：「このファイルはパスワードで保護されています。パワポでパスワードを外して保存し直してください」）。

端末ごとの構成：
- iPhone、iPhone Duo の外側：1画面ずつ（一覧 → カンペ表示）
- iPad、iPhone Duo の内側：左にスライド一覧、右にノートの2列
- iPhone Duo の半分折った状態：折り目（中央）に見出し・ボタン・絵をかけない。左右を均等に分ける

## 6. 部品分割

- `LibraryView`（S-01）／`DeckRow`／`EmptyLibraryView`／`ImportErrorView`
- `PrompterView`（S-02）／`NoteTextView`／`SlideBadge`（番号・題名・絵）／`NextPeek`（次の出だし）／`TimerLabel`／`PageControls`
- `DisplaySheet`（S-03）／`SlideListSheet`（S-05）／`SettingsView`（S-04）

## 7. 状態管理

- `LibraryStore`（@Observable）：資料の一覧、取り込み、削除
- `PrompterModel`（@Observable）：今の位置、めくり、経過時間、持ち時間
- `DisplaySettings`（@AppStorage）：文字の大きさ、行間、非表示スライドの扱い
- 取り込みは `PptxImporter`（画面と切り離した処理。単体テストを書く）

## 8. データ構造

```swift
struct Deck: Codable, Identifiable {
  var id: UUID
  var title: String          // ファイル名から。変更可
  var importedAt: Date
  var lastOpenedAt: Date?
  var lastSlideIndex: Int    // 続きから開く
  var targetSeconds: Int?    // 持ち時間（任意）
  var slides: [Slide]
}
struct Slide: Codable, Identifiable {
  var id: Int                // 並び順
  var title: String?
  var isHidden: Bool
  var notes: [NoteParagraph] // 空ならノートなし
  var thumbnailFile: String? // 小さな絵。なければ nil
}
struct NoteParagraph: Codable { var text: String; var isBold: Bool }
```

保存先はアプリ内（Application Support）。資料ごとに `deck.json` と絵のフォルダ。元の pptx は保存しない。端末の外には何も送らない。

## 9. フォルダ構成（予定）

```
notecue/
  README.md  CLAUDE.md  DESIGN.md  LICENSE  VERSION
  docs/            HANDOFF.md、design-spec.md
  design/          build.py（見本の生成）、mocks/
  iOS/
    project.yml    XcodeGen
    NoteCue/
      App/  Models/  Import/  Stores/  Views/  Resources/（Localizable.xcstrings、Sample.pptx、Assets）
    NoteCueTests/  取り込みのテスト（架空の pptx 数種）
  appstore/        listing.json（日・英の説明文）
  .github/workflows/  testflight.yml、appstore-prepare.yml
```

## 10. 配布

- Bundle ID：`io.github.kajisho5.notecue`
- TestFlight と App Store の準備は kajisho5/runway の仕組みで Claude 側が行う。審査に出すボタンだけ持ち主が押す
- 言語：主な言語は English (U.S.)、日本語も入れる
- 配る国：既存の有料アプリと同じく EU の27か国を除く予定
- プライバシー：データを集めない（App Store の申告は「収集なし」）
- プライバシーポリシー：seventh-well.com の下に日英1ページ（サイトへの置き方は未確認）

## 11. デザイン

仕事の図は「演台で、話しながら一瞬だけ目を落とす」。主役はノートの本文1つ。正常時は白黒だけで、時間が迫ったときだけ色を付ける。決まりは `DESIGN.md`。

カンペ表示（S-02）の3案を iPhone で描いた（`design/mocks/planA.png`・`planB.png`・`planC.png`）。

| 案 | 図 | 向く人 | 弱い所 |
|---|---|---|---|
| A めくる | 1スライド＝1枚の紙 | スライドごとに区切って話す人 | 長いノートは1枚の中でスクロールが要る |
| B 巻物 | 全部のノートが1本の台本 | 原稿を通しで読む人 | 今どのスライドかが A より分かりにくい |
| C 進行表 | 左に全体の流れ、右に今のノート | 時間配分を気にする人 | iPhone では本文の幅が狭い |

**A を軸にする**（おまかせの指示を受けた Claude の選択。持ち主の明示の選択ではない）。iPad と iPhone Duo の内側では、A の左にスライド一覧を足す。

## 12. 未確認事項

1. スライドの小さな絵を iOS 標準の機能で作れるか（試作で確認）
2. GitHub Actions の macOS ランナーの Xcode のバージョン
3. Xcode 27 で指定できる最低 OS
4. App Store での名前「NoteCue」の空き（Web 検索では同名は見つからなかった）
5. seventh-well.com へのプライバシーポリシーの置き方
6. 見本は iPhone のカンペ表示1画面だけ。ほかの画面、iPhone Duo、iPad、状態別の見本と、抜けの監査はまだ
