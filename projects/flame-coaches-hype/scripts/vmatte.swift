// vmatte: Apple Vision person mattes, no model download.
// usage: vmatte all <in_dir> <out_dir>        -> <name>.png combined person matte (accurate), image-sized
//        vmatte inst <in_dir> <out_dir>       -> <name>_i<k>.png one matte per person instance (up to 4)
import Foundation
import Vision
import CoreImage
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count == 4 else { print("usage: vmatte all|inst in out"); exit(1) }
let mode = args[1], inDir = URL(fileURLWithPath: args[2]), outDir = URL(fileURLWithPath: args[3])
try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
let ctx = CIContext()
let files = try FileManager.default.contentsOfDirectory(at: inDir, includingPropertiesForKeys: nil)
    .filter { ["png", "jpg"].contains($0.pathExtension.lowercased()) }.sorted { $0.path < $1.path }

func writePNG(_ pb: CVPixelBuffer, w: Int, h: Int, to url: URL) {
    var ci = CIImage(cvPixelBuffer: pb)
    let sx = CGFloat(w) / ci.extent.width, sy = CGFloat(h) / ci.extent.height
    if abs(sx - 1) > 0.001 || abs(sy - 1) > 0.001 {
        ci = ci.transformed(by: CGAffineTransform(scaleX: sx, y: sy))
    }
    let gray = CGColorSpaceCreateDeviceGray()
    guard let cg = ctx.createCGImage(ci, from: CGRect(x: 0, y: 0, width: w, height: h), format: .L8, colorSpace: gray) else { return }
    let dst = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dst, cg, nil); CGImageDestinationFinalize(dst)
}

for f in files {
    guard let src = CGImageSourceCreateWithURL(f as CFURL, nil), let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { continue }
    let w = img.width, h = img.height, name = f.deletingPathExtension().lastPathComponent
    let handler = VNImageRequestHandler(cgImage: img, options: [:])
    if mode == "all" {
        let r = VNGeneratePersonSegmentationRequest(); r.qualityLevel = .accurate; r.outputPixelFormat = kCVPixelFormatType_OneComponent8
        try? handler.perform([r])
        if let pb = r.results?.first?.pixelBuffer { writePNG(pb, w: w, h: h, to: outDir.appendingPathComponent(name + ".png")) }
    } else {
        let r = VNGeneratePersonInstanceMaskRequest()
        try? handler.perform([r])
        if let obs = r.results?.first {
            for k in obs.allInstances {
                if let pb = try? obs.generateScaledMaskForImage(forInstances: IndexSet(integer: k), from: handler) {
                    writePNG(pb, w: w, h: h, to: outDir.appendingPathComponent("\(name)_i\(k).png"))
                }
            }
        }
    }
}
print("done \(files.count)")
