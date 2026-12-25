// The mock page of files/design/mock-shell/, filled with the example of its README.md and pressed through like a reader would.
// Every field the README names is used here (the last check counts them), so a later change of the page cannot lose one: mockups made before it still stand on it.
// Run after a change of anything in that folder: NODE_PATH=$(npm root -g) node tests/mock-shell.cjs
const {chromium} = require('playwright'), {execFile} = require('child_process'), assert = require('assert'), fs = require('fs'), http = require('http'), os = require('os'), path = require('path');
const shell = path.join(__dirname, '../files/design/mock-shell'), readme = fs.readFileSync(path.join(shell, 'README.md'), 'utf8');
const code = (title, lang) => readme.split(`\n## ${title}`)[1].split(`\`\`\`${lang}\n`)[1].split('```')[0];
const list = JSON.parse(code('`mocks.json`', 'json')), mock = JSON.parse(code('`12/mock.json`', 'json')), walk = code('The pictures and their boxes', 'js');

const FONTS = /^https:\/\/fonts\.(googleapis|gstatic)\.com\//;
let bad = 0;
const ok = (name, pass, got) => { if (!pass) bad++; console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}${pass ? '' : ' -> ' + JSON.stringify(got)}`); };
const same = (a, b) => { try { assert.deepStrictEqual(a, b); return true; } catch { return false; } };

// the made-up shop: the basket of today and the one with a coupon field, everything at a fixed place, so that the boxes are the same with every font
const basket = coupon => `<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>ตะกร้า</title><meta name="viewport" content="width=device-width, initial-scale=1">
<style>*{box-sizing:border-box}body{margin:0;height:780px;font:16px/1.5 sans-serif}body>*{position:absolute;left:16px;margin:0}h1{top:24px;font-size:24px}#code{top:260px;width:240px;height:48px}#use{left:272px;top:260px;width:102px;height:48px}#sum{top:332px;width:358px;height:56px}</style></head>
<body><h1>ตะกร้า</h1>${coupon ? '<input id="code" aria-label="คูปอง"><button id="use">ใช้</button>' : ''}<p id="sum" role="status"></p>
<script>const bill = +new URLSearchParams(location.search).get('case'), sum = document.querySelector('#sum'); sum.textContent = 'รวม ' + bill + ' บาท';
document.querySelector('#use')?.addEventListener('click', () => { const off = document.querySelector('#code').value === 'KIN50' && bill >= 300 ? 50 : 0; sum.textContent = off ? 'รวม ' + (bill - off) + ' บาท' : 'รวม ' + bill + ' บาท ต้องครบ 300 บาท'; });</script>
<script src="../back.js"></script></body></html>`;

const site = fs.mkdtempSync(path.join(os.tmpdir(), 'mock-shell-')), used = new Set();
const fields = x => { if (x && typeof x === 'object') for (const [k, v] of Object.entries(x)) { used.add(k); fields(v); } };
const put = (file, what) => { fields(what); fs.mkdirSync(path.dirname(path.join(site, file)), {recursive: true}); fs.writeFileSync(path.join(site, file), typeof what === 'string' ? what : JSON.stringify(what)); };
for (const f of ['index.html', 'back.js']) fs.copyFileSync(path.join(shell, f), path.join(site, f));
put('mocks.json', list); put('12/mock.json', mock); put('12/new.html', basket(true)); put('12/old.html', basket(false));
put('11/mock.json', {why: 'อ่านชื่อเมนูได้โดยไม่ต้องเพ่ง'});
put('old.html', '<!DOCTYPE html><meta charset="utf-8"><title>mock เก่า</title><h1>mock 1 ถึง 10</h1><p style="height:3000px"></p><h2 id="t9">อันที่ 9</h2>');
const kind = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.jpg': 'image/jpeg'};
const server = http.createServer((q, r) => {
  const file = path.join(site, path.normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\/$/, '/index.html'));
  fs.readFile(file, (e, data) => { r.writeHead(e ? 404 : 200, {'content-type': kind[path.extname(file)] || 'text/plain'}); r.end(e ? '' : data); });
});

(async () => {
  await new Promise(done => server.listen(0, '127.0.0.1', done));
  const at = `http://127.0.0.1:${server.address().port}/`;

  // the script of the README, letter for letter, only at the address of this test; one page is named by its whole address, like one of a test site
  put('walk.cjs', walk.replace('http://127.0.0.1:8000/', at).replace("'new.html?case=299'", `'${at}12/new.html?case=299'`));
  const said = await new Promise(done => execFile('node', ['walk.cjs'], {cwd: site, timeout: 20000}, (e, out, err) => done(e ? String(err || e) : out)));
  let guide; try { guide = JSON.parse(said); } catch { guide = said; }
  ok('the script of the README runs and prints the guide of its example', same(guide, mock.guide), guide);
  const screens = mock.guide.filter(s => s.img);
  ok('and takes a picture of every screen', screens.every(s => fs.existsSync(path.join(site, '12', s.img))), fs.readdirSync(path.join(site, '12')));

  const b = await chromium.launch();
  const open = async (width, height = 800, hash = '', more = {}) => {
    const p = await b.newPage({viewport: {width, height}, reducedMotion: 'reduce', ...more}); p.wrong = []; p.setDefaultTimeout(8000);
    p.on('pageerror', e => p.wrong.push(e.message));
    p.on('request', r => { if (!r.url().startsWith(at) && !/^(data|blob|about):/.test(r.url()) && !FONTS.test(r.url())) p.wrong.push('from outside: ' + r.url()); });
    await p.route(FONTS, r => r.abort()); // the page has to stand without them too
    await p.goto(at + hash, {waitUntil: 'load'}); await p.waitForSelector('main h1, main .old, main .bad'); return p;
  };
  const key = (p, name, where = 'main') => p.locator(`${where} .key`, {hasText: name}).first().click();
  const titles = p => p.locator('section>h2').allInnerTexts();
  const inView = (p, q) => p.locator(q).first().evaluate(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth && s.visibility !== 'hidden'; });
  const frame = async (p, n = 0) => (await p.locator('.frame iframe').nth(n).elementHandle()).contentFrame();

  // what is wrong with the screens of a guide: a frame that is not around its thing, a word that is missing
  const faults = (p, steps) => p.evaluate(steps => [...document.querySelectorAll('.step')].flatMap((li, i) => {
      const shot = li.querySelector('.shot'), s = steps[i], [x, y, cw] = shot.cut, k = shot.clientWidth / cw, o = shot.getBoundingClientRect(), left = [];
      const around = (e, [bx, by, bw, bh]) => { const r = e?.getBoundingClientRect(), l = o.left + (bx - x) * k, t = o.top + (by - y) * k; return e && r.left <= l + 2 && r.top <= t + 2 && r.right >= l + bw * k - 6 && r.bottom >= t + bh * k - 2 && r.width < bw * k + 24 && r.height < bh * k + 24; };
      if (s.press && !around(li.querySelector('.hit'), s.press)) left.push(`screen ${i + 1}: the red frame is not around the button`);
      [s.look || []].flat(Array.isArray(s.look?.[0]) ? 1 : 0).filter(b => b.length).forEach((b, j) => around(li.querySelectorAll('.see')[j], b) || left.push(`screen ${i + 1}: green frame ${j + 1} is not around what must be seen`));
      if (li.querySelector('.hd>b').textContent !== String(i + 1) || !li.querySelector('h3').textContent.replace(/\u00a0/g, ' ').includes(s.do)) left.push(`screen ${i + 1}: other words`);
      const said = li.querySelector('.hd').innerText.replace(/\u00a0/g, ' ').replace(/\s+/g, ' '); for (const [k, word] of [['new', 'ของใหม่ '], ['see', 'ต้องเห็น '], ['note', '']]) if (s[k] ? !said.includes(word + s[k]) : word && said.includes(word)) left.push(`screen ${i + 1}: ${k}`);
      if (!shot.querySelector('img').alt.includes(s.do)) left.push(`screen ${i + 1}: the picture has no words for who cannot see it`);
      return left;
    }), steps);

  await Promise.all([320, 375, 768, 1280].map(async w => {
    const p = await open(w), wide = w >= 960, say = (name, pass, got) => ok(`${w} ${name}`, pass, got);
    say('opens the mockup that waits when the address names none', (await p.locator('h1').innerText()).trim() === list.mocks[0].title, await p.locator('h1').innerText());
    say('the parts, always in this order', same(await titles(p), ['ทำตามภาพ', 'ลองกดเอง', 'ตัวเลขที่ควรได้', 'เงื่อนไข', 'ตอบ']), await titles(p));
    const y = await p.evaluate(() => ['#bar', '.head', '#guide', '#try', '#table', '#rules', '#answer'].map(q => Math.round(document.querySelector(q).getBoundingClientRect().top)));
    say('and under each other', y.every((v, i) => !i || v > y[i - 1]), y);
    say('the head says state, number, date, why and whose data', await p.locator('.head').innerText().then(t => ['รอคุณดู', 'mock 12', '25 ธ.ค.', mock.why, 'ข้อมูลสมมติ'].every(x => t.includes(x))), await p.locator('.head').innerText());

    // the menu: beside the page on a computer, behind its key on anything smaller
    const groups = await p.evaluate(() => [...document.querySelectorAll('#menu h2')].map(h => [h.textContent, ...[...h.nextElementSibling.querySelectorAll('b')].map(x => x.textContent)].join(' ')));
    say('the menu: what waits on top, then what is fine, then what is live', same(groups, ['รอคุณดู 12', 'โอเคแล้ว 11', 'ขึ้นเว็บจริงแล้ว 10']), groups);
    say(wide ? 'the menu stands beside the page' : 'the menu is behind its key', await inView(p, '#menu') === wide);
    if (!wide) {
      await key(p, 'เมนู', '#bar'); const opened = await inView(p, '#menu'); await key(p, 'ปิด', '#menu'); const closed = !await inView(p, '#menu');
      await key(p, 'เมนู', '#bar'); await p.keyboard.press('Escape'); say('it opens, closes with its key and with Escape', opened && closed && !await inView(p, '#menu'), [opened, closed]);
    }

    // the guide: a red frame around the button, whatever part of the picture is shown, and a line to the next place
    await p.waitForFunction(() => [...document.querySelectorAll('.shot img')].every(i => i.complete && i.naturalWidth) && document.querySelector('.wire path'));
    const off = await faults(p, screens);
    say('every screen: its number, its words, the frame at the right place', !off.length, off);    const lines = await p.evaluate(() => [document.querySelectorAll('.wire .halo').length, document.querySelectorAll('.steps>ol>li').length - 1]);
    say('a line from each to the next', lines[0] === lines[1], lines);
    say('says how many screens there are and where the new thing is', (await p.locator('#guide .sub').innerText()).includes('มี 6 จอ ของใหม่อยู่ที่จอ 1'), await p.locator('#guide .sub').innerText());
    await p.locator('.hit').first().click(); await p.waitForTimeout(100); say('a red frame leads to the next screen', await p.locator('#m12-s2').evaluate(e => e.matches('.on')));

    const cells = await p.evaluate(() => [[...document.querySelectorAll('#table thead th')].map(e => e.textContent), ...[...document.querySelectorAll('#table tbody tr')].map(r => [...r.children].map(e => e.textContent))].map(r => r.map(x => x.replace(/\u00a0/g, ' '))));
    say('the numbers, cell by cell', same(cells, [mock.table.head, ...mock.table.rows]), cells);
    const lines2 = await p.locator('#rules li').allInnerTexts(); say('the conditions, one by one', same(lines2.map(x => x.replace(/\u00a0/g, ' ')), mock.rules), lines2);
    say('the app has its colour and its name', await p.locator(wide ? '#menu .app' : '.head .app').evaluate((e, c) => { const i = e.querySelector('i'), d = document.createElement('i'); d.style.color = c; document.body.append(d); const want = getComputedStyle(d).color; d.remove(); return getComputedStyle(i).backgroundColor === want && e.innerText.includes('ร้านข้าวตัวอย่าง'); }, list.color));

    // the app inside: old beside new, the numbers on the buttons, the case, start again
    await key(p, 'ลองกดเอง', '#bar'); await p.waitForTimeout(600);
    const names = await p.locator('.view>p').evaluateAll(l => l.map(e => e.firstChild.textContent));
    say(wide ? 'the old screen stands beside the new one' : 'one screen at a time', same(names, wide ? ['แบบเดิม', 'แบบใหม่'] : ['แบบใหม่']), names);
    const fresh = wide ? 1 : 0, numbers = () => p.locator('.view').nth(fresh).locator('.mark').allInnerTexts();
    say('the numbers of the guide stand on the buttons', same(await numbers(), ['1', '2']), await numbers());
    let app = await frame(p, fresh); await app.fill('#code', 'KIN50'); await app.click('#use');
    say('the app can be pressed', (await app.innerText('#sum')).includes('290'), await app.innerText('#sum'));
    await p.locator('.view').nth(fresh).locator('.key', {hasText: 'เริ่มใหม่'}).click(); await p.waitForTimeout(400);
    app = await frame(p, fresh); say('and started again', (await app.innerText('#sum')).includes('340'), await app.innerText('#sum'));
    await key(p, 'บิล 299 บาท', '#stage'); await p.waitForTimeout(700); app = await frame(p, fresh);
    say('another case opens in it, with its own numbers', (await app.innerText('#sum')).includes('299') && same(await numbers(), ['4', '5']), [await app.innerText('#sum'), await numbers()]);
    say('the keyboard stays on the key that was pressed', await p.evaluate(() => document.activeElement.matches('#stage [aria-pressed=true]') && document.activeElement.textContent === 'บิล 299 บาท'), await p.evaluate(() => document.activeElement.outerHTML.slice(0, 80)));
    if (!wide) { await key(p, 'แบบเดิม', '#stage'); await p.waitForTimeout(400); say('the old screen is one key away', !(await (await frame(p)).$('#code'))); await key(p, 'แบบใหม่', '#stage'); await p.waitForTimeout(400); }

    // the whole screen and back: the same mockup, the same choice, the same part
    await p.locator('.view').nth(fresh).locator('a.key', {hasText: 'เปิดเต็มจอ'}).click(); await p.waitForURL(/12\/new\.html/);
    say('full view shows the chosen case and a key back', p.url().includes('case=299') && await p.locator('a[aria-label="กลับไปหน้า mock"]').count() === 1, p.url());
    await p.locator('a[aria-label="กลับไปหน้า mock"]').click(); await p.waitForSelector('#stage .frame');
    say('back at the same case, under ลองกดเอง', await p.locator('#stage [aria-pressed=true]').first().innerText() === 'บิล 299 บาท' && await inView(p, '#stage'), p.url());
    await key(p, 'คอม', '#stage'); await p.waitForTimeout(300); say('the size of a computer', await p.locator('.frame iframe').first().evaluate(e => e.clientWidth) === 1280);

    await key(p, 'ตอบ', '#bar'); await p.waitForTimeout(300);
    say('a key to a part takes the keyboard and the screen reader along', await p.evaluate(() => document.activeElement.matches('#answer>h2')));
    const says = await p.locator('#answer li').allInnerTexts();
    say('says how to answer: fine, change it, no time now', says.length === 3 && says[0].includes('approve') && says[1].includes('จอ') && says[2].includes('ไม่ต้องทำอะไร'), says);
    say('the keys stay on top all the way down, the last one marked', await inView(p, '#bar') && await p.locator('#bar [aria-current=true]').innerText() === 'ตอบ');
    say('nothing sticks out to the side', await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), await p.evaluate(() => document.documentElement.scrollWidth));

    // what was there before the page came in, and a mockup without any part
    if (!wide) await key(p, 'เมนู', '#bar'); await p.locator('#menu a', {hasText: 'mock เก่า'}).click(); await p.waitForSelector('iframe.old');
    say('an older page is shown as it was', await (await (await p.$('iframe.old')).contentFrame()).waitForSelector('h1').then(e => e.innerText()) === 'mock 1 ถึง 10');
    say('with its name, and no key that leads out of here without a way back', (await p.locator('#bar').innerText()).includes('mock เก่า') && !await p.locator('main a').count(), await p.locator('main').innerText());
    if (!wide) await key(p, 'เมนู', '#bar'); await p.locator('#menu a', {hasText: 'ชื่อเมนู'}).click(); await p.waitForFunction(() => document.querySelector('h1')?.textContent.includes('ชื่อเมนู'));
    say('parts that are not needed are not there; what is fine needs no answer', same(await titles(p), ['ตอบ']) && (await p.locator('#answer').innerText()).includes('ไม่ต้องตอบแล้ว'), await titles(p));
    say('no error, nothing from outside', !p.wrong.length, p.wrong); await p.close();
  }));

  // links to one screen and to one part
  for (const [hash, spot] of [['#m12-s5', '#m12-s5'], ['#m12-try', '#try'], ['#m12-answer', '#answer'], ['#m11', 'h1']]) { const p = await open(375, 800, hash); await p.waitForTimeout(400); ok(`${hash} opens there`, await inView(p, spot) && (await p.locator('.meta').innerText()).includes(hash.slice(2, 4))); await p.close(); }

  // the fields the example has no use for
  const far = {img: 'pc.jpg', size: [1280, 800], do: 'กด บันทึก', press: [40, 40, 200, 48], look: [1000, 700, 240, 56], see: 'ยอดรวมใหม่'}; // a computer's screen, and what must be seen is far from what is pressed
  put('pc.html', '<!DOCTYPE html><meta charset="utf-8"><style>b{position:absolute;background:#ddd}</style><b style="left:40px;top:40px;width:200px;height:48px">บันทึก</b><b style="left:1000px;top:700px;width:240px;height:56px">รวม</b>');
  fs.mkdirSync(path.join(site, '13')); { const p = await b.newPage({viewport: {width: 1280, height: 800}}); await p.goto(at + 'pc.html'); await p.screenshot({path: path.join(site, '13/pc.jpg'), type: 'jpeg'}); await p.close(); }
  const steps13 = [{...screens[0], img: '../12/1.jpg', look: [[16, 24, 100, 40], [16, 332, 358, 56]], note: 'พิมพ์ตัวใหญ่'}, {...screens[2], img: '../12/3.jpg', press: [16, 24, 100, 40], look: [16, 720, 358, 56]}, far];
  put('13/mock.json', {why: 'ข้อความ <b>ธรรมดา</b> กับ `คำสั่ง`', data: 'ข้อมูลจากเว็บทดสอบ', word: 'deploy', guide: [{topic: 'ลูกค้า', note: 'บนมือถือ'}, steps13[0], {topic: 'ร้าน'}, {go: 'ไปที่หน้าครัว', link: at + 'old.html', label: 'เปิดหน้าครัว'}, ...steps13.slice(1)], try: {link: at + 'old.html', label: 'เปิดร้านทดสอบ', note: 'ใช้บัญชีทดสอบ'}, table: {title: 'ราคาที่ควรเห็น', head: ['ก', 'ข'], rows: [['1', '2']]}});
  put('14/shop.html', '<!DOCTYPE html><meta charset="utf-8"><h1 id="t">ตะกร้า</h1><my-shop></my-shop><script>customElements.define("my-shop", class extends HTMLElement { connectedCallback() { this.attachShadow({mode: "open"}).innerHTML = "<button>ในกล่อง</button>"; } })</script>');
  put('14/mock.json', {why: 'มีสองแบบให้เลือก', guide: [{...screens[2], img: '../12/3.jpg'}], try: {note: 'กดเทียบกันได้', casesName: 'หน้า', cases: [{id: '340', name: 'ตะกร้า'}, {id: '299', name: 'สรุป'}], views: [{name: 'แบบ ก', src: 'shop.html?case={case}', marks: [{n: 7, at: 'my-shop >>> button'}]}, {name: 'แบบ ข', src: '../12/old.html?case={case}'}], old: {name: 'แบบวันนี้', src: 'shop.html', marks: [{n: 8, at: '#t'}]}}});
  // what is missing or written wrong
  put('15/mock.json', {why: 'ช่องหาย', guide: [{img: '1.jpg', do: 'กด'}]}); put('16/mock.json', '{"why": '); put('24/mock.json', {why: 'กรอบเลยจอ', guide: [{...screens[0], press: [32, 520, 480, 96]}]}); // a box in the pixels of a picture taken at twice the size
  put('25/mock.json', {why: 'ที่อยู่ของจอผิด', try: {views: [{name: 'แบบใหม่', src: 'shop.html'}, {name: 'อีกแบบ', src: 'javascript:document.title="ran"'}]}});
  put('19/mock.json', {why: 'จอหาย', try: {views: [{name: 'แบบใหม่'}], sizes: ['phone', 'tablet']}}); put('21/mock.json', {why: 'ภาพหาย', guide: [{...screens[0], img: 'none.jpg'}]});
  const odd = [{id: 18, title: 'สถานะผิด', state: 'approved'}, {id: 20, title: 'ที่อยู่ผิด', state: 'live', open: 'javascript:document.title="ran"'}, {id: 22, title: 'เลขซ้ำ', state: 'wait'}, {id: 22, title: 'เลขซ้ำอีกอัน', state: 'wait'}, {id: 23, title: 'หน้าเก่า อันที่ 9', state: 'ok', open: 'old.html#t9'}, {id: 'x1', title: 'เลขผิด', state: 'wait'}];
  put('mocks.json', {...list, icon: '12/1.jpg', note: 'ภาพจากร้านสมมติ', mocks: [25, 24, 21, 19, 16, 15, 14, 13].map(id => ({id, title: 'ลองช่องที่ ' + id, state: 'wait'})).concat(odd, list.mocks)});
  for (const w of [375, 1280]) {
    const p = await open(w, 800, '#m13'); await p.waitForFunction(() => [...document.querySelectorAll('.shot img')].every(i => i.complete && i.naturalWidth) && document.querySelector('.wire path'));
    const off = await faults(p, steps13), inside = await p.evaluate(() => [...document.querySelectorAll('.hit,.see')].every(e => { const r = e.getBoundingClientRect(), s = e.closest('.shot').getBoundingClientRect(); return r.width > 8 && r.height > 8 && r.top >= s.top - 1 && r.bottom <= s.bottom + 1 && r.left >= s.left - 1 && r.right <= s.right + 1; }));
    ok(`${w} two frames far apart, on a phone's screen and on a computer's: both are in the picture`, !off.length && inside, off);
    const tall = await p.locator('.shot').evaluateAll(l => l.slice(0, 2).map(e => Math.round(e.offsetHeight / e.offsetWidth * 100))); ok(`${w} ${w > 600 ? 'pictures of one size are equally tall, because they can stand beside each other' : 'under each other, each picture is only as tall as its own frames ask for'}`, w > 600 ? tall[0] === tall[1] : tall[0] < tall[1], tall); await p.close();
  }
  {
    const p = await open(375, 800, '#m13'), text = await p.locator('main').innerText(), answers = await p.locator('#answer').innerText();
    ok('data is words, never HTML; `word` is a code word', (await p.locator('.why').innerText()).includes('<b>ธรรมดา</b>') && await p.locator('.why code').innerText() === 'คำสั่ง', await p.locator('.why').innerHTML());
    ok('its own line on the data, its own title over the numbers', text.includes('ข้อมูลจากเว็บทดสอบ') && (await titles(p)).includes('ราคาที่ควรเห็น'), await titles(p));
    ok('a topic says its line', (await p.locator('.topic').first().innerText()).includes('บนมือถือ'));
    ok('two topics get a key each', same(await p.locator('.toc .key').allInnerTexts(), ['ลูกค้า', 'ร้าน']), await p.locator('.toc .key').allInnerTexts());
    await key(p, 'ร้าน', '.toc'); await p.waitForTimeout(100); ok('which leads there and takes the keyboard along', await inView(p, '#m13-t2') && await p.evaluate(() => document.activeElement.id) === 'm13-t2', await p.evaluate(() => document.activeElement.id));
    ok('a band has a key of its own, to the page it names', await p.locator('.go a.key').innerText() === 'เปิดหน้าครัว' && await p.locator('.go a.key').getAttribute('href') === at + 'old.html', await p.locator('.go').innerHTML());
    ok('several green frames on one screen, beside the red one', await p.locator('.step').first().locator('.see').count() === 2 && await p.locator('.step').first().locator('.hit').count() === 1);
    ok('a change to try has a key to the test site instead of screens, with its own words', await p.locator('#try a.key').getAttribute('href') === at + 'old.html' && await p.locator('#try a.key').innerText() === 'เปิดร้านทดสอบ' && (await p.locator('#try .sub').innerText()) === 'ใช้บัญชีทดสอบ' && !await p.locator('#stage').count(), await p.locator('#try').innerText());
    ok('and is answered with `deploy`', answers.includes('deploy') && !answers.includes('approve') && !answers.includes('เปิดเต็มจอ'), answers);
    ok('the icon stands in the head', (await p.locator('.head .app img').getAttribute('src')) === '12/1.jpg'); ok('13: no error', !p.wrong.length, p.wrong); await p.close();
  }
  {
    const p = await open(1280, 800, '#m14'); await p.waitForTimeout(300);
    ok('several proposals: a key for each, the first one is on, and the answer asks for one of them', same(await p.locator('#stage [aria-label="แบบ"] .key').allInnerTexts(), ['แบบ ก', 'แบบ ข']) && await p.locator('#stage [aria-label="แบบ"] [aria-pressed=true]').innerText() === 'แบบ ก' && (await p.locator('#answer').innerText()).includes('กดแบบที่เลือกในแชท'), await p.locator('#answer').innerText());
    ok('the line of its own under the title', (await p.locator('#try .sub').innerText()) === 'กดเทียบกันได้');
    ok('the old screen by its own name', (await p.locator('.view>p').first().innerText()).startsWith('แบบวันนี้'), await p.locator('.view>p').allInnerTexts());
    await p.waitForTimeout(400); ok('a number on the old screen too, and on a button inside a shadow root', same(await p.locator('.mark').allInnerTexts(), ['8', '7']), await p.locator('.mark').allInnerTexts());
    ok('pages of one change go by their own name', (await p.locator('#stage [aria-label="หน้า"]').innerText()).startsWith('หน้า'));
    ok('a guide with nothing to press says so', (await p.locator('#guide .sub').innerText()) === 'ดูอย่างเดียว มี 1 จอ' && !await p.locator('.hit').count(), await p.locator('#guide .sub').innerText());
    ok('the line for all mockups, when one has none of its own', (await p.locator('.head .note').innerText()) === 'ภาพจากร้านสมมติ');
    await key(p, 'แบบ ข', '#stage'); const other = await p.locator('.view').last().evaluate(v => [v.querySelector('p').firstChild.textContent, new URL(v.querySelector('iframe').src).pathname]); ok('the other proposal is one key away, beside the same old screen', same(other, ['แบบ ข', '/12/old.html']) && (await p.locator('.view>p').first().innerText()).startsWith('แบบวันนี้'), other);
    ok('14: no error', !p.wrong.length, p.wrong); await p.close();
  }
  {
    // from the menu, one after the other: each says what is wrong with it, by the name of the field, and never leaves something of itself behind
    const p = await open(1280, 800, '#m12'), says = async id => { await p.locator('#menu a', {has: p.locator('b', {hasText: new RegExp(`^${id}$`)})}).first().click(); await p.waitForFunction(id => document.querySelector('.meta')?.textContent.includes('mock ' + id), id); await p.waitForTimeout(100); return [await p.locator('main').count(), (await p.locator('.bad,.lost').allInnerTexts()).join()]; };
    for (const [id, what, name] of [[15, 'a field that is missing', '15/mock.json: guide 1 size'], [16, 'a file that is cut short', '16/mock.json: '], [19, 'a screen without a file, a size there is none of', '19/mock.json: try views, try sizes'], [18, 'a state there is none of', 'mocks.json: state'], [20, 'an older page whose address is a script', 'เปิดไม่ได้ javascript:'], [25, 'a screen whose address is a script, before its key is pressed', 'เปิดไม่ได้ javascript:'], [22, 'a number that is there twice', 'mocks.json: id 22'], ['x1', 'a number that is none', 'mocks.json: id'], [24, 'a frame that sticks out of its picture', '24/mock.json: guide 1 press)'], [21, 'a picture that is not there', 'ไม่มีไฟล์ 21/none.jpg']]) { const [mains, said] = await says(id); ok(`${what}: says so, by name`, mains === 1 && said.includes(name), [mains, said]); }
    await says(12); ok('and the next one opens whole', same(await titles(p), ['ทำตามภาพ', 'ลองกดเอง', 'ตัวเลขที่ควรได้', 'เงื่อนไข', 'ตอบ']) && !await p.locator('.bad').count(), await titles(p));
    ok('a mockup whose state is written wrong stays under รอคุณดู', await p.evaluate(() => [...document.querySelectorAll('#menu h2.wait+ul b')].some(b => b.textContent === '18')));
    ok('a script in the data never runs', !(await p.title()).includes('ran')); ok('broken data: no error of the page itself', !p.wrong.length, p.wrong); await p.close();
  }
  { const p = await open(375, 800, '#m99'); ok('a number that is not in the list: says so, opens no other one in its place', (await p.locator('.bad').innerText()).includes('ไม่มี mock 99') && !(await titles(p)).length && await p.locator('#menu a').count() > 3, await p.locator('main').innerText()); await p.evaluate(() => { location.hash = '#m12-try'; }); await p.waitForSelector('#stage .frame'); await p.waitForTimeout(300); ok('and goes on from there', await inView(p, '#try')); await p.evaluate(() => { location.hash = '#m12-answer'; }); await p.waitForTimeout(300); ok('another part of the mockup that is open', await inView(p, '#answer>h2')); await p.close(); }
  { const p = await open(375, 800, '#m99'); await p.evaluate(() => { location.hash = ''; }); await p.waitForTimeout(300); const now = await p.locator('main').innerText(); ok('from there to the address without a number: the newest one that waits', now.includes('mock 25'), now); await p.close(); }
  { const p = await open(1280, 800, '#m23'), f = await (await p.$('iframe.old')).contentFrame(); await f.waitForSelector('#t9'); await p.waitForTimeout(200); ok('an older page opens at the place its line names', await f.evaluate(() => { const t = document.querySelector('#t9').getBoundingClientRect().top; return scrollY > 0 && t >= 0 && t < innerHeight; }), await f.evaluate(() => scrollY)); await p.close(); }
  {
    // one that loads slowly, and another one that is opened meanwhile
    const p = await open(1280, 400, '#m14'), press = id => p.locator('#menu a', {has: p.locator('b', {hasText: new RegExp(`^${id}$`)})}).first().click(), on = async () => [(await p.locator('.meta').innerText()).match(/mock (\w+)/)[1], (await titles(p)).join()]; let free; const held = new Promise(r => { free = r; });
    await p.route('**/12/mock.json', async r => { await held; await r.continue(); }); await press(12); await p.waitForTimeout(200);
    await key(p, 'สรุป', '#stage'); await p.waitForTimeout(200); const meanwhile = [...await on(), await p.locator('.view a.key').last().evaluate(a => new URL(a.href).searchParams.get('back'))];
    ok('while another one is loading, the one on the screen stays whole and can be used', same(meanwhile, ['14', 'ทำตามภาพ,ลองกดเอง,ตอบ', '/#m14-try']) && !p.wrong.length, [meanwhile, p.wrong]);
    await press(11); await p.waitForFunction(() => document.querySelector('.meta').textContent.includes('mock 11')); free(); await p.waitForTimeout(400);
    ok('the one that was opened last is the one that stays, with nothing of the slow one', same(await on(), ['11', 'ตอบ']) && !p.wrong.length, [await on(), p.wrong]);
    const at = () => p.locator('#menu').evaluate(m => m.scrollTop); await p.locator('#menu').evaluate(m => { m.scrollTop = 9999; }); const before = await at(); await press(10); await p.waitForSelector('iframe.old'); ok('the menu stays where the reader has scrolled it to', before > 0 && await at() === before, [before, await at()]); await p.close();
  }
  { const p = await open(768, 1024, '#m12'); await key(p, 'เมนู', '#bar'); await p.setViewportSize({width: 1100, height: 768}); await p.waitForTimeout(200); ok('turned round with the menu open: the page can be used', await p.evaluate(() => !document.body.classList.contains('lock') && !document.querySelector('main').inert)); await p.close(); }
  put('mocks.json', {...list, mocks: [{id: 17, title: 'ไม่มีไฟล์', state: 'wait'}, ...list.mocks]}); { const p = await open(375, 800, '#m17'); ok('a file that is not there: says so, and the menu still works', (await p.locator('.bad').innerText()).includes('17/mock.json') && await p.locator('#menu a').count() > 3 && !p.wrong.length, p.wrong); await p.close(); }
  put('mocks.json', {...list, mocks: []}); { const p = await open(375); ok('a list without a mockup says so', (await p.locator('h1').innerText()).trim() === 'ยังไม่มี mock' && await p.locator('.bad').isVisible() && !p.wrong.length, [await p.locator('main').innerText(), p.wrong]); await p.close(); }
  put('mocks.json', '{'); { const p = await open(375); ok('a broken list says so too', await p.locator('.bad').isVisible() && !p.wrong.length, p.wrong); await p.close(); }

  // the way back leads to this mock page only
  { const p = await b.newPage(); await p.goto(at + '12/new.html?case=340'); const none = await p.locator('a').count(); await p.goto(at + '12/new.html?back=https://example.com/'); const far = await p.locator('a').count(); await p.goto(at + '12/new.html?back=javascript:alert(1)'); ok('no key back without a way back, none to another site', !none && !far && !await p.locator('a').count(), [none, far]); await p.close(); }

  // every name in `backticks` in the two parts of the README that tell the fields, apart from the words that are values
  const named = [...readme.split('\n## `mocks.json`')[1].split("\n## The app's screens")[0].replace(/```[^]*?```/g, '').matchAll(/`([a-z]+)`/gi)].map(m => m[1]).filter(x => !['backticks', 'approve', 'wait', 'ok', 'live'].includes(x)), unused = [...new Set(named)].filter(x => !used.has(x));
  ok('every field the README names was used here', named.length > 30 && !unused.length, unused);

  await b.close(); server.close(); fs.rmSync(site, {recursive: true});
  console.log(bad ? `${bad} wrong` : 'all right'); process.exitCode = bad ? 1 : 0;
})().catch(e => { console.error(e); process.exit(1); });
