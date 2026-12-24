# Working Policy

กฎการทำงานของ Claude agent สำหรับทุกโปรเจคของ fk01 — แก้ที่นี่ที่เดียว แล้วอัปเดตแต่ละ repo ด้วยข้อความบรรทัดเดียว

## ติดตั้งหรืออัปเดตใน repo ไหนก็ได้

พิมพ์ในแชทที่ attach repo นั้น:

```
อัปเดต Working Policy จาก github.com/fk01/working-policy ทำตาม INSTALL.md ในนั้น
```

agent จะ clone repo นี้ รัน `install.py` (แทนที่ block ใน CLAUDE.md โดยเก็บ Project facts/notes เดิม, แทน docs/WORKFLOW*.md, .claude/agents/reviewer.md และ design/base.DESIGN.md, merge .claude/settings.json) เปิด PR แล้วรอให้พิมพ์ `deploy` ก่อน merge

## แก้ policy

ในแชทที่ attach repo นี้ พิมพ์ว่าจะเปลี่ยนกฎอะไร agent จะทำตาม `CLAUDE.md` ของ repo นี้: แก้ไฟล์ใน `files/`, bump version, เพิ่มรายการใน `CHANGES.md`, commit ลง main งาน dev ครั้งถัดไปของแต่ละ repo จะทำตามกฎใหม่เลย และเปิด PR อัปเดตไว้รอ `deploy` พร้อมงานนั้น หรือพิมพ์บรรทัดติดตั้งเพื่ออัปเดตทันที

## โครงสร้าง

- `files/CLAUDE.policy-block.md` — block ที่จะอยู่ระหว่าง marker ใน CLAUDE.md ของแต่ละ repo
- `files/docs/WORKFLOW.md` — workflow หลัก agent อ่านทุกงาน dev
- `files/docs/WORKFLOW-UI.md` — mockup และการตรวจ UI อ่านเฉพาะงานที่หน้าจอเปลี่ยน
- `files/docs/WORKFLOW-RELEASE.md` — test site และการปล่อยงานให้ปลอดภัย อ่านเฉพาะงานที่แก้แอปที่ใช้งานอยู่
- `files/design/base.DESIGN.md` — design ตั้งต้นของทุกโปรเจค
- `files/.claude/agents/reviewer.md` — reviewer agent แบบ read-only
- `files/.claude/settings.json` — คำสั่งที่อนุญาตล่วงหน้า / ห้าม
- `install.py` — ตัวติดตั้ง idempotent รันซ้ำได้
- `INSTALL.md` — ขั้นตอนสำหรับ agent ใน repo ปลายทาง
- `CHANGES.md` — รายการเปลี่ยนแปลงแต่ละเวอร์ชัน
