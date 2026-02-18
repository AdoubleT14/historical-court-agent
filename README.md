# Historical Court: Multi-Agent System ⚖️

โปรเจกต์นี้เป็นระบบ **Multi-Agent AI** ที่พัฒนาด้วย **Google Agent Development Kit (ADK)** โดยจำลองการทำงานของศาลประวัติศาสตร์ เพื่อวิเคราะห์บุคคลสำคัญหรือเหตุการณ์ในอดีตด้วยมุมมองที่เป็นกลาง

## 🤖 Architecture (โครงสร้างระบบ)

ระบบประกอบด้วย Agent 5 ตัว ทำงานประสานกันตามลำดับ (Sequential & Parallel):

1.  **Topic Setter (Receptionist):** - รับชื่อบุคคล/เหตุการณ์จากผู้ใช้ (Input) และกำหนดหัวข้อการสืบสวน
2.  **Investigation Team (Parallel):**
    - **The Admirer:** ค้นหาข้อมูลเชิงบวก (Achievements, Reforms)
    - **The Critic:** ค้นหาข้อมูลเชิงลบ (Controversies, Failures)
    *ทำงานพร้อมกันเพื่อความรวดเร็ว*
3.  **The Judge (Loop Control):**
    - ตรวจสอบว่าข้อมูลทั้งสองด้านเพียงพอหรือไม่
    - หากไม่พอ จะสั่งให้ค้นหาใหม่ (Loop)
    - หากพอแล้ว จะสั่งจบการทำงาน
4.  **Verdict Writer (Scribe):**
    - นำข้อมูลทั้งหมดมาสรุปและเขียนรายงานที่เป็นกลางบันทึกลงไฟล์

## 🛠️ How to Run (วิธีรันโปรแกรม)

1. ตั้งค่า Environment Variable สำหรับ Model
2. รันคำสั่งผ่าน ADK CLI:

```bash
adk run workflow_agents
