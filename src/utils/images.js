/**
 * Verkleinert ein Foto vor dem Hochladen (spart Datenvolumen, schneller am Handy).
 * Die EXIF-Drehung wird dabei angewendet, damit das Foto aufrecht ankommt.
 * @returns {Promise<Blob>} JPEG mit höchstens maxSide Pixeln an der längsten Seite
 */
export async function downscaleImage(file, maxSide = 2000, quality = 0.9) {
  let bitmap
  try {
    bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' })
  } catch {
    return file // unbekanntes Format: unverändert senden, der Server prüft es
  }
  const scale = Math.min(1, maxSide / Math.max(bitmap.width, bitmap.height))
  if (scale === 1 && file.type === 'image/jpeg') {
    bitmap.close()
    return file
  }
  const canvas = document.createElement('canvas')
  canvas.width = Math.round(bitmap.width * scale)
  canvas.height = Math.round(bitmap.height * scale)
  canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height)
  bitmap.close()
  return new Promise((resolve) => canvas.toBlob((blob) => resolve(blob ?? file), 'image/jpeg', quality))
}

/**
 * Zeichenfläche als PNG: Striche immer dunkel auf Weiß (auch wenn im Dark Mode hell gezeichnet),
 * damit die Erkennung klaren Kontrast hat.
 */
export function canvasToPng(canvas, strokeColor = '#1b2430') {
  // 1. Striche in Tintenfarbe umfärben (source-in behält nur die gezeichneten Pixel)
  const ink = document.createElement('canvas')
  ink.width = canvas.width
  ink.height = canvas.height
  const inkCtx = ink.getContext('2d')
  inkCtx.drawImage(canvas, 0, 0)
  inkCtx.globalCompositeOperation = 'source-in'
  inkCtx.fillStyle = strokeColor
  inkCtx.fillRect(0, 0, ink.width, ink.height)

  // 2. Auf weißen Hintergrund legen
  const out = document.createElement('canvas')
  out.width = canvas.width
  out.height = canvas.height
  const ctx = out.getContext('2d')
  ctx.fillStyle = '#ffffff'
  ctx.fillRect(0, 0, out.width, out.height)
  ctx.drawImage(ink, 0, 0)
  return new Promise((resolve) => out.toBlob(resolve, 'image/png'))
}
