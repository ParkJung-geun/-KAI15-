"""예제 파일을 직접 실행할 때도 실습 폴더의 공통 모듈을 찾습니다."""

import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parents[1]
DB_PATH = DEMO_DIR / "basics-vectors.sqlite3"

if str(DEMO_DIR) not in sys.path:
    sys.path.insert(0, str(DEMO_DIR))
