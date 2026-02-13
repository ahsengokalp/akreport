# akreport

Monorepo başlangıç yapısı:

- `backend/`: FastAPI backend
- `frontend/`: Frontend (şimdilik boş)
- `infra/`: Altyapı dosyaları (şimdilik boş)

## Backend başlatma

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

Sağlık kontrolü: `GET http://127.0.0.1:8000/api/v1/health`
