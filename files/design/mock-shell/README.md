# The mock page: how a mockup is written into it

Installed and replaced by the Working Policy, the same bytes in every project. What stands on the page, and when a mockup may still be changed: docs/WORKFLOW-UI.md, "Mock page". Nothing in `index.html` and `back.js` is edited in a project: a mockup is data, pictures and app screens beside them.

Work in a folder outside the repo: copy `index.html` and `back.js` into it, everything below goes beside them. The repo keeps no mockup; the artifact does.

| In the artifact | What it is |
|---|---|
| `index.html`, `back.js` | the two files of this folder, as they are |
| `mocks.json` | the list of all mockups, for the menu |
| `icon.png` | the app's icon, square; may be missing |
| `12/` | mockup 12: `mock.json`, its pictures `1.jpg`, `2.jpg` …, the app's screens `new.html` and `old.html` |
| `old.html` | what the artifact held before this page came in, byte for byte |

## `mocks.json`

```json
{
  "app": "ร้านข้าวตัวอย่าง",
  "color": "#8a3b12",
  "mocks": [
    {"id": 12, "title": "ใส่คูปองตอนจ่ายเงิน", "state": "wait", "date": "25 ธ.ค."},
    {"id": 11, "title": "ชื่อเมนูตัวใหญ่ขึ้น", "state": "ok", "date": "22 ธ.ค."},
    {"id": 10, "title": "mock เก่า 1 ถึง 10", "state": "live", "open": "old.html"}
  ]
}
```

- `app`: the app's name. `icon`: `"icon.png"`; without it the first letter of the name stands on `color`. `note`: the line on whose data it is, when all mockups need another one than the usual.
- `mocks`: the newest on top. `id`: its number, and the name of its folder. `title`: what changes, a few words. `state`: `wait` รอคุณดู, `ok` โอเคแล้ว, `live` ขึ้นเว็บจริงแล้ว. `date`: may be missing. `open`: a page from before, shown as it was; it has no folder. `"old.html#t9"` opens one place in it, when that page reads its address: try it. It does not → the title says which tab to press.

## `12/mock.json`

```json
{
  "why": "ลูกค้ากรอกโค้ดเองได้ พนักงานไม่ต้องลดราคาให้ทีละบิล",
  "guide": [
    {"img": "1.jpg", "size": [390, 780], "do": "พิมพ์ KIN50", "new": "ช่องใส่คูปอง", "press": [16, 260, 240, 48]},
    {"img": "2.jpg", "size": [390, 780], "do": "กด ใช้", "press": [272, 260, 102, 48]},
    {"img": "3.jpg", "size": [390, 780], "do": "ดูอย่างเดียว", "see": "ลด 50 บาท เหลือ 290 บาท", "look": [16, 332, 358, 56]},
    {"go": "ลองอีกครั้งกับบิล 299 บาท"},
    {"img": "4.jpg", "size": [390, 780], "do": "พิมพ์ KIN50", "press": [16, 260, 240, 48]},
    {"img": "5.jpg", "size": [390, 780], "do": "กด ใช้", "press": [272, 260, 102, 48]},
    {"img": "6.jpg", "size": [390, 780], "do": "ดูอย่างเดียว", "see": "ยอดไม่ลด และบอกว่าต้องครบ 300 บาท", "look": [16, 332, 358, 56]}
  ],
  "try": {
    "views": [{"name": "แบบใหม่", "src": "new.html?case={case}", "marks": [
      {"n": 1, "at": "#code", "case": "340"}, {"n": 2, "at": "#use", "case": "340"},
      {"n": 4, "at": "#code", "case": "299"}, {"n": 5, "at": "#use", "case": "299"}]}],
    "old": {"src": "old.html?case={case}"},
    "sizes": ["phone", "pc"],
    "cases": [{"id": "340", "name": "บิล 340 บาท"}, {"id": "299", "name": "บิล 299 บาท"}]
  },
  "table": {"head": ["ยอดอาหาร", "แบบเดิม", "แบบใหม่"], "rows": [["340 บาท", "340 บาท", "290 บาท"], ["299 บาท", "299 บาท", "299 บาท"]]},
  "rules": ["ยอดตั้งแต่ 300 บาทขึ้นไป", "1 บิลใช้คูปองได้ 1 ใบ"]
}
```

