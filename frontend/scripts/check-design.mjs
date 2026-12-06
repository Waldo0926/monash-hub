/**
 * Lightweight frontend design regression check for CI.
 *
 * Keeps the design system consistent as new pages and components land:
 * - No `transition: all` (name explicit properties instead).
 * - No `text-transform: uppercase` outside text inputs (keep UI labels in sentence case).
 * - No decorative `.eyebrow` or `.kicker` heading classes.
 * - No raw CSS hex colours outside tokens.css, GoogleSignIn brand SVG, or @media print blocks.
 */
import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = fileURLToPath(new URL('..', import.meta.url))
const DIRS = ['assets/css', 'components', 'layouts', 'pages']

const HEX_ALLOWLIST = new Set([
  'assets/css/tokens.css',
  'components/GoogleSignIn.vue'
])

function walk(dir) {
  const out = []
  for (const name of readdirSync(dir)) {
    const full = join(dir, name)
    const st = statSync(full)
    if (st.isDirectory()) out.push(...walk(full))
    else if (name.endsWith('.vue') || name.endsWith('.css')) out.push(full)
  }
  return out
}

function extractCss(filePath, content) {
  if (filePath.endsWith('.css')) return [{ offset: 1, text: content }]
  const blocks = []
  const re = /<style[^>]*>([\s\S]*?)<\/style>/g
  let match
  while ((match = re.exec(content)) !== null) {
    const before = content.slice(0, match.index)
    const offset = before.split('\n').length
    blocks.push({ offset, text: match[1] })
  }
  return blocks
}

const issues = []
let filesChecked = 0

for (const sub of DIRS) {
  for (const filePath of walk(join(ROOT, sub))) {
    filesChecked++
    const rel = relative(ROOT, filePath).replace(/\\/g, '/')
    const content = readFileSync(filePath, 'utf8')
    const blocks = extractCss(filePath, content)

    for (const block of blocks) {
      const lines = block.text.split('\n')
      let inPrint = false
      let printDepth = 0

      for (let i = 0; i < lines.length; i++) {
        const line = lines[i]
        const lineNo = block.offset + i

        if (/@media\s+print\b/.test(line)) {
          inPrint = true
          printDepth = 0
        }
        if (inPrint) {
          printDepth += (line.match(/\{/g) || []).length
          printDepth -= (line.match(/\}/g) || []).length
          if (printDepth <= 0 && line.includes('}')) inPrint = false
        }

        if (/transition\s*:\s*all\b/.test(line)) {
          issues.push(`${rel}:${lineNo}: avoid "transition: all"; name explicit CSS properties`)
        }

        if (/text-transform\s*:\s*uppercase\b/.test(line)) {
          const context = lines.slice(Math.max(0, i - 3), i + 1).join(' ')
          if (!/input|\.code-input|\.composer-code/i.test(context)) {
            issues.push(`${rel}:${lineNo}: avoid "text-transform: uppercase" on labels or headers`)
          }
        }

        if (/^\s*\.(?:eyebrow|kicker)\b/.test(line)) {
          issues.push(`${rel}:${lineNo}: avoid decorative .eyebrow / .kicker pre-heading styles`)
        }

        if (!inPrint && !HEX_ALLOWLIST.has(rel)) {
          const cleaned = line
            .replace(/\/\*[\s\S]*?\*\//g, '')
            .replace(/url\([^)]*\)/g, '')
          const hexMatch = cleaned.match(/#[0-9a-fA-F]{3,8}\b/)
          if (hexMatch) {
            issues.push(`${rel}:${lineNo}: raw colour ${hexMatch[0]} found; define and reference a token in assets/css/tokens.css`)
          }
        }
      }
    }
  }
}

console.log(`Design check: ${filesChecked} files scanned, ${issues.length} issue(s) found.`)
if (issues.length) {
  console.error(issues.join('\n'))
  process.exitCode = 1
}
