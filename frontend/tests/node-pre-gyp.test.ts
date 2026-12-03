import { execFile } from 'node:child_process'
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { promisify } from 'node:util'
import { expect, it } from 'vitest'

const require = createRequire(import.meta.url)
const cli = join(dirname(require.resolve('@mapbox/node-pre-gyp/package.json')), 'bin', 'node-pre-gyp')
const run = promisify(execFile)

it('packages, tests and installs an addon archive with tar 8', async () => {
  const cwd = await mkdtemp(join(tmpdir(), 'monash-node-pre-gyp-'))
  const addon = join(cwd, 'native', 'fixture.node')
  const fixture = 'synthetic addon bytes'
  const cliArgs = { cwd, timeout: 5_000 }
  try {
    await mkdir(dirname(addon))
    await writeFile(addon, fixture)
    await writeFile(join(cwd, 'package.json'), JSON.stringify({
      name: 'archive-fixture',
      version: '1.0.0',
      main: 'index.js',
      binary: {
        module_name: 'fixture',
        module_path: './native',
        package_name: 'fixture.tar.gz',
        host: 'https://example.invalid/',
      },
    }))

    await run(process.execPath, [cli, 'package'], cliArgs)
    const archive = await readFile(join(cwd, 'build', 'stage', 'fixture.tar.gz'))

    // Electron skips loading the synthetic binary after testpackage has unpacked it.
    await rm(addon)
    await run(process.execPath, [cli, 'testpackage', '--runtime=electron', '--target=1.0.0'], cliArgs)
    expect(await readFile(addon, 'utf8')).toBe(fixture)

    const server = createServer((request, response) => {
      if (request.url === '/fixture.tar.gz') response.end(archive)
      else response.writeHead(404).end()
    })
    await new Promise<void>((resolve, reject) => {
      server.once('error', reject)
      server.listen(0, '127.0.0.1', resolve)
    })
    try {
      const address = server.address()
      if (!address || typeof address === 'string') throw new Error('Missing test server address')
      await rm(addon)
      await run(process.execPath, [cli, 'install'], {
        ...cliArgs,
        env: {
          ...process.env,
          http_proxy: '',
          HTTP_PROXY: '',
          npm_config_proxy: '',
          npm_config_fixture_binary_host_mirror: `http://127.0.0.1:${address.port}/`,
        },
      })
      expect(await readFile(addon, 'utf8')).toBe(fixture)
    } finally {
      await promisify(server.close.bind(server))()
    }
  } finally {
    await rm(cwd, { recursive: true, force: true })
  }
}, 20_000)