Always there: `why`, and `img`, `size` and `do` in every screen of the guide. Leave out what else the job does not need: the part, or the field, is then not on the page. Every text is plain text. In a sentence, and in the cells of the table, a word in `backticks` becomes a code word; titles and names stay as written.

- `why`: one sentence, what gets better and for whom. `data`: whose data the screens show, when "ภาพตัวอย่าง ข้อมูลสมมติ ยังไม่ใช่เว็บจริง" is not true. `word`: `"deploy"` when it is a change to try and the answer lets it go live; else leave it out (`approve`).
- `guide`, in the order things happen:
  - A screen: `img`, its picture. `size`: width and height of the screen it was taken from. `do`: the press in a few words, the button's name exactly as on the screen; nothing to press → "ดูอย่างเดียว". `press`: `[x, y, width, height]` of the one thing to press, in the pixels of `size` and inside them; it gets the red frame. `look`: the same for what must be seen, green; also a list of boxes. `new`: what is new here. `see`: what must be seen, here or after the press. `note`: one grey line, for example what to type.
  - `{"topic": "…", "note": "…"}`: a title over the screens that follow, when one guide has several parts; from two on there is a key for each.
  - `{"go": "ไปที่หน้าครัว", "link": "https://…", "label": "เปิดหน้าครัว"}`: another person, page or device from here on. `link` and `label` may be missing.
  - The page cuts each picture to the part around its frames, draws frames, numbers and the line to the next screen, and writes how many screens there are.
- `try`:
  - `views`: the new screen; several proposals → one entry for each, the recommended one first. `src`: its file in this folder; `{case}` becomes the `id` of the chosen case. `marks`: the numbers of the guide on the same buttons: `n`, `at` (a CSS selector; `>>>` steps into a shadow root) and, when it is there in one case only, `case`.
  - `old`: the screen as it is today, `src` and `marks` like above (`name` only when it is not "แบบเดิม"); two phone screens stand beside each other on a computer, else the old one is one key away. A wholly new screen has none.
  - `sizes`: `["phone"]` (390 wide; also when the field is missing), `["pc"]` (1280 wide) or both, the one it is mostly used at first. `cases`: what can happen (it works, it is refused, sold out, empty); `casesName` when they are not cases but, for example, the pages of one change: `"หน้า"`. `note`: the line under the title.
  - A change to try has no screens here but a key to the test site: `"try": {"link": "https://…", "label": "เปิดเว็บทดสอบ", "note": "ข้อมูลแยกจากของจริง กดพลาดได้"}`. `note` says whose data is there and whether a wrong press does harm: only what is true for that address.
- `table`: what must come out, `head` and `rows`, every row as long as the head; `title` when it is not "ตัวเลขที่ควรได้". `rules`: one line for each condition.

## The app's screens

- One file for the new one, one for the old one, made from the real page (WORKFLOW-UI, "Real-app mockups"). The case comes from the address: `?case=299`.
- On a phone the page shows it 360 to 390px wide, as wide as that phone allows: look at it at both.
- It starts the same every time it is loaded. All screens here share one address, so it keeps nothing in the browser (localStorage, cookies): เริ่มใหม่ only loads it again, and what was kept would change the next screen too.
- The last line of the body is `<script src="../back.js"></script>`: after "เปิดเต็มจอ" it puts the key back to the mock page on the screen. It shows nothing otherwise.
- What a screen needs stands in the file or in its folder. Nothing comes from another address, fonts of Google Fonts apart. Pictures are .jpg, .png or .webp.

## The pictures and their boxes

Never by eye. In the folder that holds `12/`: `python3 -m http.server 8000 --bind 127.0.0.1 &`, then this, with the steps of the job, `NODE_PATH=$(npm root -g) node walk.cjs`. It reads the box, takes the picture, only then presses, and prints the `guide`. A mockup is walked on its own screens, as here; a change to try on the test site, then `open` is the whole address of a page there.

