const fs = require('node:fs');
const { chromium } = require(process.argv[2] + '/playwright');
(async () => {
  const browser = await chromium.launch({channel:'msedge',headless:true});
  const page = await browser.newPage({viewport:{width:768,height:900}});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('file:///D:/TFG/docs/06_modelos_y_variable_objetivo/mapa_constructos_pls/mapa_constructos.html');
  const frame = page.frameLocator('iframe');
  const board = frame.locator('.node-board');
  await board.waitFor();
  const buttons = frame.locator('.node-slot button');
  if (await buttons.count() !== 10) throw Error('Se esperaban10 nodos');
  await buttons.nth(1).click();
  if (!(await frame.locator('.node-detail').innerText()).includes('Contexto personal previo')) throw Error('Seleccion no actualiza detalle');
  const before = await buttons.nth(1).boundingBox();
  await buttons.nth(1).press('ArrowRight');
  const after = await buttons.nth(1).boundingBox();
  if (Math.abs(after.x - before.x - 12) > 1) throw Error('Movimiento por teclado incorrecto');
  await buttons.nth(1).press('ArrowLeft');
  const b = await buttons.nth(1).boundingBox();
  await page.mouse.move(b.x+b.width/2,b.y+b.height/2);
  await page.mouse.down();
  await page.mouse.move(b.x+b.width/2+30,b.y+b.height/2+12,{steps:5});
  await page.mouse.up();
  const moved = await buttons.nth(1).boundingBox();
  if (Math.abs(moved.x - b.x - 30)>1) throw Error('Arrastre no cambia posicion');
  await page.setViewportSize({width:352,height:1000});
  await page.waitForTimeout(100);
  const bounds = await board.boundingBox();
  const boxes = await buttons.evaluateAll(els => els.map(el => {
    const r=el.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom};
  }));
  for (const r of boxes) if (r.x<0 || r.right>320+1) throw Error('Nodo recortado a320px');
  for (let i=0;i<boxes.length;i++) for (let j=i+1;j<boxes.length;j++) {
    const a=boxes[i],b=boxes[j];
    if (a.x<b.right && a.right>b.x && a.y<b.bottom && a.bottom>b.y) throw Error('Nodos superpuestos');
  }
  if (await frame.locator('svg line, svg path, canvas').count()) throw Error('El mapa no debe representar relaciones');
  if (errors.length) throw Error(errors.join('\n'));
  await page.screenshot({path:'D:/TFG/tmp/construct_nodes_mobile.png',fullPage:true});
  const report={nodes:10,selection:true,keyboard:true,drag:true,narrow_layout:true,relations:0,page_errors:errors};
  fs.writeFileSync('D:/TFG/docs/06_modelos_y_variable_objetivo/mapa_constructos_pls/GRAPH_CHECK.json',JSON.stringify(report,null,2));
  console.log(JSON.stringify(report));
  await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
