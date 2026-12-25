// swift-tools-version: 6.2
import PackageDescription

let package = Package(
  name: "Orders",
  platforms: [.iOS(.v17), .macOS(.v14)],
  products: [.library(name: "Orders", targets: ["Orders"])],
  targets: [
    .target(name: "Orders"),
    .testTarget(name: "OrdersTests", dependencies: ["Orders"]),
  ]
)