```js
const { chromium } = require('playwright');
const AT = 'http://127.0.0.1:8000/', MOCK = '12', SIZE = [390, 780]; // used on a computer: [1280, 800]
const STEPS = [ // open: the page a part starts on · at + press: the red frame · at alone: look at it
  { open: 'new.html?case=340', do: 'พิมพ์ KIN50', new: 'ช่องใส่คูปอง', at: '#code', press: b => b.fill('KIN50') },
  { do: 'กด ใช้', at: '#use', press: b => b.click() },
  { do: 'ดูอย่างเดียว', see: 'ลด 50 บาท เหลือ 290 บาท', at: '#sum' },
  { go: 'ลองอีกครั้งกับบิล 299 บาท', open: 'new.html?case=299' },
  { do: 'พิมพ์ KIN50', at: '#code', press: b => b.fill('KIN50') },
  { do: 'กด ใช้', at: '#use', press: b => b.click() },
  { do: 'ดูอย่างเดียว', see: 'ยอดไม่ลด และบอกว่าต้องครบ 300 บาท', at: '#sum' },
];
(async () => {
  const proxy = process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: '127.0.0.1' } : undefined; // for the fonts
  const browser = await chromium.launch({ proxy }), guide = []; let n = 0;
  const page = await browser.newPage({ viewport: { width: SIZE[0], height: SIZE[1] }, deviceScaleFactor: 2 });
  for (const { open, at, press, ...words } of STEPS) {
    if (open) await page.goto(new URL(open, `${AT}${MOCK}/`).href);
    if (!at) { guide.push(words); continue; }
    const thing = page.locator(at).first();
    await thing.evaluate(async e => { await document.fonts.ready; e.scrollIntoView({ block: 'center' }); });
    await page.waitForTimeout(300); // what moves has come to rest
    const b = await thing.boundingBox(), x = Math.max(0, b.x), y = Math.max(0, b.y), img = `${++n}.jpg`;
    await page.screenshot({ path: `${MOCK}/${img}`, type: 'jpeg', quality: 82 });
    const box = [x, y, Math.min(SIZE[0], b.x + b.width) - x, Math.min(SIZE[1], b.y + b.height) - y].map(Math.round); // what of it is on the screen
    guide.push({ img, size: SIZE, ...words, [press ? 'press' : 'look']: box });
    if (press) await press(thing);
  }
  console.log(JSON.stringify(guide, null, 1)); await browser.close();
})();
```

## Look at it, then put it into the artifact

1. Open `http://127.0.0.1:8000/#m12` at 375px and at 1280px. Everything you wrote stands on the page: what is missing there has a field name that the page does not know. Follow the guide once, press every key under ลองกดเอง, open full view and come back, open every new line of the menu. "เปิดข้อมูลของ mock ไม่ได้" → what stands in the brackets is missing or written wrong.
2. Read `mocks.json` of the live artifact again, right before publishing: another job can have added a mockup meanwhile. The new line goes on top of that list; its number is the next one there, and no number stands there twice. The artifact is the only place that keeps mockups: another chat that has to correct one takes its folder from there.
3. Look at the `index.html` there:
   - There is none yet → the two files go in.
   - It has this page's line, `<meta name="mock-shell" …>` with any number → the two files go in again only when the number here is higher. A higher number there stays: that page shows this mockup too.
   - It is another page → it is what the user got before, or a chat that still works by older rules has put it there. It stays, byte for byte, under a name of its own (`old.html`, the next time `old-2.html`), with a line in the menu (mockup 10 above), and the two files take its place. One in it that still waits for an answer gets a line of its own under `wait`, with its own number; the line for the others then has the highest number that is left.
4. Publish `12/`, `mocks.json`, and what step 3 says. Every other file stays as it is: never replace the whole artifact. It keeps its own title. Name the version that was read; refused because somebody was faster → step 2 again.
5. Open the link the user gets: the address of the artifact and `#m12`. It must show this mockup. To one screen: `#m12-s3`; to a part: `#m12-try`, `#m12-answer`.

Its state changes (`ok`, `live`) → only that word in `mocks.json`. The user does not want it any more → its line goes out of `mocks.json`; the folder stays.
