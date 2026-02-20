// generate_pdf.mjs — run with: node generate_pdf.mjs
import { execSync } from 'child_process'
import { existsSync } from 'fs'
import { resolve, dirname } from 'path'
import { fileURLToPath } from 'url'

const __dir = dirname(fileURLToPath(import.meta.url))
const htmlFile = resolve(__dir, 'ProofofSkill_Whitepaper.html')
const pdfOut = resolve(__dir, 'ProofofSkill_Whitepaper.pdf')

const chromePaths = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
]

const chrome = chromePaths.find(p => existsSync(p))
if (!chrome) { console.error('Chrome not found'); process.exit(1) }

console.log('🖨  Generating PDF with Chrome headless…')
console.log(`   Input : ${htmlFile}`)
console.log(`   Output: ${pdfOut}`)

execSync(`"${chrome}" \
  --headless=new \
  --disable-gpu \
  --no-sandbox \
  --print-to-pdf="${pdfOut}" \
  --print-to-pdf-no-header \
  --no-pdf-header-footer \
  "file://${htmlFile}"`, { stdio: 'inherit' })

console.log('\n✅ PDF saved to:', pdfOut)
