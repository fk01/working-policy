# Working Policy

กฎการทำงานของ Claude agent สำหรับทุกโปรเจคของ fk01 — แก้ที่นี่ที่เดียว แล้วอัปเดตแต่ละ repo ด้วยข้อความบรรทัดเดียว

## ติดตั้งหรืออัปเดตใน repo ไหนก็ได้

พิมพ์ในแชทที่ attach repo นั้น:

```
อัปเดต Working Policy จาก github.com/fk01/working-policy ทำตาม INSTALL.md ในนั้น
```

agent จะ clone repo นี้ รัน `install.py` (แทนที่ block ใน CLAUDE.md โดยเก็บ Project facts/notes เดิม, แทน docs/WORKFLOW.md และ .claude/agents/reviewer.md, merge .claude/settings.json) เปิด PR แล้ว merge ตาม policy

## แก้ policy

ในแชทที่ attach repo นี้ พิมพ์ว่าจะเปลี่ยนกฎอะไร agent จะทำตาม `CLAUDE.md` ของ repo นี้: แก้ไฟล์ใน `files/`, bump version, เพิ่มรายการใน `CHANGES.md`, commit ลง main จากนั้นค่อยไปพิมพ์บรรทัดติดตั้งในแต่ละ repo

## โครงสร้าง

- `files/CLAUDE.policy-block.md` — block ที่จะอยู่ระหว่าง marker ใน CLAUDE.md ของแต่ละ repo
- `files/docs/WORKFLOW.md` — workflow ละเอียด agent อ่านเฉพาะงาน dev
- `files/.claude/agents/reviewer.md` — reviewer agent แบบ read-only
- `files/.claude/settings.json` — คำสั่งที่อนุญาตล่วงหน้า / ห้าม
- `install.py` — ตัวติดตั้ง idempotent รันซ้ำได้
- `INSTALL.md` — ขั้นตอนสำหรับ agent ใน repo ปลายทาง
- `CHANGES.md` — รายการเปลี่ยนแปลงแต่ละเวอร์ชัน
