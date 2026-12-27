import fs from 'node:fs/promises';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
const deps = 'C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1210-742-0_26.1210.742.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const requireBundled = createRequire(`${deps}/_entry.cjs`);
const { FileBlob, SpreadsheetFile } = await import(pathToFileURL(requireBundled.resolve('@oai/artifact-tool')).href);
const dir = 'D:/TFG/docs/computed_formulas_20261212';
const source = `${dir}/${process.argv.includes('--final-preview')?'final_import_compatible.xlsx':'import_compatible.xlsx'}`;
const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(source));
if (process.argv.includes('--final-preview')) {
  for (const [label,range] of [['final_ras','J89:K89'],['final_targets','J105:K108'],['final_derived','J120:K128']]) {
    const blob = await workbook.render({sheetName:'Variables',range,scale:1,format:'png'});
    await fs.writeFile(`${dir}/${label}.png`,new Uint8Array(await blob.arrayBuffer()));
  }
  console.log('Final preserved workbook rendered');
} else if (process.argv.includes('--preview')) {
  const blob = await workbook.render({sheetName:'Variables',range:'J73:K79',scale:1.5,format:'png'});
  await fs.writeFile(`${dir}/before.png`, new Uint8Array(await blob.arrayBuffer()));
  console.log((await workbook.inspect({kind:'computedStyle',sheetId:'Variables',range:'K73:K74',maxChars:1500})).ndjson);
} else {
  const spec = JSON.parse(await fs.readFile(`${dir}/FORMULA_SPEC.json`,'utf8'));
  const sheet = workbook.worksheets.getItem('Variables');
  sheet.getRange('K:K').format.columnWidth = 100;
  for (const entry of spec.entries) {
    const cell = sheet.getRange(`K${entry.row}`);
    cell.values = [[entry.formula]];
    cell.format.wrapText = true;
    cell.format.verticalAlignment = 'top';
    const lines = entry.formula.split('\n').reduce((n,line)=>n+Math.max(1,Math.ceil(line.length/94)),0);
    sheet.getRange(`K${entry.row}`).format.rowHeight = Math.max(60,lines*17+10);
  }
  workbook.recalculate();
  console.log((await workbook.inspect({kind:'table',range:'Variables!K73:K79',maxChars:1200,tableMaxRows:7,tableMaxCols:1})).ndjson);
  const output = await SpreadsheetFile.exportXlsx(workbook);
  await output.save(`${dir}/artifact_authored.xlsx`);
  for (const [label,range] of [['scales','J73:K79'],['pending','J129:K136']]) {
    const blob = await workbook.render({sheetName:'Variables',range,scale:1.25,format:'png'});
    await fs.writeFile(`${dir}/${label}.png`,new Uint8Array(await blob.arrayBuffer()));
  }
  console.log(`Authored ${spec.entries.length} formula specifications`);
}
