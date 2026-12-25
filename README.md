# Working Policy

กฎการทำงานกับ Claude agent มี 2 ชุด แก้ที่นี่ที่เดียว

| ชุด | ใครใช้ | ไปถึงยังไง |
|---|---|---|
| **Working Policy** ใน `files/` | แอปทุกตัวของ fk01 | อัปเดตแต่ละ repo ด้วยข้อความบรรทัดเดียว |
| **ไฟล์ที่แจกบนเว็บ** `web/policy.md` | คนที่เข้ามาอ่านหน้า "Flow ทำงานกับ agent พร้อมตัวอย่าง" | ปุ่มโหลดบนเว็บดึงจากที่นี่ |

สั่งเปลี่ยนกฎครั้งเดียว agent แก้ให้ทั้ง 2 ชุด เลขเวอร์ชัน 2 ตัวแรกต้องตรงกันเสมอ เช่น 4.1 กับ 4.1.2 ถ้าไม่ตรง `check.py` จะไม่ผ่าน

## ติดตั้งหรืออัปเดต Working Policy ใน repo ไหนก็ได้

พิมพ์ในแชทที่ attach repo นั้น:

```
อัปเดต Working Policy จาก github.com/fk01/working-policy ทำตาม INSTALL.md ในนั้น
```

agent จะ clone repo นี้ รัน `install.py` (แทนที่ block ใน CLAUDE.md โดยเก็บ Project facts/notes เดิม, แทน docs/WORKFLOW*.md, docs/review.md, .claude/agents/reviewer.md, design/base.DESIGN.md และ design/mock-shell/, merge .claude/settings.json) เปิด PR แล้วรอให้สั่ง `deploy` ก่อน merge

## แก้ policy

ในแชทที่ attach repo นี้ พิมพ์ว่าจะเปลี่ยนกฎอะไร agent จะทำตาม `CLAUDE.md` ของ repo นี้: แก้กฎเดียวกันทั้งใน `files/` และ `web/policy.md`, ใส่เลขเวอร์ชันใหม่ให้ตรงกัน, เพิ่มรายการใน `CHANGES.md` (สำหรับ agent) และ `web/changes.md` (ให้คนอ่านบนเว็บ), รัน `check.py`, แก้เนื้อหาหน้าเว็บให้ตรงกัน แล้วรอให้สั่ง `deploy` ครั้งเดียว กฎกับหน้าเว็บขึ้นพร้อมกัน จากนั้น

- **แอป**: งาน dev ครั้งถัดไปของแต่ละ repo จะทำตามกฎใหม่เลย และเปิด PR อัปเดตไว้รอ `deploy` พร้อมงานนั้น หรือพิมพ์บรรทัดติดตั้งเพื่ออัปเดตทันที
- **เว็บ**: ปุ่มโหลดได้ไฟล์ใหม่เอง ส่วนข้อความและภาพบนหน้าเว็บที่อธิบายกฎข้อนั้น แก้ในงานเดียวกันเสมอ ใน repo `fk01/ai-worth-it`

## โครงสร้าง

- `web/policy.md` — ไฟล์ที่แจกบนเว็บ ภาษาไทย เขียนให้ agent ของคนอื่นอ่าน
- `web/review.md` — วิธีรีวิวโปรเจกต์ เมื่อพิมพ์ `review` หรือ `review #12` เป็นคำของ fk01 มีเลขเวอร์ชันของตัวเอง
- `web/changes.md` — แต่ละเวอร์ชันอัปเดตอะไร หน้าเว็บเอาไปแสดงเมื่อกดเลขเวอร์ชันมุมขวาบน
- `check.py` — ตรวจว่าเลขเวอร์ชันตรงกันทุกไฟล์ ทั้ง 2 ชุดถามเจ้าของงานด้วยหน้าตาและคำเดียวกัน และรีวิวด้วยข้อความเดียวกัน GitHub รันให้ทุกครั้งที่ push
- `files/CLAUDE.policy-block.md` — block ที่จะอยู่ระหว่าง marker ใน CLAUDE.md ของแต่ละ repo
- `files/docs/WORKFLOW.md` — workflow หลัก agent อ่านทุกงาน dev
- `files/docs/WORKFLOW-UI.md` — mockup และการตรวจ UI อ่านเฉพาะงานที่หน้าจอเปลี่ยน
- `files/docs/WORKFLOW-RELEASE.md` — 2 เว็บ (เว็บจริงกับเว็บทดสอบ), โควตาแบบฟรี, admin page และการปล่อยงานให้ปลอดภัย อ่านเฉพาะงานที่แก้แอปที่ใช้งานอยู่
- `files/docs/review.md` — วิธีรีวิวโปรเจกต์ เมื่อพิมพ์ `review` หรือ `review #12` อ่านเฉพาะตอนนั้น ส่วนแรกเหมือนกับ `web/review.md` ทุกคำ ส่วนท้ายบอกว่าในแอปแต่ละอย่างอยู่ที่ไหน
- `files/design/base.DESIGN.md` — design ตั้งต้นของทุกโปรเจค
- `files/design/mock-shell/` — โครงหน้า mock ไฟล์เดียวกันทุกโปรเจค แต่ละ mock เติมแค่ข้อมูล ภาพ และจอแอป วิธีเติมอยู่ใน `README.md` ข้างใน
- `tests/mock-shell.cjs` — เปิดโครงหน้า mock ด้วยข้อมูลตัวอย่าง แล้วกดทุกอย่างที่คนกดได้ ใช้ตอนแก้โครง
- `files/.claude/agents/reviewer.md` — reviewer agent แบบ read-only
- `files/.claude/settings.json` — คำสั่งที่อนุญาตล่วงหน้า / ห้าม
- `install.py` — ตัวติดตั้ง idempotent รันซ้ำได้
- `INSTALL.md` — ขั้นตอนสำหรับ agent ใน repo ปลายทาง
- `CHANGES.md` — รายการเปลี่ยนแปลงแต่ละเวอร์ชันของ Working Policy
