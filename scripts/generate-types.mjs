// Writes every schema's types into one TypeScript module, so shared types (LatLng) appear once.
import { readdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { compile } from 'json-schema-to-typescript';

const [schemaDir, outFile] = process.argv.slice(2);
if (!schemaDir || !outFile) {
  throw new Error('generate-types: usage: generate-types.mjs <schema-dir> <out-file>');
}

const files = (await readdir(schemaDir)).filter((name) => name.endsWith('.schema.json')).sort();
const root = {
  title: 'BirdingSchema',
  $defs: Object.fromEntries(files.map((name) => [name.replace('.schema.json', ''), { $ref: name }])),
};

const banner = '/* Generated from schema/ by scripts/generate-types.mjs. Do not edit. */';
const source = await compile(root, 'BirdingSchema', {
  cwd: schemaDir,
  bannerComment: banner,
  unreachableDefinitions: true,
  additionalProperties: false,
  ignoreMinAndMaxItems: true,
  format: true,
});
const withoutRoot = source.replace(/export interface BirdingSchema \{[^}]*\}\n?/, '');
await writeFile(outFile, withoutRoot);
