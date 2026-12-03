/* Original node-pre-gyp excerpts are covered by the following license.

Copyright (c), Mapbox

All rights reserved.

Redistribution and use in source and binary forms, with or without modification,
are permitted provided that the following conditions are met:

    * Redistributions of source code must retain the above copyright notice,
      this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above copyright notice,
      this list of conditions and the following disclaimer in the documentation
      and/or other materials provided with the distribution.
    * Neither the name of node-pre-gyp nor the names of its contributors
      may be used to endorse or promote products derived from this software
      without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR
CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL,
EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR
PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF
LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING
NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
*/

import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'

// Temporary tar 8 migration for @mapbox/node-pre-gyp 2.0.3.
// The installed package retains its Mapbox copyright and BSD-3-Clause license.
// Remove this script and the override once the upstream migration ships:
// https://github.com/mapbox/node-pre-gyp/pull/1032
const require = createRequire(import.meta.url)
const manifest = require.resolve('@mapbox/node-pre-gyp/package.json')
if (JSON.parse(readFileSync(manifest, 'utf8')).version !== '2.0.3') {
  process.exit(0)
}

const changes = {
  'package.js': [
    [`      tar.create({`, `      return tar.create({`],
    [`      }, files, (err2) => {
        if (err2)  console.error('[' + package_json.name + '] ' + err2.message);
        else log.info('package', 'Binary staged at "' + tarball + '"');
        return callback(err2);
      });`, `      }, files).then(() => {
        log.info('package', 'Binary staged at "' + tarball + '"');
      });`],
    [`    }).catch((err) => {
      return callback(err);
    });`, `    }).then(() => callback(), callback);`],
  ],
  'install.js': [
    [`      dataStream.pipe(extract(targetDir, countExtractions))
        .on('error', (e) => {
          callback(e);
        })
        .on('close', () => {
          log.info('install', \`extracted file count: \${extractions}\`);
          callback();
        });`, `      extract({ input: dataStream }, targetDir, countExtractions)
        .then(() => {
          log.info('install', \`extracted file count: \${extractions}\`);
          callback();
        }, callback);`],
    [`      const dataStream = res.body;

      return new Promise((resolve, reject) => {
        let extractions = 0;
        const countExtractions = (entry) => {
          extractions += 1;
          log.info('install', \`unpacking \${entry.path}\`);
        };

        dataStream.pipe(extract(targetDir, countExtractions))
          .on('error', (e) => {
            reject(e);
          });
        dataStream.on('end', () => {
          resolve(\`extracted file count: \${extractions}\`);
        });
        dataStream.on('error', (e) => {
          reject(e);
        });
      });`, `      let extractions = 0;
      const countExtractions = (entry) => {
        extractions += 1;
        log.info('install', \`unpacking \${entry.path}\`);
      };
      return extract({ input: res.body }, targetDir, countExtractions)
        .then(() => \`extracted file count: \${extractions}\`);`],
    [`function extract(to, onentry) {
  return tar.extract({
    cwd: to,
    strip: 1,
    onentry
  });
}`, `function extract(source, to, onEntry) {
  return tar.extract({ ...source, cwd: to, strip: 1, onEntry });
}`],
    [`  fs.createReadStream(from).pipe(extract(targetDir, countExtractions))
    .on('close', afterExtract)
    .on('error', afterExtract);`, `  extract({ file: from }, targetDir, countExtractions)
    .then(() => afterExtract(), afterExtract);`],
  ],
  'testpackage.js': [
    ['        onentry: filter_func', '        onEntry: filter_func'],
  ],
}

const patchedFiles = Object.entries(changes).map(([name, edits]) => {
  const path = join(dirname(manifest), 'lib', name)
  const original = readFileSync(path, 'utf8')
  const patched = edits.reduce((source, [before, after]) => {
    if (source.includes(after)) return source
    if (source.split(before).length !== 2) {
      throw new Error(`Cannot apply the tar 8 patch to node-pre-gyp/lib/${name}`)
    }
    return source.replace(before, after)
  }, original)
  return { path, original, patched }
})

for (const { path, original, patched } of patchedFiles) {
  if (original !== patched) writeFileSync(path, patched)
}
