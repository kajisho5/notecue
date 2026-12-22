// swift-tools-version: 6.2
import PackageDescription

// 画面を持たない部分（pptx の読み取り、保存、めくり、タイマー）。
// iOS のアプリから使い、Linux でも `swift test` で確かめられる。
let package = Package(
    name: "NoteCueCore",
    platforms: [.iOS(.v26), .macOS(.v15)],
    products: [
        .library(name: "NoteCueCore", targets: ["NoteCueCore"])
    ],
    dependencies: [
        .package(url: "https://github.com/weichsel/ZIPFoundation.git", exact: "0.9.21")
    ],
    targets: [
        .target(
            name: "NoteCueCore",
            dependencies: [.product(name: "ZIPFoundation", package: "ZIPFoundation")]
        ),
        .testTarget(
            name: "NoteCueCoreTests",
            dependencies: ["NoteCueCore"],
            resources: [.copy("Fixtures")]
        ),
    ]
)
