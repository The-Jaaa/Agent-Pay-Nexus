from pathlib import Path

roots = [Path(r"C:\Users\USER\Documents\ChatGPT\proj"), Path(r"C:\Users\USER\Downloads")]
for root in roots:
    print(f"ROOT {root}")
    for pattern in ("AgentPay_Nexus_Interim_Report_UI_Updated*", "UI_Update_Validation_Report.md"):
        for item in root.rglob(pattern):
            print(item, item.stat().st_size)
