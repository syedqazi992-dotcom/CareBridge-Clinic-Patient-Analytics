# Testing

Backend tests cover health/model loading, patient validation, appointment prediction and invalid patient references. API workflows also support persistent create/update/deactivate operations and audit events. Run with:

```powershell
cd backend
pytest -q
```

Frontend production validation is run with `npm install` followed by `npm run build`. Docker startup and browser-based tests are still part of the later DevOps/QA phase and are not claimed as complete.
