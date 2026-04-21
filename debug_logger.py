import os
from datetime import datetime


class DebugLogger:
    def __init__(self, debug: bool, log_dir: str = "debug_logs"):
        self.debug = debug
        self.log_dir = log_dir
        self.session_dir = None

        if self.debug:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.session_dir = os.path.join(log_dir, f"session_{timestamp}")
            os.makedirs(self.session_dir, exist_ok=True)

    def log(self, step_number: int, step_name: str, content: str):
        if not self.debug or self.session_dir is None:
            return

        ext = "md" if "report" in step_name.lower() else "txt"
        filename = f"{step_number:02d}_{step_name}.{ext}"
        filepath = os.path.join(self.session_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"=== Step {step_number}: {step_name} ===\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write("=" * 50 + "\n\n")
            f.write(content)

        print(f"[DEBUG] Logged step {step_number} ({step_name}) → {filepath}")
