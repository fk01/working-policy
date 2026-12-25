/* eslint-disable */
// ปุ่ม "กลับ" ตอนเปิดจอของ mock แบบเต็มจอ: ใส่ <script src="../back.js"></script> ท้ายไฟล์จอทุกไฟล์
(() => {
  const back = new URLSearchParams(location.search).get('back'); if (!back) return;
  let u; try { u = new URL(back, location.href); } catch { return; }
  if (u.host !== location.host || !/^https?:$/.test(u.protocol)) return; // only a page of this same mock
  const put = () => {
    const a = document.createElement('a'); a.href = u.href; a.textContent = '‹ กลับ'; a.setAttribute('aria-label', 'กลับไปหน้า mock');
    a.style.cssText = 'all:initial;position:fixed;left:0;top:50%;z-index:2147483647;display:flex;align-items:center;min-height:44px;padding:0 14px 0 10px;border:2px solid #fff;border-left:0;border-radius:0 12px 12px 0;background:#121212;color:#fff;font:600 16px/1 "IBM Plex Sans Thai",system-ui,sans-serif;cursor:pointer;box-shadow:0 2px 8px #0005';
    document.body.append(a);
  };
  if (document.body) put(); else addEventListener('DOMContentLoaded', put);
})();
