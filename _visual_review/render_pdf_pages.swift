import Foundation
import PDFKit
import AppKit

let args = CommandLine.arguments
guard args.count >= 4 else {
    fputs("usage: render_pdf_pages.swift input.pdf output_dir page_index...\n", stderr)
    exit(1)
}

let pdfURL = URL(fileURLWithPath: args[1])
let outDir = URL(fileURLWithPath: args[2], isDirectory: true)
guard let document = PDFDocument(url: pdfURL) else {
    fputs("cannot open pdf\n", stderr)
    exit(2)
}

try FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)

for pageArg in args.dropFirst(3) {
    guard let pageNumber = Int(pageArg), pageNumber >= 1, pageNumber <= document.pageCount,
          let page = document.page(at: pageNumber - 1) else {
        continue
    }
    let bounds = page.bounds(for: .mediaBox)
    let scale: CGFloat = 2.0
    let size = NSSize(width: bounds.width * scale, height: bounds.height * scale)
    let image = NSImage(size: size)
    image.lockFocus()
    guard let context = NSGraphicsContext.current?.cgContext else {
        image.unlockFocus()
        continue
    }
    context.setFillColor(NSColor.white.cgColor)
    context.fill(CGRect(origin: .zero, size: size))
    context.saveGState()
    context.scaleBy(x: scale, y: scale)
    page.draw(with: .mediaBox, to: context)
    context.restoreGState()
    image.unlockFocus()

    guard let tiff = image.tiffRepresentation,
          let rep = NSBitmapImageRep(data: tiff),
          let png = rep.representation(using: .png, properties: [:]) else {
        continue
    }
    let outURL = outDir.appendingPathComponent(String(format: "page_%02d.png", pageNumber))
    try png.write(to: outURL)
}

print("rendered \(args.count - 3) page(s)")
