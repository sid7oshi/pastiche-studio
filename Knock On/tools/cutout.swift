// cutout: real-photo cut-outs for KNOCK-ON (Apple Vision foreground mask, on-device, no model download).
//   build:  bash tools/build_cutout.sh            (works around the CommandLineTools "redefinition of module SwiftBridging" bug)
//   use:    tools/cutout <in.jpg> <out.png>      → RGBA PNG, background transparent, cropped to the subject (exit 1 if none found)
//   then:   ffmpeg -i out.png -vf scale=-2:1100 -pix_fmt rgba public/img/<name>.png, and log the source photo in assets/REGISTRY.md
import AppKit
import CoreImage
import Vision

let args = CommandLine.arguments
guard args.count == 3 else { FileHandle.standardError.write("usage: cutout <in> <out.png>\n".data(using: .utf8)!); exit(2) }
guard let src = CIImage(contentsOf: URL(fileURLWithPath: args[1])) else { FileHandle.standardError.write("cannot read \(args[1])\n".data(using: .utf8)!); exit(1) }
let handler = VNImageRequestHandler(ciImage: src)
let req = VNGenerateForegroundInstanceMaskRequest()
do { try handler.perform([req]) } catch { FileHandle.standardError.write("vision: \(error)\n".data(using: .utf8)!); exit(1) }
guard let obs = req.results?.first, !obs.allInstances.isEmpty else { FileHandle.standardError.write("no foreground found\n".data(using: .utf8)!); exit(1) }
let buf = try obs.generateMaskedImage(ofInstances: obs.allInstances, from: handler, croppedToInstancesExtent: true)
let out = CIImage(cvPixelBuffer: buf)
let ctx = CIContext()
guard let cs = CGColorSpace(name: CGColorSpace.sRGB) else { exit(1) }
try ctx.writePNGRepresentation(of: out, to: URL(fileURLWithPath: args[2]), format: .RGBA8, colorSpace: cs)
print("\(args[2]) \(Int(out.extent.width))x\(Int(out.extent.height)) instances=\(obs.allInstances.count)")
